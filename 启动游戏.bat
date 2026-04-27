@echo off
chcp 65001
title 勇者传说 - 横版闯关

echo ========================================
echo      勇者传说 - 横版闯关冒险游戏
echo ========================================
echo.

cd /d "%~dp0"

echo 正在检查依赖...
python -c "import pygame; import PySide6; print('依赖检查通过！')" 2>nul
if errorlevel 1 (
    echo 正在安装必要的依赖...
    pip install pygame-ce pyside6 -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo.
echo 启动游戏中...
echo.

python main.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo 游戏发生错误，请检查上述错误信息
    echo ========================================
    pause
)
