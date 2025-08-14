#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工作负载模拟器 - 模拟各种真实工作场景来测试P核激活效果
"""

import time
import threading
import numpy as np
import json
import os
from concurrent.futures import ThreadPoolExecutor
from colorama import init, Fore, Style
import psutil

init(autoreset=True)

class WorkloadSimulator:
    def __init__(self):
        self.is_running = False
        self.workload_threads = []
        
    def simulate_compilation(self, duration=120):
        """模拟代码编译工作负载"""
        print(f"{Fore.CYAN}🔨 开始模拟编译工作负载 ({duration}秒)")
        
        def compilation_task():
            """编译任务模拟 - CPU密集型 + 内存访问"""
            start_time = time.time()
            while time.time() - start_time < duration and self.is_running:
                # 模拟词法分析 - 大量字符串处理
                code_lines = ["int main() { return 0; }" * 1000 for _ in range(100)]
                processed = [line.replace("int", "long").upper() for line in code_lines]
                
                # 模拟语法分析 - 树结构构建
                syntax_tree = {}
                for i in range(1000):
                    syntax_tree[f"node_{i}"] = {"parent": f"node_{i-1}", "children": []}
                
                # 模拟代码优化 - 数学运算
                for _ in range(50):
                    matrix = np.random.rand(20, 20)
                    optimized = np.linalg.inv(matrix @ matrix.T + np.eye(20) * 0.01)
                
                time.sleep(0.01)  # 模拟I/O等待
        
        # 创建多个编译线程
        num_threads = min(4, psutil.cpu_count())
        threads = []
        
        self.is_running = True
        for i in range(num_threads):
            thread = threading.Thread(target=compilation_task, daemon=True)
            thread.start()
            threads.append(thread)
        
        return threads
    
    def simulate_rendering(self, duration=180):
        """模拟图形渲染工作负载"""
        print(f"{Fore.MAGENTA}🎨 开始模拟渲染工作负载 ({duration}秒)")
        
        def rendering_task():
            """渲染任务模拟 - 大量浮点计算"""
            start_time = time.time()
            while time.time() - start_time < duration and self.is_running:
                # 模拟光线追踪计算
                vertices = np.random.rand(1000, 3) * 100
                normals = np.random.rand(1000, 3)
                
                # 模拟光照计算
                light_pos = np.array([50, 50, 50])
                for vertex in vertices[:100]:  # 处理部分顶点避免过载
                    light_dir = light_pos - vertex
                    light_dist = np.linalg.norm(light_dir)
                    intensity = max(0, 1.0 / (1.0 + light_dist * 0.01))
                
                # 模拟纹理采样
                texture_data = np.random.rand(256, 256, 4)  # RGBA纹理
                sampled = texture_data[::4, ::4, :]  # 下采样
                
                # 模拟后处理效果
                blur_kernel = np.ones((5, 5)) / 25
                for channel in range(3):
                    filtered = np.convolve(sampled[:,:,channel].flatten(), 
                                         blur_kernel.flatten(), mode='same')
                
                time.sleep(0.005)  # 模拟GPU同步
        
        # 创建渲染线程
        num_threads = min(6, psutil.cpu_count())
        threads = []
        
        self.is_running = True
        for i in range(num_threads):
            thread = threading.Thread(target=rendering_task, daemon=True)
            thread.start()
            threads.append(thread)
        
        return threads
    
    def simulate_gaming(self, duration=300):
        """模拟游戏工作负载"""
        print(f"{Fore.GREEN}🎮 开始模拟游戏工作负载 ({duration}秒)")
        
        def game_physics_task():
            """游戏物理模拟"""
            start_time = time.time()
            objects = [{"pos": np.random.rand(3), "vel": np.random.rand(3), 
                       "mass": np.random.rand() + 0.1} for _ in range(100)]
            
            while time.time() - start_time < duration and self.is_running:
                # 物理更新
                dt = 0.016  # 60 FPS
                gravity = np.array([0, -9.8, 0])
                
                for obj in objects:
                    # 更新速度和位置
                    obj["vel"] += gravity * dt / obj["mass"]
                    obj["pos"] += obj["vel"] * dt
                    
                    # 边界检查
                    for i in range(3):
                        if obj["pos"][i] < -10 or obj["pos"][i] > 10:
                            obj["vel"][i] *= -0.8  # 反弹
                
                # 碰撞检测 (简化版)
                for i, obj1 in enumerate(objects[:50]):  # 限制检测数量
                    for obj2 in objects[i+1:i+10]:
                        distance = np.linalg.norm(obj1["pos"] - obj2["pos"])
                        if distance < 0.5:  # 碰撞
                            # 简单的弹性碰撞
                            obj1["vel"] *= -0.5
                            obj2["vel"] *= -0.5
                
                time.sleep(0.016)  # 60 FPS 限制
        
        def game_ai_task():
            """游戏AI处理"""
            start_time = time.time()
            agents = [{"pos": np.random.rand(2), "target": np.random.rand(2),
                      "state": "idle"} for _ in range(20)]
            
            while time.time() - start_time < duration and self.is_running:
                for agent in agents:
                    # A*路径规划 (简化版)
                    direction = agent["target"] - agent["pos"]
                    distance = np.linalg.norm(direction)
                    
                    if distance > 0.1:
                        # 移动向目标
                        agent["pos"] += direction / distance * 0.1
                        agent["state"] = "moving"
                    else:
                        # 到达目标，选择新目标
                        agent["target"] = np.random.rand(2) * 10
                        agent["state"] = "idle"
                    
                    # 决策树处理
                    if agent["state"] == "moving":
                        # 障碍物检测和避让
                        for other in agents:
                            if other != agent:
                                other_dist = np.linalg.norm(agent["pos"] - other["pos"])
                                if other_dist < 0.5:
                                    # 避让逻辑
                                    avoid_dir = agent["pos"] - other["pos"]
                                    agent["pos"] += avoid_dir * 0.1
                
                time.sleep(0.033)  # 30 FPS AI更新
        
        # 创建游戏模拟线程
        threads = []
        self.is_running = True
        
        # 物理线程
        for i in range(2):
            thread = threading.Thread(target=game_physics_task, daemon=True)
            thread.start()
            threads.append(thread)
        
        # AI线程
        for i in range(2):
            thread = threading.Thread(target=game_ai_task, daemon=True)
            thread.start()
            threads.append(thread)
        
        return threads
    
    def simulate_machine_learning(self, duration=240):
        """模拟机器学习训练工作负载"""
        print(f"{Fore.BLUE}🤖 开始模拟机器学习工作负载 ({duration}秒)")
        
        def ml_training_task():
            """ML训练模拟"""
            start_time = time.time()
            
            # 模拟数据集
            X = np.random.rand(1000, 50)  # 1000样本，50特征
            y = np.random.rand(1000, 1)   # 目标值
            
            # 模拟神经网络参数
            W1 = np.random.rand(50, 64)
            b1 = np.random.rand(64)
            W2 = np.random.rand(64, 32)
            b2 = np.random.rand(32)
            W3 = np.random.rand(32, 1)
            b3 = np.random.rand(1)
            
            batch_size = 32
            learning_rate = 0.01
            
            while time.time() - start_time < duration and self.is_running:
                # 随机选择一个batch
                indices = np.random.choice(1000, batch_size, replace=False)
                X_batch = X[indices]
                y_batch = y[indices]
                
                # 前向传播
                z1 = X_batch @ W1 + b1
                a1 = np.tanh(z1)  # 激活函数
                
                z2 = a1 @ W2 + b2
                a2 = np.tanh(z2)
                
                z3 = a2 @ W3 + b3
                predictions = z3
                
                # 计算损失
                loss = np.mean((predictions - y_batch) ** 2)
                
                # 反向传播 (简化版)
                d_output = 2 * (predictions - y_batch) / batch_size
                
                # 更新权重 (简化版)
                W3 -= learning_rate * (a2.T @ d_output)
                W2 -= learning_rate * np.random.rand(*W2.shape) * 0.001
                W1 -= learning_rate * np.random.rand(*W1.shape) * 0.001
                
                time.sleep(0.01)  # 模拟数据加载时间
        
        # 创建ML训练线程
        num_threads = min(3, psutil.cpu_count())
        threads = []
        
        self.is_running = True
        for i in range(num_threads):
            thread = threading.Thread(target=ml_training_task, daemon=True)
            thread.start()
            threads.append(thread)
        
        return threads
    
    def run_workload_test(self, workload_type, duration):
        """运行指定类型的工作负载测试"""
        workload_map = {
            "compile": self.simulate_compilation,
            "render": self.simulate_rendering,
            "gaming": self.simulate_gaming,
            "ml": self.simulate_machine_learning
        }
        
        if workload_type not in workload_map:
            print(f"{Fore.RED}❌ 不支持的工作负载类型: {workload_type}")
            return
        
        print(f"{Fore.YELLOW}🚀 开始工作负载模拟测试")
        print(f"📋 类型: {workload_type}")
        print(f"⏱️  持续时间: {duration}秒")
        print(f"💾 CPU核心数: {psutil.cpu_count()}")
        print()
        
        # 启动工作负载
        threads = workload_map[workload_type](duration)
        
        try:
            # 等待完成
            start_time = time.time()
            while time.time() - start_time < duration:
                elapsed = time.time() - start_time
                remaining = duration - elapsed
                progress = elapsed / duration * 100
                
                print(f"\r{Fore.CYAN}进度: {progress:.1f}% | 剩余: {remaining:.0f}秒 | CPU: {psutil.cpu_percent():.1f}%", end="")
                time.sleep(1)
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}⚠️  用户中断测试")
        
        finally:
            self.is_running = False
            
            # 等待线程结束
            for thread in threads:
                thread.join(timeout=1)
        
        print(f"\n{Fore.GREEN}✅ 工作负载测试完成")
    
    def stop_all(self):
        """停止所有工作负载"""
        self.is_running = False

def main():
    simulator = WorkloadSimulator()
    
    print(f"{Fore.CYAN}🧪 SmartBoostTool 工作负载模拟器")
    print("=" * 50)
    print()
    print("可用的工作负载类型:")
    print("1. compile - 编译工作负载 (推荐120秒)")
    print("2. render  - 渲染工作负载 (推荐180秒)")
    print("3. gaming  - 游戏工作负载 (推荐300秒)")
    print("4. ml      - 机器学习工作负载 (推荐240秒)")
    print()
    
    try:
        workload_type = input(f"{Fore.GREEN}请选择工作负载类型 (compile/render/gaming/ml): ").strip().lower()
        
        if workload_type not in ["compile", "render", "gaming", "ml"]:
            print(f"{Fore.RED}❌ 无效的工作负载类型")
            return
        
        duration = input(f"{Fore.GREEN}请输入测试时长(秒，直接回车使用推荐值): ").strip()
        
        # 设置默认持续时间
        default_durations = {
            "compile": 120,
            "render": 180,
            "gaming": 300,
            "ml": 240
        }
        
        if not duration:
            duration = default_durations[workload_type]
        else:
            duration = int(duration)
        
        print(f"\n{Fore.YELLOW}💡 提示: 建议在运行此测试时同时运行P核激活器")
        print(f"   可以在另一个终端运行: python smart_boost.py --mode activate")
        print()
        
        input(f"{Fore.GREEN}准备就绪，按回车开始测试...")
        
        simulator.run_workload_test(workload_type, duration)
        
    except (ValueError, KeyboardInterrupt):
        print(f"\n{Fore.YELLOW}👋 测试已取消")
    except Exception as e:
        print(f"\n{Fore.RED}❌ 测试出错: {e}")

if __name__ == "__main__":
    main()
