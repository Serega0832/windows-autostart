@echo off
:: Установка всех сервисов из services.json
:: Запускать от имени Администратора!

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Запустите от имени Администратора!
    echo Правый клик на файл - "Запуск от имени администратора"
    pause
    exit /b 1
)

set NSSM=%~dp0nssm\nssm.exe
set SCRIPT=%~dp0manage.py

echo === Windows Autostart Manager ===
echo.

:: Проверяем Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python не найден в PATH!
    pause
    exit /b 1
)

:: Запускаем Python скрипт для установки
python "%SCRIPT%" install
echo.
pause
