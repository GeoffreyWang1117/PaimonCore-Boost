@echo off
echo ========================================
echo   PaimonCore Monitor - 图形化监控工具
echo ========================================
echo.

REM 检查Python环境
echo [1/4] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python环境
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python环境检查通过

REM 检查依赖包
echo.
echo [2/4] 检查GUI依赖包...
python -c "import tkinter, matplotlib, numpy, psutil" >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 缺少GUI依赖包
    echo 正在安装依赖包...
    pip install matplotlib numpy psutil
    if errorlevel 1 (
        echo ❌ 依赖包安装失败
        pause
        exit /b 1
    )
)
echo ✅ GUI依赖包检查通过

REM 检查核心文件
echo.
echo [3/4] 检查核心文件...
if not exist "paimon_core_daemon.py" (
    echo ❌ 错误: 未找到 paimon_core_daemon.py
    echo 请确保文件在当前目录
    pause
    exit /b 1
)

if not exist "paimon_core_monitor.py" (
    echo ❌ 错误: 未找到 paimon_core_monitor.py  
    echo 请确保文件在当前目录
    pause
    exit /b 1
)
echo ✅ 核心文件检查通过

REM 启动GUI应用
echo.
echo [4/4] 启动PaimonCore Monitor GUI...
echo.
echo 🎮 功能特性:
echo    ✨ 实时P/E核监控可视化
echo    🎛️ 图形化守护进程控制
echo    📊 性能指标动态图表
echo    🚀 手动P核激活测试
echo    📋 实时日志记录
echo.
echo 🚀 正在启动图形化监控工具...
echo 💡 提示: 关闭窗口即可退出程序
echo.
pause

echo ========================================
echo   PaimonCore Monitor 正在运行...
echo ========================================
echo.

REM 启动GUI应用
python paimon_core_monitor.py

echo.
echo 👋 PaimonCore Monitor 已关闭
pause
