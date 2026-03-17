# Windows Autostart Manager

Управление автозапуском Python-скриптов как Windows-сервисов через NSSM.

## Быстрый старт на новой машине

1. Клонируй репозиторий
2. Отредактируй `services.json` — укажи пути к проектам
3. Запусти `install.bat` от имени Администратора

## Файлы

| Файл | Описание |
|------|----------|
| `services.json` | Список сервисов для автозапуска |
| `install.bat` | Установить все сервисы (требует Админа) |
| `uninstall.bat` | Удалить все сервисы |
| `status.bat` | Проверить статус сервисов |
| `manage.py` | Скрипт управления |
| `nssm/nssm.exe` | Менеджер сервисов |

## services.json формат

```json
[
  {
    "name": "ИмяСервиса",
    "description": "Описание",
    "python": "venv\\Scripts\\python.exe",
    "script": "main.py",
    "workdir": "C:\\projects\\my-project",
    "env": {
      "KEY": "value"
    }
  }
]
```

## Команды

```powershell
# Установить (от Админа)
.\install.bat

# Статус
.\status.bat

# Удалить (от Админа)
.\uninstall.bat

# Через Python напрямую
python manage.py status
python manage.py restart
```
