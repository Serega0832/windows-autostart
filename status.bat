@echo off
set PATH=%USERPROFILE%\AppData\Local\Programs\Python\Python312;%PATH%
python "%~dp0manage.py" status
pause
