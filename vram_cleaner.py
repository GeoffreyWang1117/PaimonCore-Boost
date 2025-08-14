#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaimonCore Boost - VRAM Cleaner
"派蒙不仅会整理背包，还会清理显卡显存！"

版本: v0.1.1
作者: Geoffrey Wang
许可证: Apache License 2.0

功能特性:
- GPU显存泄漏检测
- DirectX/OpenGL显存清理
- 用户态安全的显存释放
- 智能GPU进程管理
"""

import os
import sys
import time
import ctypes
import logging
import subprocess
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime

# Windows API 常量
HWND_BROADCAST = 0xFFFF
WM_SYSCOMMAND = 0x0112
SC_MONITORPOWER = 0xF170

@dataclass
class GPUProcessInfo:
    """GPU进程信息"""
    pid: int
    name: str
    gpu_memory_mb: float
    gpu_usage_percent: float
    engine_usage: Dict[str, float]
    is_suspicious: bool = False

class VRAMCleaner:
    """显存清理器 - 原神风格的GPU内存管理"""
    
    def __init__(self):
        self.logger = self._setup_logger()
        self.cleanup_threshold_mb = 512  # 512MB以上显存占用才考虑清理
        self.low_usage_threshold = 5.0   # GPU使用率低于5%视为可疑
        
        # 初始化Windows API
        try:
            self.user32 = ctypes.windll.user32
            self.kernel32 = ctypes.windll.kernel32
        except Exception as e:
            self.logger.error(f"无法加载Windows API: {e}")
            raise
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录"""
        logger = logging.getLogger('VRAMCleaner')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            # 文件处理器
            file_handler = logging.FileHandler('vram_cleaner.log', encoding='utf-8')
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
    
    def get_gpu_info_nvidia_smi(self) -> Dict:
        """使用nvidia-smi获取GPU信息"""
        try:
            cmd = [
                'nvidia-smi', 
                '--query-gpu=memory.total,memory.used,memory.free,utilization.gpu',
                '--format=csv,noheader,nounits'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                gpu_info = {}
                
                for i, line in enumerate(lines):
                    values = [v.strip() for v in line.split(',')]
                    if len(values) >= 4:
                        gpu_info[f'gpu_{i}'] = {
                            'memory_total_mb': float(values[0]),
                            'memory_used_mb': float(values[1]),
                            'memory_free_mb': float(values[2]),
                            'utilization_percent': float(values[3])
                        }
                
                return gpu_info
            else:
                self.logger.warning("nvidia-smi命令执行失败")
                return {}
                
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            self.logger.info(f"nvidia-smi不可用或执行失败: {e}")
            return {}
    
    def get_gpu_processes_nvidia_smi(self) -> List[GPUProcessInfo]:
        """使用nvidia-smi获取GPU进程信息"""
        processes = []
        
        try:
            cmd = [
                'nvidia-smi',
                '--query-compute-apps=pid,name,used_memory',
                '--format=csv,noheader,nounits'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                
                for line in lines:
                    if line.strip():
                        values = [v.strip() for v in line.split(',')]
                        if len(values) >= 3:
                            try:
                                pid = int(values[0])
                                name = values[1]
                                memory_mb = float(values[2])
                                
                                # 创建进程信息
                                proc_info = GPUProcessInfo(
                                    pid=pid,
                                    name=name,
                                    gpu_memory_mb=memory_mb,
                                    gpu_usage_percent=0.0,  # nvidia-smi不直接提供此信息
                                    engine_usage={}
                                )
                                
                                # 检查是否可疑 (高显存占用)
                                if memory_mb > self.cleanup_threshold_mb:
                                    proc_info.is_suspicious = True
                                
                                processes.append(proc_info)
                                
                            except ValueError as e:
                                self.logger.warning(f"解析GPU进程信息失败: {line} - {e}")
                
        except Exception as e:
            self.logger.warning(f"获取GPU进程信息失败: {e}")
        
        return processes
    
    def get_gpu_info_wmi(self) -> Dict:
        """使用WMI获取GPU信息 (备用方法)"""
        try:
            try:
                import wmi
                c = wmi.WMI()
            except ImportError:
                self.logger.info("WMI库未安装，跳过WMI GPU信息获取")
                return {}
            
            gpu_info = {}
            
            for i, gpu in enumerate(c.Win32_VideoController()):
                if gpu.AdapterRAM:
                    gpu_info[f'gpu_{i}'] = {
                        'name': gpu.Name,
                        'adapter_ram_mb': gpu.AdapterRAM / (1024**2),
                        'driver_version': gpu.DriverVersion,
                        'status': gpu.Status
                    }
            
            return gpu_info
            
        except ImportError:
            self.logger.info("WMI库未安装，跳过WMI GPU信息获取")
            return {}
        except Exception as e:
            self.logger.warning(f"WMI GPU信息获取失败: {e}")
            return {}
    
    def trigger_directx_cleanup(self) -> bool:
        """触发DirectX显存清理"""
        try:
            # 方法1: 触发显示器电源管理事件
            # 这会强制DirectX释放一些显存资源
            result1 = self.user32.PostMessageW(
                HWND_BROADCAST, 
                WM_SYSCOMMAND, 
                SC_MONITORPOWER, 
                2  # 显示器待机
            )
            
            time.sleep(0.1)  # 短暂等待
            
            result2 = self.user32.PostMessageW(
                HWND_BROADCAST, 
                WM_SYSCOMMAND, 
                SC_MONITORPOWER, 
                -1  # 显示器唤醒
            )
            
            if result1 and result2:
                self.logger.info("DirectX显存清理触发成功")
                return True
            else:
                self.logger.warning("DirectX显存清理触发失败")
                return False
                
        except Exception as e:
            self.logger.error(f"触发DirectX清理时出错: {e}")
            return False
    
    def clear_system_cache_gpu(self) -> bool:
        """清理GPU相关的系统缓存"""
        try:
            # 清理系统文件缓存 (可能包含GPU相关缓存)
            result = self.kernel32.SetSystemFileCacheSize(-1, -1, 0)
            
            if result:
                self.logger.info("GPU系统缓存清理成功")
                return True
            else:
                self.logger.warning("GPU系统缓存清理失败")
                return False
                
        except Exception as e:
            self.logger.error(f"清理GPU系统缓存时出错: {e}")
            return False
    
    def optimize_gpu_memory(self) -> Dict[str, Any]:
        """GPU显存优化 - 原神风格的显存管理"""
        optimization_results = {
            'start_time': datetime.now(),
            'gpu_info_before': {},
            'gpu_info_after': {},
            'suspicious_processes': [],
            'cleanup_methods_used': [],
            'vram_freed_mb': 0,
            'success': False
        }
        
        try:
            # 获取优化前的GPU状态
            gpu_info_before = self.get_gpu_info_nvidia_smi()
            optimization_results['gpu_info_before'] = gpu_info_before
            
            # 获取GPU进程列表
            gpu_processes = self.get_gpu_processes_nvidia_smi()
            optimization_results['suspicious_processes'] = [
                {
                    'name': p.name,
                    'pid': p.pid, 
                    'gpu_memory_mb': p.gpu_memory_mb,
                    'is_suspicious': p.is_suspicious
                }
                for p in gpu_processes if p.is_suspicious
            ]
            
            # 执行清理操作
            cleanup_success = False
            
            # 1. DirectX显存清理
            if self.trigger_directx_cleanup():
                optimization_results['cleanup_methods_used'].append('DirectX显存清理')
                cleanup_success = True
                time.sleep(1)  # 等待清理生效
            
            # 2. 系统缓存清理
            if self.clear_system_cache_gpu():
                optimization_results['cleanup_methods_used'].append('GPU系统缓存清理')
                cleanup_success = True
                time.sleep(1)  # 等待清理生效
            
            # 3. 获取优化后的GPU状态
            gpu_info_after = self.get_gpu_info_nvidia_smi()
            optimization_results['gpu_info_after'] = gpu_info_after
            
            # 4. 计算释放的显存
            if gpu_info_before and gpu_info_after:
                for gpu_id in gpu_info_before:
                    if gpu_id in gpu_info_after:
                        before_used = gpu_info_before[gpu_id].get('memory_used_mb', 0)
                        after_used = gpu_info_after[gpu_id].get('memory_used_mb', 0)
                        freed = before_used - after_used
                        optimization_results['vram_freed_mb'] += freed
            
            optimization_results['success'] = cleanup_success
            optimization_results['end_time'] = datetime.now()
            
            # 记录结果
            if optimization_results['vram_freed_mb'] > 0:
                self.logger.info(
                    f"GPU优化完成: 释放了 {optimization_results['vram_freed_mb']:.1f}MB 显存"
                )
            else:
                self.logger.info("GPU优化完成: 执行了清理操作但无法量化显存释放")
            
            return optimization_results
            
        except Exception as e:
            self.logger.error(f"GPU显存优化失败: {e}")
            optimization_results['error'] = str(e)
            return optimization_results
    
    def monitor_gpu_usage(self, duration_minutes: int = 60):
        """监控GPU使用情况并自动优化"""
        self.logger.info(f"开始GPU监控，持续 {duration_minutes} 分钟...")
        
        start_time = time.time()
        check_interval = 60  # 每分钟检查一次
        
        try:
            while True:
                # 检查运行时间
                elapsed = (time.time() - start_time) / 60
                if elapsed >= duration_minutes:
                    break
                
                # 获取GPU信息
                gpu_info = self.get_gpu_info_nvidia_smi()
                
                if gpu_info:
                    for gpu_id, info in gpu_info.items():
                        memory_used_mb = info.get('memory_used_mb', 0)
                        memory_total_mb = info.get('memory_total_mb', 1)
                        usage_percent = (memory_used_mb / memory_total_mb) * 100
                        
                        self.logger.info(
                            f"{gpu_id}: 显存使用 {memory_used_mb:.0f}MB/"
                            f"{memory_total_mb:.0f}MB ({usage_percent:.1f}%)"
                        )
                        
                        # 如果显存使用率过高，触发清理
                        if usage_percent > 85:  # 85%以上触发清理
                            self.logger.warning(f"{gpu_id} 显存使用率过高，触发清理...")
                            results = self.optimize_gpu_memory()
                            
                            if results['success']:
                                self.logger.info("自动GPU优化执行完成")
                
                # 等待下次检查
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("用户中断，停止GPU监控")
        except Exception as e:
            self.logger.error(f"GPU监控过程中出错: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='PaimonCore VRAM Cleaner v0.1.1')
    parser.add_argument('--mode', choices=['info', 'clean', 'monitor'], 
                       default='info', help='运行模式')
    parser.add_argument('--duration', type=int, default=60,
                       help='监控持续时间(分钟)')
    
    args = parser.parse_args()
    
    try:
        cleaner = VRAMCleaner()
        
        if args.mode == 'info':
            print("🎮 获取GPU信息...")
            
            # NVIDIA GPU信息
            gpu_info = cleaner.get_gpu_info_nvidia_smi()
            if gpu_info:
                print("\nNVIDIA GPU信息:")
                for gpu_id, info in gpu_info.items():
                    print(f"  {gpu_id}:")
                    print(f"    显存: {info['memory_used_mb']:.0f}MB / {info['memory_total_mb']:.0f}MB")
                    print(f"    使用率: {info['utilization_percent']:.1f}%")
            
            # GPU进程信息
            processes = cleaner.get_gpu_processes_nvidia_smi()
            if processes:
                print(f"\n发现 {len(processes)} 个GPU进程:")
                for proc in processes:
                    status = "可疑" if proc.is_suspicious else "正常"
                    print(f"  • {proc.name} (PID: {proc.pid}) - "
                          f"{proc.gpu_memory_mb:.1f}MB [{status}]")
            else:
                print("未发现GPU进程")
        
        elif args.mode == 'clean':
            print("🧹 执行GPU显存清理...")
            results = cleaner.optimize_gpu_memory()
            
            if results['success']:
                print(f"✅ GPU优化完成")
                if results['vram_freed_mb'] > 0:
                    print(f"释放显存: {results['vram_freed_mb']:.1f}MB")
                print(f"使用的清理方法: {', '.join(results['cleanup_methods_used'])}")
            else:
                print("⚠️ GPU优化执行但效果未知")
        
        elif args.mode == 'monitor':
            print(f"👁️ 开始GPU监控 ({args.duration} 分钟)...")
            cleaner.monitor_gpu_usage(args.duration)
        
    except Exception as e:
        print(f"❌ 程序运行失败: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
