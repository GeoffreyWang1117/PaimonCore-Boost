#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaimonCore Boost - Quick Start Script
一键启动脚本，为新用户提供便捷的入门体验

作者: Geoffrey Wang
项目: PaimonCore Boost
"""

import subprocess
from colorama import init, Fore, Style

# 初始化颜色支持
init()

def print_banner():
    """显示PaimonCore Boost启动横幅"""
    banner = f"""
{Fore.CYAN}╔════════════════════════════════════════════════════════════════════════════╗
║                        🎮 PaimonCore Boost v0.1.0                          ║
║               Adaptive Hybrid Core Scheduler for Windows                   ║
║                                                                            ║
║     {Fore.YELLOW}✨ Inspired by Genshin Impact's Idle Boost Phenomenon ✨{Fore.CYAN}         ║
║                                                                            ║
║   "Just like how Paimon helps the Traveler navigate Teyvat,               ║
║    PaimonCore helps your CPU navigate hybrid core scheduling!"            ║
╚════════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)

def show_menu():
    """显示主菜单"""
    print(f"\n{Fore.GREEN}🎯 选择你的冒险模式:{Style.RESET_ALL}")
    print(f"  {Fore.YELLOW}1.{Style.RESET_ALL} 🚀 启动P核激活 (推荐新手)")
    print(f"  {Fore.YELLOW}2.{Style.RESET_ALL} 📊 实时性能监控")  
    print(f"  {Fore.YELLOW}3.{Style.RESET_ALL} 🧪 C++编译基准测试")
    print(f"  {Fore.YELLOW}4.{Style.RESET_ALL} 📈 性能分析报告")
    print(f"  {Fore.YELLOW}5.{Style.RESET_ALL} 🌐 环境条件对比")
    print(f"  {Fore.YELLOW}6.{Style.RESET_ALL} ❓ 项目帮助信息")
    print(f"  {Fore.YELLOW}7.{Style.RESET_ALL} 🚪 退出程序")

def run_command(cmd, description):
    """运行命令并显示状态"""
    print(f"\n{Fore.CYAN}🎮 {description}...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}执行命令: {cmd}{Style.RESET_ALL}")
    
    try:
        subprocess.run(cmd, shell=True, check=True)
        print(f"{Fore.GREEN}✅ 执行完成!{Style.RESET_ALL}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}❌ 执行失败: {e}{Style.RESET_ALL}")
        return False
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⏸️  用户中断操作{Style.RESET_ALL}")
        return False

def show_help():
    """显示帮助信息"""
    help_text = f"""
{Fore.CYAN}🎮 PaimonCore Boost 帮助信息{Style.RESET_ALL}

{Fore.GREEN}📖 项目背景:{Style.RESET_ALL}
受到《原神》游戏后台运行能提升其他游戏性能这一现象启发，
PaimonCore Boost 通过科学的方法激活Intel大小核CPU的P核心，
为各种应用程序提供更稳定和高效的性能表现。

{Fore.GREEN}🎯 核心功能:{Style.RESET_ALL}
• P核心激活: 通过智能算法保持高性能核心活跃
• 性能监控: 实时跟踪CPU使用率、频率、温度
• 基准测试: C++编译性能提升验证(最高11.69%)
• 安全保护: 温度监控和过热保护机制

{Fore.GREEN}💻 系统要求:{Style.RESET_ALL}
• Windows 11 (推荐)
• Intel 12th Gen+ CPU (大小核架构)
• Python 3.8+
• 管理员权限 (某些功能需要)

{Fore.GREEN}🚀 快速开始:{Style.RESET_ALL}
1. 选择"启动P核激活"开始体验
2. 在另一个窗口运行您的目标应用(游戏、编译器等)
3. 观察性能提升效果
4. 使用基准测试验证具体数值

{Fore.GREEN}📊 性能提升预期:{Style.RESET_ALL}
• 高后台占用环境: 平均6.11%，最高11.69%
• 低后台占用环境: 平均1.42%
• 编译任务受益最显著，游戏性能也有提升

{Fore.GREEN}🔗 更多信息:{Style.RESET_ALL}
• GitHub: https://github.com/GeoffreyWang1117/PaimonCore-Boost
• 详细文档: 查看README.md和各个分析报告
• 问题反馈: GitHub Issues

{Fore.YELLOW}"Emergency food? No! Emergency performance boost!" - Paimon{Style.RESET_ALL}
"""
    print(help_text)

def main():
    """主函数"""
    print_banner()
    
    while True:
        show_menu()
        
        try:
            choice = input(f"\n{Fore.YELLOW}请选择 (1-7): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                run_command("python smart_boost.py --mode activate", 
                          "启动P核激活模式")
                
            elif choice == '2':
                run_command("python smart_boost.py --mode monitor", 
                          "启动性能监控模式")
                
            elif choice == '3':
                print(f"\n{Fore.CYAN}🧪 准备运行C++编译基准测试{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}这个测试将对比有/无P核激活的编译性能差异{Style.RESET_ALL}")
                confirm = input("确认开始测试? (y/N): ").lower()
                if confirm == 'y':
                    run_command("python cpp_compilation_benchmark.py", 
                              "运行C++编译基准测试")
                
            elif choice == '4':
                run_command("python analyze_results.py", 
                          "生成性能分析报告")
                
            elif choice == '5':
                run_command("python environment_analyzer.py", 
                          "运行环境条件对比分析")
                
            elif choice == '6':
                show_help()
                
            elif choice == '7':
                print(f"\n{Fore.CYAN}🎮 感谢使用 PaimonCore Boost!{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}愿你的CPU性能如Paimon般给力! ✨{Style.RESET_ALL}")
                break
                
            else:
                print(f"{Fore.RED}❌ 无效选择，请输入1-7之间的数字{Style.RESET_ALL}")
                
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}👋 用户中断，再见!{Style.RESET_ALL}")
            break
        except (ValueError, EOFError) as e:
            print(f"{Fore.RED}❌ 输入错误: {e}{Style.RESET_ALL}")
            
        # 等待用户按键继续
        if choice in ['1', '2', '3', '4', '5']:
            input(f"\n{Fore.CYAN}按回车键返回主菜单...{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
