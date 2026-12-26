@echo off
setlocal
cd /d "%~dp0"

rem Сначала пробуем стандартный Python Launcher.
where py >nul 2>nul
if not errorlevel 1 (
    py -3 src\unlock_assistant.py
    if errorlevel 1 (
        echo.
        echo Не удалось запустить программу через Python Launcher.
        echo Проверьте установку Python и наличие модуля Tkinter.
        pause
        exit /b 1
    )
    exit /b 0
)

rem Если Launcher отсутствует, пробуем команду python.
where python >nul 2>nul
if not errorlevel 1 (
    python src\unlock_assistant.py
    if errorlevel 1 (
        echo.
        echo Не удалось запустить программу через Python.
        echo Проверьте установку Python и наличие модуля Tkinter.
        pause
        exit /b 1
    )
    exit /b 0
)

echo Python не найден на этом компьютере.
echo.
echo Установите Python 3.10 или новее с официального сайта:
echo https://www.python.org/downloads/windows/
echo.
echo Во время установки включите пункт "Add python.exe to PATH".
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 1
