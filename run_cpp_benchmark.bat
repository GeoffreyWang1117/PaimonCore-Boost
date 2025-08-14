@echo off
chcp 65001 >nul
title SmartBoostTool - C++编译性能测试
color 0E

echo.
echo =============================================
echo     SmartBoostTool - C++编译性能基准测试
echo =============================================
echo.
echo 🎯 这个测试将验证P核激活对编译性能的实际影响
echo.
echo 📋 测试包含:
echo    • 模板元编程密集型代码 (template_heavy.cpp)
echo    • 头文件包含密集型代码 (header_heavy.cpp)  
echo    • 编译器优化密集型代码 (optimization_heavy.cpp)
echo.
echo 🔧 使用的编译器:
echo    • MSVC v143 (Visual Studio 2022)
echo    • Clang 19.1 (LLVM)
echo.
echo ⏱️  预计测试时间: 5-10分钟
echo.

set /p confirm=准备开始C++编译基准测试吗？(Y/N): 
if /i not "%confirm%"=="Y" goto end

echo.
echo 🚀 启动C++编译基准测试...
echo.

C:/Users/wzhh9/AppData/Local/Microsoft/WindowsApps/python3.13.exe cpp_compilation_benchmark.py

echo.
echo ✅ C++编译基准测试完成!
echo.
echo 💡 查看测试结果:
echo    • 结果文件保存在 cpp_compile_results/ 目录
echo    • 可以使用文本编辑器打开 .json 文件查看详细数据
echo    • 建议对比 baseline_no_boost 和 baseline_with_boost 的结果
echo.

:end
pause
