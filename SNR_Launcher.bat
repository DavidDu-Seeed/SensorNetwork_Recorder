@echo off
setlocal

:: ==========================================
:: 设置窗口标题
title Sensor Network Recorder Launcher
:: ==========================================

:: 1. 切换到当前脚本所在的目录
cd /d "%~dp0"

:: 2. 检查 Python 环境
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ========================================================
    echo [ERROR] Python environment is not detected
    echo --------------------------------------------------------
    echo Please install Python first，and "Add Python to PATH"。
    echo Download at: https://www.python.org/downloads/
    echo ========================================================
    echo.
    pause
    exit /b
)

:: 3. 检查目标脚本是否存在
if not exist "sensor_network_recorder.py" (
    echo.
    echo ==================================================================================
    echo [ERROR] Can not find script: sensor_network_recorder_5.py
    echo ----------------------------------------------------------------------------------
    echo Please make sure that the script and SNR_Launcher.bat are in the same directory
    echo ==================================================================================
    echo.
    pause
    exit /b
)

:: 4. 运行
:RunLoop
cls
echo [SYSTEM] Launching Sensor Network Recorder...

python sensor_network_recorder_5.py

echo.
echo ===========================================================
echo [SYSTEM] Press [ENTER] to run again, press [ESC] to exit...
echo ===========================================================
echo.

:: 监听按键
:: ExitCode 0 = Enter
:: ExitCode 1 = Escape
powershell -Command "$host.UI.RawUI.FlushInputBuffer(); while($true) { $k = $host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown'); if ($k.VirtualKeyCode -eq 13) { exit 0 } elseif ($k.VirtualKeyCode -eq 27) { exit 1 } }"

if %errorlevel% equ 1 (
    goto :ExitApp
) else (
    goto :RunLoop
)

:ExitApp
exit /b
