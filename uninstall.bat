@echo off
:: Удаление всех сервисов
:: Запускать от имени Администратора!

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Запустите от имени Администратора!
    pause
    exit /b 1
)

set SCRIPT=%~dp0manage.py
python "%SCRIPT%" uninstall
echo.
pause
