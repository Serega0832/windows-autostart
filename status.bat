@echo off
:: Статус всех сервисов (не требует админа)
set SCRIPT=%~dp0manage.py
python "%SCRIPT%" status
pause
