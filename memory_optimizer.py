#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaimonCore Boost - Memory Optimizer
"就像派蒙帮旅行者整理背包，PaimonCore帮CPU整理内存空间"

版本: v0.1.1
作者: Geoffrey Wang
许可证: Apache License 2.0

灵感来源:
- 原神的智能内存管理机制
- 游戏运行时的内存优化策略
- 用户态下的安全内存清理
"""

import os
import sys
import time
import json
import ctypes
import psutil
import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime, timedelta

# Windows API 常量
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100

@dataclass
class ProcessMemoryInfo:
    """进程内存信息"""
    pid: int
    name: str
    memory_mb: float
    working_set_mb: float
    private_bytes_mb: float
    gpu_memory_mb: float = 0.0
    cpu_usage: float = 0.0
    gpu_usage: float = 0.0
    is_suspicious: bool = False
    growth_rate: float = 0.0

class GenshinInspiredMemoryManager:
    """基于原神优化策略的内存管理器"""
    
    def __init__(self, config_path: str = "memory_config.json"):
        self.config = self._load_config(config_path)
        self.memory_threshold = self.config.get("memory_threshold", 0.8)
        self.cleanup_interval = self.config.get("cleanup_interval", 300)
        self.process_history: Dict[int, List[float]] = {}
        self.whitelist = set(self.config.get("whitelist_processes", [
            'dwm.exe', 'csrss.exe', 'winlogon.exe', 'explorer.exe',
            'svchost.exe', 'System', 'Registry', 'smss.exe'
        ]))
        
        # 设置日志
        self.logger = self._setup_logger()
        
        # Windows API
        try:
            self.kernel32 = ctypes.windll.kernel32
            self.psapi = ctypes.windll.psapi
            self.user32 = ctypes.windll.user32
        except Exception as e:
            self.logger.error(f"无法加载Windows API: {e}")
            raise
    
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        default_config = {
            "memory_threshold": 0.8,
            "cleanup_interval": 300,
            "aggressive_mode": False,
            "whitelist_processes": [
                'dwm.exe', 'csrss.exe', 'winlogon.exe', 'explorer.exe'
            ],
            "min_memory_to_clean_mb": 100,
            "max_history_points": 20
        }
        
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    default_config.update(config)
        except Exception as e:
            print(f"配置文件加载失败，使用默认配置: {e}")
        
        return default_config
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录"""
        logger = logging.getLogger('MemoryOptimizer')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            # 文件处理器
            file_handler = logging.FileHandler('memory_optimizer.log', encoding='utf-8')
            file_handler.setLevel(logging.INFO)
            
            # 控制台处理器  
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.WARNING)
            
            # 格式化器
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
        
        return logger
    
    def get_system_memory_info(self) -> Dict[str, float]:
        """获取系统内存信息"""
        try:
            memory = psutil.virtual_memory()
            return {
                'total_gb': memory.total / (1024**3),
                'available_gb': memory.available / (1024**3),
                'used_gb': memory.used / (1024**3),
                'usage_percent': memory.percent,
                'free_gb': memory.free / (1024**3)
            }
        except Exception as e:
            self.logger.error(f"获取系统内存信息失败: {e}")
            return {}
    
    def get_process_memory_info(self, process: psutil.Process) -> Optional[ProcessMemoryInfo]:
        """获取进程详细内存信息"""
        try:
            # 基础信息
            memory_info = process.memory_info()
            memory_percent = process.memory_percent()
            
            # CPU使用率
            try:
                cpu_usage = process.cpu_percent()
            except:
                cpu_usage = 0.0
            
            # 构建进程信息
            proc_info = ProcessMemoryInfo(
                pid=process.pid,
                name=process.name(),
                memory_mb=memory_info.rss / (1024**2),
                working_set_mb=memory_info.rss / (1024**2),
                private_bytes_mb=getattr(memory_info, 'private', 0) / (1024**2),
                cpu_usage=cpu_usage
            )
            
            # 检查是否可疑 (高内存低CPU使用率)
            if proc_info.memory_mb > 100 and proc_info.cpu_usage < 1.0:
                proc_info.is_suspicious = True
            
            return proc_info
            
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            return None
        except Exception as e:
            self.logger.warning(f"获取进程 {process.pid} 内存信息失败: {e}")
            return None
    
    def detect_memory_leaks(self) -> List[ProcessMemoryInfo]:
        """检测可能的内存泄漏进程"""
        suspicious_processes = []
        current_time = time.time()
        
        try:
            for process in psutil.process_iter(['pid', 'name']):
                try:
                    proc_info = self.get_process_memory_info(process)
                    if not proc_info:
                        continue
                    
                    # 跳过白名单进程
                    if proc_info.name.lower() in [p.lower() for p in self.whitelist]:
                        continue
                    
                    # 记录内存使用历史
                    if proc_info.pid not in self.process_history:
                        self.process_history[proc_info.pid] = []
                    
                    history = self.process_history[proc_info.pid]
                    history.append(proc_info.memory_mb)
                    
                    # 保持历史记录大小
                    max_points = self.config.get("max_history_points", 20)
                    if len(history) > max_points:
                        history = history[-max_points:]
                        self.process_history[proc_info.pid] = history
                    
                    # 计算增长率 (需要至少5个数据点)
                    if len(history) >= 5:
                        recent_avg = sum(history[-3:]) / 3
                        older_avg = sum(history[:3]) / 3
                        growth_rate = recent_avg - older_avg
                        proc_info.growth_rate = growth_rate
                        
                        # 检测异常增长
                        if (growth_rate > 50 and  # 增长超过50MB
                            proc_info.memory_mb > self.config.get("min_memory_to_clean_mb", 100)):
                            proc_info.is_suspicious = True
                            suspicious_processes.append(proc_info)
                    
                    # 检测高内存使用但低活跃度
                    elif (proc_info.memory_mb > 200 and 
                          proc_info.cpu_usage < 0.5):
                        suspicious_processes.append(proc_info)
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
        except Exception as e:
            self.logger.error(f"内存泄漏检测失败: {e}")
        
        return suspicious_processes
    
    def compress_process_working_set(self, pid: int) -> bool:
        """压缩指定进程的工作集"""
        try:
            # 获取进程句柄
            process_handle = self.kernel32.OpenProcess(
                PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA, 
                False, 
                pid
            )
            
            if not process_handle:
                return False
            
            # 压缩工作集
            result = self.kernel32.SetProcessWorkingSetSize(
                process_handle,
                -1,  # 最小工作集大小(自动)
                -1   # 最大工作集大小(自动)  
            )
            
            # 关闭句柄
            self.kernel32.CloseHandle(process_handle)
            
            return bool(result)
            
        except Exception as e:
            self.logger.warning(f"压缩进程 {pid} 工作集失败: {e}")
            return False
    
    def clean_system_cache(self) -> bool:
        """清理系统文件缓存"""
        try:
            # 清理系统文件缓存
            result = self.kernel32.SetSystemFileCacheSize(
                -1,  # 最小缓存大小(自动)
                -1,  # 最大缓存大小(自动) 
                0    # 标志
            )
            
            if result:
                self.logger.info("系统缓存清理成功")
                return True
            else:
                self.logger.warning("系统缓存清理失败")
                return False
                
        except Exception as e:
            self.logger.error(f"清理系统缓存时出错: {e}")
            return False
    
    def genshin_style_cleanup(self) -> Dict[str, Any]:
        """原神风格的内存清理策略"""
        cleanup_results = {
            'start_time': datetime.now(),
            'processes_cleaned': 0,
            'memory_freed_mb': 0,
            'cache_cleaned': False,
            'suspicious_processes': []
        }
        
        try:
            # 获取清理前的内存状态
            memory_before = self.get_system_memory_info()
            
            # 1. 检测可疑进程
            suspicious = self.detect_memory_leaks()
            cleanup_results['suspicious_processes'] = [
                {
                    'name': p.name, 
                    'pid': p.pid, 
                    'memory_mb': p.memory_mb,
                    'growth_rate': p.growth_rate
                }
                for p in suspicious
            ]
            
            # 2. 压缩可疑进程的工作集
            for proc_info in suspicious:
                if self.compress_process_working_set(proc_info.pid):
                    cleanup_results['processes_cleaned'] += 1
                    self.logger.info(f"已优化进程: {proc_info.name} (PID: {proc_info.pid})")
            
            # 3. 清理系统缓存
            if self.clean_system_cache():
                cleanup_results['cache_cleaned'] = True
            
            # 4. 计算释放的内存
            memory_after = self.get_system_memory_info()
            if memory_before and memory_after:
                memory_freed = memory_before['used_gb'] - memory_after['used_gb']
                cleanup_results['memory_freed_mb'] = memory_freed * 1024
            
            cleanup_results['end_time'] = datetime.now()
            
            self.logger.info(f"清理完成: 优化了 {cleanup_results['processes_cleaned']} 个进程")
            
            return cleanup_results
            
        except Exception as e:
            self.logger.error(f"内存清理失败: {e}")
            cleanup_results['error'] = str(e)
            return cleanup_results
    
    def monitor_and_optimize(self, duration_minutes: int = 0):
        """持续监控并优化内存使用"""
        self.logger.info("开始内存监控和优化...")
        
        start_time = time.time()
        
        try:
            while True:
                # 检查运行时间
                if duration_minutes > 0:
                    elapsed = (time.time() - start_time) / 60
                    if elapsed >= duration_minutes:
                        break
                
                # 获取系统内存使用情况
                memory_info = self.get_system_memory_info()
                
                if memory_info and memory_info['usage_percent'] > self.memory_threshold * 100:
                    self.logger.warning(f"内存使用率过高: {memory_info['usage_percent']:.1f}%")
                    
                    # 触发原神式清理
                    results = self.genshin_style_cleanup()
                    
                    # 记录清理结果
                    if results['processes_cleaned'] > 0:
                        self.logger.info(
                            f"清理成功: 优化 {results['processes_cleaned']} 个进程, "
                            f"释放 {results['memory_freed_mb']:.1f}MB 内存"
                        )
                
                # 等待下次检查
                time.sleep(self.cleanup_interval)
                
        except KeyboardInterrupt:
            self.logger.info("用户中断，停止监控")
        except Exception as e:
            self.logger.error(f"监控过程中出错: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='PaimonCore Memory Optimizer v0.1.1')
    parser.add_argument('--mode', choices=['scan', 'clean', 'monitor'], 
                       default='scan', help='运行模式')
    parser.add_argument('--duration', type=int, default=0,
                       help='监控持续时间(分钟), 0表示持续运行')
    parser.add_argument('--config', default='memory_config.json',
                       help='配置文件路径')
    
    args = parser.parse_args()
    
    try:
        optimizer = GenshinInspiredMemoryManager(args.config)
        
        if args.mode == 'scan':
            print("🔍 扫描可疑进程...")
            suspicious = optimizer.detect_memory_leaks()
            
            if suspicious:
                print(f"\n发现 {len(suspicious)} 个可疑进程:")
                for proc in suspicious:
                    print(f"  • {proc.name} (PID: {proc.pid}) - "
                          f"{proc.memory_mb:.1f}MB, 增长: {proc.growth_rate:.1f}MB")
            else:
                print("✅ 未发现可疑进程")
        
        elif args.mode == 'clean':
            print("🧹 执行内存清理...")
            results = optimizer.genshin_style_cleanup()
            print(f"✅ 清理完成: 优化了 {results['processes_cleaned']} 个进程")
            
        elif args.mode == 'monitor':
            print("👁️ 开始内存监控...")
            optimizer.monitor_and_optimize(args.duration)
            
    except Exception as e:
        print(f"❌ 程序运行失败: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
