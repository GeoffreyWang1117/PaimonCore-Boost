@echo off
chcp 65001 >nul
echo.
echo ==========================================
echo    SmartBoostTool - P核激活优化工具
echo ==========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 错误: 未检测到Python安装
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)

echo ✅ Python环境检查通过
echo.

REM 检查依赖包是否安装
echo 📦 检查依赖包...
python -c "import psutil, matplotlib, numpy, pandas, colorama, tqdm" >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  依赖包未完整安装，正在自动安装...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ 依赖包安装失败
        pause
        exit /b 1
    )
    echo ✅ 依赖包安装完成
) else (
    echo ✅ 依赖包检查通过
)

echo.
echo 🎯 启动P核心激活模式...
echo 💡 提示: 按 Ctrl+C 可随时停止
echo.

python smart_boost.py --mode activate

pause
