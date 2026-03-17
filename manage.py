# -*- coding: utf-8 -*-
"""
Windows Autostart Manager
Управляет сервисами через NSSM на основе services.json
"""
import json
import subprocess
import sys
import os
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
NSSM = str(SCRIPT_DIR / "nssm" / "nssm.exe")
SERVICES_FILE = str(SCRIPT_DIR / "services.json")


def load_services():
    with open(SERVICES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def run_nssm(*args, check=False):
    """Запускает NSSM и возвращает результат."""
    cmd = [NSSM] + list(args)
    result = subprocess.run(cmd, capture_output=True)
    # NSSM выводит UTF-16, декодируем и убираем лишние пробелы
    try:
        result.stdout_text = result.stdout.decode('utf-16-le').strip()
    except (UnicodeDecodeError, ValueError):
        result.stdout_text = result.stdout.decode('utf-8', errors='replace').strip()
    try:
        result.stderr_text = result.stderr.decode('utf-16-le').strip()
    except (UnicodeDecodeError, ValueError):
        result.stderr_text = result.stderr.decode('utf-8', errors='replace').strip()
    if check and result.returncode != 0:
        print(f"  NSSM ошибка: {result.stderr_text or result.stdout_text}")
    return result


def install_services():
    services = load_services()
    print(f"Установка {len(services)} сервисов...\n")

    for svc in services:
        name = svc["name"]
        workdir = svc["workdir"]
        python_path = os.path.join(workdir, svc["python"])
        script_path = os.path.join(workdir, svc["script"])
        description = svc.get("description", "")
        env_vars = svc.get("env", {})

        print(f"[{name}] {description}")

        # Проверяем что файлы существуют
        if not os.path.exists(python_path):
            print(f"  SKIP: Python не найден: {python_path}")
            print(f"  Создайте venv: cd {workdir} && python -m venv venv")
            print()
            continue

        if not os.path.exists(script_path):
            print(f"  SKIP: Скрипт не найден: {script_path}")
            print()
            continue

        # Удаляем старый сервис если есть
        run_nssm("stop", name)
        run_nssm("remove", name, "confirm")

        # Устанавливаем
        result = run_nssm("install", name, python_path, f"-u {script_path}")
        if result.returncode != 0:
            print(f"  ERROR: Не удалось установить: {result.stderr_text}")
            continue

        # Настраиваем
        run_nssm("set", name, "AppDirectory", workdir)
        run_nssm("set", name, "Description", description)
        run_nssm("set", name, "Start", "SERVICE_AUTO_START")

        # Логи
        log_dir = os.path.join(workdir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        run_nssm("set", name, "AppStdout", os.path.join(log_dir, "service.log"))
        run_nssm("set", name, "AppStderr", os.path.join(log_dir, "service-error.log"))
        run_nssm("set", name, "AppStdoutCreationDisposition", "4")  # append
        run_nssm("set", name, "AppStderrCreationDisposition", "4")  # append
        run_nssm("set", name, "AppRotateFiles", "1")
        run_nssm("set", name, "AppRotateBytes", "10485760")  # 10MB

        # Авторестарт при падении
        run_nssm("set", name, "AppExit", "Default", "Restart")
        run_nssm("set", name, "AppRestartDelay", "5000")  # 5 секунд

        # Переменные окружения (NSSM требует каждую через отдельный вызов или через \0)
        if env_vars:
            # NSSM AppEnvironmentExtra принимает multistring: KEY=VAL\0KEY=VAL\0
            parts = [f"{k}={v}" for k, v in env_vars.items()]
            run_nssm("set", name, "AppEnvironmentExtra", *parts)

        # Запускаем
        result = run_nssm("start", name)
        if result.returncode == 0:
            print(f"  OK: Установлен и запущен")
        else:
            print(f"  WARN: Установлен, но не запустился: {result.stderr_text}")

        print()

    print("Готово! Используйте status.bat для проверки.")


def uninstall_services():
    services = load_services()
    print(f"Удаление {len(services)} сервисов...\n")

    for svc in services:
        name = svc["name"]
        print(f"[{name}]", end=" ")
        run_nssm("stop", name)
        result = run_nssm("remove", name, "confirm")
        if result.returncode == 0:
            print("удалён")
        else:
            print("не найден или уже удалён")

    print("\nГотово!")


def status_services():
    services = load_services()
    print(f"{'Сервис':<25} {'Статус':<15} {'Описание'}")
    print("-" * 70)

    for svc in services:
        name = svc["name"]
        description = svc.get("description", "")
        result = run_nssm("status", name)
        status = result.stdout_text

        if "SERVICE_RUNNING" in status:
            status_text = "РАБОТАЕТ"
        elif "SERVICE_STOPPED" in status:
            status_text = "ОСТАНОВЛЕН"
        elif "SERVICE_PAUSED" in status:
            status_text = "ПАУЗА"
        else:
            status_text = "НЕ УСТАНОВЛЕН"

        print(f"{name:<25} {status_text:<15} {description}")


def restart_services():
    services = load_services()
    for svc in services:
        name = svc["name"]
        print(f"[{name}] перезапуск...", end=" ")
        run_nssm("restart", name)
        print("OK")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python manage.py [install|uninstall|status|restart]")
        sys.exit(1)

    command = sys.argv[1]

    if command == "install":
        install_services()
    elif command == "uninstall":
        uninstall_services()
    elif command == "status":
        status_services()
    elif command == "restart":
        restart_services()
    else:
        print(f"Неизвестная команда: {command}")
        print("Доступные: install, uninstall, status, restart")
