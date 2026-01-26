#!/bin/bash

# ==========================================
# 设置窗口标题
# ==========================================
echo -ne "\033]0;Sensor Network Recorder Launcher\007"

# 1. 切换到当前目录
cd "$(dirname "\$0")"

# ==========================================
# 2. 检查 Python 环境
# ==========================================
if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
else
    echo
    echo "============================================================="
    echo -e "\033[31m[ERROR] Python environment is not detected!\033[0m"
    echo "-------------------------------------------------------------"
    echo "Please install Python first, and add to PATH"
    echo "============================================================="
    echo
    read -n 1 -s -r -p "Press any key to exit..."
    exit 1
fi

# ==========================================
# 3. 检查脚本是否存在
# ==========================================
TARGET_SCRIPT="sensor_network_recorder.py"
if [ ! -f "$TARGET_SCRIPT" ]; then
    echo
    echo "==============================================================================="
    echo "\033[31m[ERROR] Can not find script: $TARGET_SCRIPT\033[0m"
    echo "-------------------------------------------------------------------------------"
    echo "Please make sure that the script and SNR_Launcher.bat are in the same directory"
    echo "==============================================================================="
    echo
    read -n 1 -s -r -p "Press any key to exit..."
    exit 1
fi

# ==========================================
# 4. 主循环
# ==========================================
while true; do
    clear
    echo "[SYSTEM] Launching Sensor Network Recorder..."

    # 运行
    "$PYTHON_CMD" "$TARGET_SCRIPT"

    echo
    echo "==========================================================="
    echo "[SYSTEM] Press [ENTER] to run again, press [ESC] to exit..."
    echo "==========================================================="

    # 监听按键
    while true; do
        # -r: 不处理转义字符
        # -s: 静默模式（不回显按键）
        # -n 1: 只读取 1 个字符
        read -rsn1 key

        # 检测 Enter 键 (read 读取到的 key 为空字符串)
        if [[ -z "$key" ]]; then
            break 
        fi

        # 检测 Esc 键 (ASCII 27，Bash 中写作 $'\e')
        if [[ "$key" == $'\e' ]]; then
            echo "Exiting..."
            exit 0
        fi

        # 如果按了其他键，忽略
    done
done
