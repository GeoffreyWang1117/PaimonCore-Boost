#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaimonCore Monitor Lite - 轻量级GUI监控工具
简化版P/E核监控界面，专注核心功能

作者: Geoffrey Wang
项目: PaimonCore Boost - Adaptive Hybrid Core Scheduler
许可证: Apache License 2.0
版本: v0.1.0
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    import psutil
    import numpy as np
except ImportError as e:
    messagebox.showerror("依赖缺失", f"缺少必要依赖: {e}\n请运行: pip install psutil numpy")
    sys.exit(1)

class PaimonCoreLiteMonitor:
    """PaimonCore 轻量级监控工具"""
    
    def __init__(self):
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("PaimonCore Lite Monitor v0.1.0 - P核监控")
        self.root.geometry("800x500")
        self.root.configure(bg='#f0f0f0')
        
        # 监控控制
        self.monitoring = False
        self.monitor_thread = None
        self.daemon_process = None
        
        # 创建GUI
        self.create_widgets()
        
        # 启动监控
        self.start_monitoring()
        
        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def create_widgets(self):
        """创建GUI组件"""
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 标题
        title_label = ttk.Label(main_frame, text="🎮 PaimonCore Boost - P核监控面板", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # 创建控制面板
        self.create_control_panel(main_frame)
        
        # 创建状态显示
        self.create_status_display(main_frame)
        
        # 创建简单图表
        self.create_simple_chart(main_frame)
        
        # 创建日志面板
        self.create_log_panel(main_frame)
        
    def create_control_panel(self, parent):
        """创建控制面板"""
        control_frame = ttk.LabelFrame(parent, text="🎛️ 控制面板", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 守护进程控制
        daemon_frame = ttk.Frame(control_frame)
        daemon_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(daemon_frame, text="后台守护进程:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        
        self.daemon_status_var = tk.StringVar(value="已停止")
        self.daemon_status_label = ttk.Label(daemon_frame, textvariable=self.daemon_status_var, 
                                            foreground="red", font=("Arial", 10, "bold"))
        self.daemon_status_label.pack(side=tk.LEFT, padx=(10, 0))
        
        self.start_daemon_btn = ttk.Button(daemon_frame, text="启动守护进程", command=self.start_daemon)
        self.start_daemon_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
        self.stop_daemon_btn = ttk.Button(daemon_frame, text="停止守护进程", command=self.stop_daemon)
        self.stop_daemon_btn.pack(side=tk.RIGHT, padx=5)
        self.stop_daemon_btn.configure(state=tk.DISABLED)
        
        # 参数配置
        params_frame = ttk.Frame(control_frame)
        params_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(params_frame, text="监控间隔:").pack(side=tk.LEFT)
        self.interval_var = tk.StringVar(value="5")
        ttk.Entry(params_frame, textvariable=self.interval_var, width=5).pack(side=tk.LEFT, padx=(5, 5))
        ttk.Label(params_frame, text="秒").pack(side=tk.LEFT)
        
        ttk.Label(params_frame, text="CPU阈值:").pack(side=tk.LEFT, padx=(20, 5))
        self.threshold_var = tk.StringVar(value="20.0")
        ttk.Entry(params_frame, textvariable=self.threshold_var, width=5).pack(side=tk.LEFT, padx=5)
        ttk.Label(params_frame, text="%").pack(side=tk.LEFT)
        
        # 手动P核激活
        manual_frame = ttk.Frame(control_frame)
        manual_frame.pack(fill=tk.X)
        
        self.manual_btn = ttk.Button(manual_frame, text="🚀 手动激活P核", command=self.manual_activate)
        self.manual_btn.pack(side=tk.LEFT)
        
        ttk.Label(manual_frame, text="(测试P核激活效果)", foreground="gray").pack(side=tk.LEFT, padx=(10, 0))
        
    def create_status_display(self, parent):
        """创建状态显示"""
        status_frame = ttk.LabelFrame(parent, text="📊 实时状态", padding=10)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 创建状态网格
        grid_frame = ttk.Frame(status_frame)
        grid_frame.pack(fill=tk.X)
        
        # 第一行：基础指标
        row1 = ttk.Frame(grid_frame)
        row1.pack(fill=tk.X, pady=(0, 10))
        
        # CPU使用率
        cpu_frame = ttk.Frame(row1)
        cpu_frame.pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Label(cpu_frame, text="CPU总使用率:", font=("Arial", 9, "bold")).pack()
        self.cpu_value = ttk.Label(cpu_frame, text="0.0%", font=("Arial", 20, "bold"), foreground="blue")
        self.cpu_value.pack()
        
        # 内存使用率
        mem_frame = ttk.Frame(row1)
        mem_frame.pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Label(mem_frame, text="内存使用率:", font=("Arial", 9, "bold")).pack()
        self.mem_value = ttk.Label(mem_frame, text="0.0%", font=("Arial", 20, "bold"), foreground="green")
        self.mem_value.pack()
        
        # 第二行：P/E核状态
        row2 = ttk.Frame(grid_frame)
        row2.pack(fill=tk.X)
        
        # P核状态
        p_core_frame = ttk.Frame(row2)
        p_core_frame.pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Label(p_core_frame, text="P核状态:", font=("Arial", 9, "bold")).pack()
        self.p_core_indicator = ttk.Label(p_core_frame, text="●", font=("Arial", 30), foreground="gray")
        self.p_core_indicator.pack()
        self.p_core_text = ttk.Label(p_core_frame, text="空闲", font=("Arial", 10))
        self.p_core_text.pack()
        
        # E核状态
        e_core_frame = ttk.Frame(row2)
        e_core_frame.pack(side=tk.LEFT, expand=True, fill=tk.X)
        ttk.Label(e_core_frame, text="E核状态:", font=("Arial", 9, "bold")).pack()
        self.e_core_indicator = ttk.Label(e_core_frame, text="●", font=("Arial", 30), foreground="gray")
        self.e_core_indicator.pack()
        self.e_core_text = ttk.Label(e_core_frame, text="空闲", font=("Arial", 10))
        self.e_core_text.pack()
        
    def create_simple_chart(self, parent):
        """创建简单的文本图表"""
        chart_frame = ttk.LabelFrame(parent, text="📈 CPU使用率历史 (文本图表)", padding=10)
        chart_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 文本图表
        self.chart_text = tk.Text(chart_frame, height=8, width=80, font=("Consolas", 8))
        chart_scroll = ttk.Scrollbar(chart_frame, orient=tk.VERTICAL, command=self.chart_text.yview)
        self.chart_text.configure(yscrollcommand=chart_scroll.set)
        
        self.chart_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        chart_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # CPU历史数据
        self.cpu_history = []
        
    def create_log_panel(self, parent):
        """创建日志面板"""
        log_frame = ttk.LabelFrame(parent, text="📋 系统日志", padding=5)
        log_frame.pack(fill=tk.X)
        
        self.log_text = tk.Text(log_frame, height=4, wrap=tk.WORD, font=("Consolas", 9))
        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scroll.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 添加欢迎信息
        self.add_log("🎮 PaimonCore Lite Monitor 启动完成！")
        self.add_log("💡 提示：点击'启动守护进程'开始P核监控")
        
    def add_log(self, message):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, full_message)
        self.log_text.see(tk.END)
        
        # 限制日志行数
        lines = int(self.log_text.index('end-1c').split('.')[0])
        if lines > 50:
            self.log_text.delete('1.0', '10.0')
            
    def start_daemon(self):
        """启动守护进程"""
        if self.daemon_process:
            return
            
        try:
            interval = self.interval_var.get()
            threshold = self.threshold_var.get()
            
            # 启动守护进程
            cmd = [sys.executable, "paimon_core_daemon.py", 
                   "--background", "--interval", interval, "--threshold", threshold]
            
            self.daemon_process = subprocess.Popen(cmd, 
                                                 stdout=subprocess.PIPE, 
                                                 stderr=subprocess.PIPE,
                                                 creationflags=subprocess.CREATE_NO_WINDOW)
            
            # 更新UI
            self.daemon_status_var.set("运行中")
            self.daemon_status_label.configure(foreground="green")
            self.start_daemon_btn.configure(state=tk.DISABLED)
            self.stop_daemon_btn.configure(state=tk.NORMAL)
            
            self.add_log(f"✅ 守护进程已启动 (间隔:{interval}s, 阈值:{threshold}%)")
            
        except Exception as e:
            messagebox.showerror("启动失败", f"无法启动守护进程: {e}")
            
    def stop_daemon(self):
        """停止守护进程"""
        if not self.daemon_process:
            return
            
        try:
            self.daemon_process.terminate()
            self.daemon_process = None
            
            # 更新UI
            self.daemon_status_var.set("已停止")
            self.daemon_status_label.configure(foreground="red")
            self.start_daemon_btn.configure(state=tk.NORMAL)
            self.stop_daemon_btn.configure(state=tk.DISABLED)
            
            self.add_log("⏹️ 守护进程已停止")
            
        except Exception as e:
            messagebox.showerror("停止失败", f"无法停止守护进程: {e}")
            
    def manual_activate(self):
        """手动激活P核"""
        def activate():
            try:
                self.add_log("🚀 手动激活P核中...")
                
                # 执行计算密集型任务激活P核
                for i in range(3):
                    # 矩阵运算
                    size = 600
                    a = np.random.rand(size, size)
                    b = np.random.rand(size, size)
                    result = np.dot(a, b)
                    time.sleep(0.1)
                    
                self.add_log("✅ P核激活完成")
                
            except Exception as e:
                self.add_log(f"❌ P核激活失败: {e}")
                
        # 在后台线程执行
        threading.Thread(target=activate, daemon=True).start()
        
    def update_status(self):
        """更新状态显示"""
        try:
            # 获取系统信息
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            cpu_percents = psutil.cpu_percent(interval=0.1, percpu=True)
            
            # 更新基础指标
            self.cpu_value.configure(text=f"{cpu_percent:.1f}%")
            self.mem_value.configure(text=f"{memory.percent:.1f}%")
            
            # 简单的P/E核检测
            total_cores = len(cpu_percents)
            p_core_count = total_cores // 2
            
            if total_cores >= 2:
                p_core_usage = np.mean(cpu_percents[:p_core_count]) if p_core_count > 0 else cpu_percent
                e_core_usage = np.mean(cpu_percents[p_core_count:]) if p_core_count < total_cores else 0
            else:
                p_core_usage = cpu_percent
                e_core_usage = 0
                
            # 更新P核状态
            threshold = float(self.threshold_var.get())
            if p_core_usage > threshold:
                self.p_core_indicator.configure(foreground="orange")
                self.p_core_text.configure(text=f"激活 {p_core_usage:.1f}%")
                
                # 检测新的激活事件
                if len(self.cpu_history) >= 2:
                    prev_usage = self.cpu_history[-1] if self.cpu_history else 0
                    if prev_usage <= threshold:  # 刚刚激活
                        self.add_log(f"🔥 P核激活! 使用率: {p_core_usage:.1f}%")
            else:
                self.p_core_indicator.configure(foreground="gray")
                self.p_core_text.configure(text="空闲")
                
            # 更新E核状态
            if e_core_usage > 20:
                self.e_core_indicator.configure(foreground="green")
                self.e_core_text.configure(text=f"工作 {e_core_usage:.1f}%")
            else:
                self.e_core_indicator.configure(foreground="gray")
                self.e_core_text.configure(text="空闲")
                
            # 更新CPU历史
            self.cpu_history.append(cpu_percent)
            if len(self.cpu_history) > 60:  # 保留60个数据点
                self.cpu_history.pop(0)
                
            # 更新简单图表
            self.update_text_chart()
            
        except Exception as e:
            self.add_log(f"❌ 状态更新异常: {e}")
            
    def update_text_chart(self):
        """更新文本图表"""
        if len(self.cpu_history) < 2:
            return
            
        try:
            self.chart_text.delete('1.0', tk.END)
            
            # 生成简单的ASCII图表
            chart_lines = []
            
            # 图表标题
            chart_lines.append("CPU使用率历史 (最近60秒)\n")
            chart_lines.append("100% |" + "-" * 50 + "\n")
            
            # 将CPU使用率转换为图表
            for i, usage in enumerate(self.cpu_history[-20:]):  # 显示最近20个点
                bar_length = int(usage * 40 / 100)  # 缩放到40个字符宽度
                bar = "█" * bar_length + "░" * (40 - bar_length)
                line = f"{usage:5.1f}% |{bar}| {usage:.1f}%\n"
                chart_lines.append(line)
                
            chart_lines.append("  0% |" + "-" * 50 + "\n")
            chart_lines.append(f"当前时间: {datetime.now().strftime('%H:%M:%S')}\n")
            
            # 显示图表
            for line in chart_lines:
                self.chart_text.insert(tk.END, line)
                
        except Exception as e:
            self.chart_text.insert(tk.END, f"图表更新错误: {e}\n")
            
    def monitor_loop(self):
        """监控循环"""
        while self.monitoring:
            try:
                self.update_status()
                time.sleep(1)  # 每秒更新
            except Exception as e:
                print(f"监控循环异常: {e}")
                time.sleep(1)
                
    def start_monitoring(self):
        """启动监控"""
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self.monitor_loop, daemon=True)
            self.monitor_thread.start()
            
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        
    def on_closing(self):
        """关闭窗口"""
        self.stop_monitoring()
        self.stop_daemon()
        self.root.quit()
        self.root.destroy()
        
    def run(self):
        """运行应用"""
        self.root.mainloop()

def main():
    """主程序"""
    try:
        app = PaimonCoreLiteMonitor()
        app.run()
    except Exception as e:
        messagebox.showerror("程序错误", f"应用程序启动失败: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())
