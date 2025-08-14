@echo off
echo ========================================
echo   PaimonCore Boost - 后台驻留工具演示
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
echo [2/4] 检查必要依赖包...
python -c "import numpy, psutil" >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 缺少必要依赖包
    echo 正在安装依赖包...
    pip install numpy psutil colorama
    if errorlevel 1 (
        echo ❌ 依赖包安装失败
        pause
        exit /b 1
    )
)
echo ✅ 依赖包检查通过

REM 显示系统状态
echo.
echo [3/4] 系统状态检查...
python paimon_core_daemon.py --status
if errorlevel 1 (
    echo ❌ 系统状态检查失败
    pause
    exit /b 1
)

REM 启动守护进程演示
echo.
echo [4/4] 启动PaimonCore守护进程...
echo.
echo 🎯 配置说明:
echo    - 监控间隔: 30秒 (可通过 --interval 调整)
echo    - CPU阈值: 20%% (可通过 --threshold 调整)  
echo    - 日志级别: INFO (可通过 --log-level 调整)
echo.
echo 🚀 即将启动守护进程 (按Ctrl+C停止)...
echo.
pause

echo ========================================
echo   PaimonCore Daemon 正在运行中...
echo ========================================
echo.

REM 以默认配置启动守护进程
python paimon_core_daemon.py --interval 30 --threshold 20.0 --log-level INFO

echo.
echo 👋 PaimonCore Daemon 已停止
pause
