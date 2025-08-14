#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaimonCore Boost - Enhanced System Optimizer v0.1.1
集成P核激活、内存优化和显存清理的完整解决方案

版本: v0.1.1 
作者: Geoffrey Wang
许可证: Apache License 2.0

新增功能:
- 🧠 智能内存管理 (灵感来自原神的内存优化)
- 🎮 GPU显存清理 (模拟原神的显存释放机制)
- 👁️ 统一监控界面
- 🤖 自动化系统优化
"""

import os
import sys
import time
import json
import threading
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

# 导入其他模块
try:
    from smart_boost import SmartBoostTool
    from memory_optimizer import GenshinInspiredMemoryManager
    from vram_cleaner import VRAMCleaner
    from system_env import SystemEnvironment
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保所有依赖模块都在当前目录中")
    sys.exit(1)

class PaimonCoreEnhanced:
    """PaimonCore Boost 增强版 - 完整的系统优化套件"""
    
    def __init__(self, config_path: str = "memory_config.json"):
        self.config = self._load_config(config_path)
        self.logger = self._setup_logger()
        
        # 初始化各个组件
        self.system_env = SystemEnvironment()
        self.smart_boost = SmartBoostTool()
        self.memory_optimizer = None
        self.vram_cleaner = None
        
        # 运行状态
        self.running = False
        self.optimization_stats = {
            'total_optimizations': 0,
            'memory_cleanups': 0,
            'vram_cleanups': 0,
            'p_core_activations': 0,
            'total_memory_freed_mb': 0.0,
            'total_vram_freed_mb': 0.0
        }
        
        # 初始化子系统
        self._initialize_subsystems()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "memory_optimizer": {
                "memory_threshold": 0.8,
                "cleanup_interval": 300,
                "enabled": True
            },
            "vram_cleaner": {
                "cleanup_threshold_mb": 512,
                "enabled": True
            },
            "p_core_boost": {
                "enabled": True,
                "activation_threshold": 0.7
            },
            "general": {
                "enable_logging": True,
                "log_level": "INFO",
                "optimization_interval": 600
            }
        }
        
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 递归更新配置
                    self._update_dict_recursive(default_config, config)
        except Exception as e:
            print(f"配置文件加载失败，使用默认配置: {e}")
        
        return default_config
    
    def _update_dict_recursive(self, base_dict: Dict, update_dict: Dict):
        """递归更新字典"""
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._update_dict_recursive(base_dict[key], value)
            else:
                base_dict[key] = value
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录"""
        logger = logging.getLogger('PaimonCoreEnhanced')
        
        log_level = self.config.get('general', {}).get('log_level', 'INFO')
        logger.setLevel(getattr(logging, log_level))
        
        if not logger.handlers:
            # 文件处理器
            file_handler = logging.FileHandler('paimon_core_enhanced.log', encoding='utf-8')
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
    
    def _initialize_subsystems(self):
        """初始化各个子系统"""
        try:
            # 内存优化器
            if self.config.get('memory_optimizer', {}).get('enabled', True):
                self.memory_optimizer = GenshinInspiredMemoryManager()
                self.logger.info("内存优化器初始化成功")
            
            # 显存清理器
            if self.config.get('vram_cleaner', {}).get('enabled', True):
                self.vram_cleaner = VRAMCleaner()
                self.logger.info("显存清理器初始化成功")
            
            self.logger.info("所有子系统初始化完成")
            
        except Exception as e:
            self.logger.error(f"子系统初始化失败: {e}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态信息"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'cpu_info': {},
            'memory_info': {},
            'gpu_info': {},
            'optimization_stats': self.optimization_stats.copy()
        }
        
        try:
            # CPU信息
            cpu_usage = self.smart_boost.get_cpu_usage()
            status['cpu_info'] = {
                'usage_percent': cpu_usage,
                'p_core_active': self.smart_boost.p_core_active if hasattr(self.smart_boost, 'p_core_active') else False
            }
            
            # 内存信息
            if self.memory_optimizer:
                memory_info = self.memory_optimizer.get_system_memory_info()
                status['memory_info'] = memory_info
            
            # GPU信息
            if self.vram_cleaner:
                gpu_info = self.vram_cleaner.get_gpu_info_nvidia_smi()
                status['gpu_info'] = gpu_info
                
        except Exception as e:
            self.logger.error(f"获取系统状态失败: {e}")
        
        return status
    
    def run_comprehensive_optimization(self) -> Dict[str, Any]:
        """运行全面的系统优化"""
        optimization_results = {
            'start_time': datetime.now(),
            'p_core_result': None,
            'memory_result': None,
            'vram_result': None,
            'total_success': False
        }
        
        try:
            self.logger.info("开始全面系统优化...")
            
            # 1. P核激活优化
            if self.config.get('p_core_boost', {}).get('enabled', True):
                try:
                    p_core_result = self.smart_boost.activate_p_cores()
                    optimization_results['p_core_result'] = p_core_result
                    if p_core_result:
                        self.optimization_stats['p_core_activations'] += 1
                        self.logger.info("P核激活成功")
                    
                except Exception as e:
                    self.logger.error(f"P核激活失败: {e}")
            
            # 2. 内存优化
            if self.memory_optimizer and self.config.get('memory_optimizer', {}).get('enabled', True):
                try:
                    memory_result = self.memory_optimizer.genshin_style_cleanup()
                    optimization_results['memory_result'] = memory_result
                    
                    if memory_result.get('processes_cleaned', 0) > 0:
                        self.optimization_stats['memory_cleanups'] += 1
                        freed_mb = memory_result.get('memory_freed_mb', 0)
                        self.optimization_stats['total_memory_freed_mb'] += freed_mb
                        self.logger.info(f"内存优化成功，释放了 {freed_mb:.1f}MB")
                    
                except Exception as e:
                    self.logger.error(f"内存优化失败: {e}")
            
            # 3. 显存优化
            if self.vram_cleaner and self.config.get('vram_cleaner', {}).get('enabled', True):
                try:
                    vram_result = self.vram_cleaner.optimize_gpu_memory()
                    optimization_results['vram_result'] = vram_result
                    
                    if vram_result.get('success', False):
                        self.optimization_stats['vram_cleanups'] += 1
                        freed_mb = vram_result.get('vram_freed_mb', 0)
                        self.optimization_stats['total_vram_freed_mb'] += freed_mb
                        self.logger.info(f"显存优化成功，释放了 {freed_mb:.1f}MB")
                    
                except Exception as e:
                    self.logger.error(f"显存优化失败: {e}")
            
            # 更新统计
            self.optimization_stats['total_optimizations'] += 1
            optimization_results['total_success'] = True
            optimization_results['end_time'] = datetime.now()
            
            self.logger.info("全面系统优化完成")
            return optimization_results
            
        except Exception as e:
            self.logger.error(f"系统优化过程中出现错误: {e}")
            optimization_results['error'] = str(e)
            return optimization_results
    
    def start_monitoring(self, duration_minutes: int = 0):
        """开始系统监控和自动优化"""
        self.running = True
        optimization_interval = self.config.get('general', {}).get('optimization_interval', 600)
        
        self.logger.info(f"开始系统监控，优化间隔: {optimization_interval}秒")
        
        start_time = time.time()
        
        try:
            while self.running:
                # 检查运行时间
                if duration_minutes > 0:
                    elapsed = (time.time() - start_time) / 60
                    if elapsed >= duration_minutes:
                        break
                
                # 获取系统状态
                status = self.get_system_status()
                
                # 判断是否需要优化
                need_optimization = False
                
                # 检查内存使用率
                memory_info = status.get('memory_info', {})
                if memory_info.get('usage_percent', 0) > 80:
                    need_optimization = True
                    self.logger.warning(f"内存使用率过高: {memory_info['usage_percent']:.1f}%")
                
                # 检查GPU显存使用
                gpu_info = status.get('gpu_info', {})
                for gpu_id, info in gpu_info.items():
                    if isinstance(info, dict):
                        memory_used = info.get('memory_used_mb', 0)
                        memory_total = info.get('memory_total_mb', 1)
                        usage_percent = (memory_used / memory_total) * 100
                        
                        if usage_percent > 85:
                            need_optimization = True
                            self.logger.warning(f"{gpu_id} 显存使用率过高: {usage_percent:.1f}%")
                
                # 执行优化
                if need_optimization:
                    self.logger.info("触发自动系统优化...")
                    results = self.run_comprehensive_optimization()
                    
                    if results.get('total_success', False):
                        self.logger.info("自动优化执行成功")
                
                # 等待下次检查
                time.sleep(optimization_interval)
                
        except KeyboardInterrupt:
            self.logger.info("用户中断，停止监控")
        except Exception as e:
            self.logger.error(f"监控过程中出现错误: {e}")
        finally:
            self.running = False
    
    def stop_monitoring(self):
        """停止监控"""
        self.running = False
        self.logger.info("已请求停止监控")
    
    def print_status_report(self):
        """打印状态报告"""
        print("\n" + "="*60)
        print("🎮 PaimonCore Boost Enhanced - 系统状态报告")
        print("="*60)
        
        status = self.get_system_status()
        
        # CPU状态
        cpu_info = status.get('cpu_info', {})
        print(f"\n📊 CPU状态:")
        print(f"  使用率: {cpu_info.get('usage_percent', 'N/A'):.1f}%")
        print(f"  P核状态: {'激活' if cpu_info.get('p_core_active', False) else '未激活'}")
        
        # 内存状态
        memory_info = status.get('memory_info', {})
        if memory_info:
            print(f"\n🧠 内存状态:")
            print(f"  总内存: {memory_info.get('total_gb', 0):.1f}GB")
            print(f"  已使用: {memory_info.get('used_gb', 0):.1f}GB ({memory_info.get('usage_percent', 0):.1f}%)")
            print(f"  可用: {memory_info.get('available_gb', 0):.1f}GB")
        
        # GPU状态
        gpu_info = status.get('gpu_info', {})
        if gpu_info:
            print(f"\n🎮 GPU状态:")
            for gpu_id, info in gpu_info.items():
                if isinstance(info, dict):
                    print(f"  {gpu_id}:")
                    print(f"    显存: {info.get('memory_used_mb', 0):.0f}MB / {info.get('memory_total_mb', 0):.0f}MB")
                    print(f"    使用率: {info.get('utilization_percent', 0):.1f}%")
        
        # 优化统计
        stats = self.optimization_stats
        print(f"\n📈 优化统计:")
        print(f"  总优化次数: {stats['total_optimizations']}")
        print(f"  内存清理: {stats['memory_cleanups']} 次")
        print(f"  显存清理: {stats['vram_cleanups']} 次") 
        print(f"  P核激活: {stats['p_core_activations']} 次")
        print(f"  总释放内存: {stats['total_memory_freed_mb']:.1f}MB")
        print(f"  总释放显存: {stats['total_vram_freed_mb']:.1f}MB")
        
        print("\n" + "="*60)

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='PaimonCore Boost Enhanced v0.1.1 - 完整系统优化套件'
    )
    parser.add_argument('--mode', 
                       choices=['status', 'optimize', 'monitor'], 
                       default='status',
                       help='运行模式')
    parser.add_argument('--duration', type=int, default=0,
                       help='监控持续时间(分钟), 0表示持续运行')
    parser.add_argument('--config', default='memory_config.json',
                       help='配置文件路径')
    
    args = parser.parse_args()
    
    try:
        print("🎮 PaimonCore Boost Enhanced v0.1.1")
        print("====================================")
        print("灵感来源: 原神的系统优化机制")
        print("功能: P核激活 + 内存管理 + 显存清理")
        print()
        
        enhancer = PaimonCoreEnhanced(args.config)
        
        if args.mode == 'status':
            enhancer.print_status_report()
            
        elif args.mode == 'optimize':
            print("🚀 执行全面系统优化...")
            results = enhancer.run_comprehensive_optimization()
            
            if results.get('total_success', False):
                print("✅ 系统优化完成!")
                
                # 显示详细结果
                if results.get('memory_result'):
                    memory_result = results['memory_result']
                    print(f"  内存优化: 优化了 {memory_result.get('processes_cleaned', 0)} 个进程")
                
                if results.get('vram_result'):
                    vram_result = results['vram_result']
                    if vram_result.get('success'):
                        print(f"  显存优化: 使用了 {len(vram_result.get('cleanup_methods_used', []))} 种清理方法")
            else:
                print("⚠️ 系统优化执行但可能存在问题")
            
        elif args.mode == 'monitor':
            duration_text = f"{args.duration} 分钟" if args.duration > 0 else "持续运行"
            print(f"👁️ 开始系统监控 ({duration_text})...")
            print("按 Ctrl+C 停止监控")
            
            enhancer.start_monitoring(args.duration)
            
    except KeyboardInterrupt:
        print("\n👋 用户中断，程序退出")
        return 0
    except Exception as e:
        print(f"❌ 程序运行失败: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
