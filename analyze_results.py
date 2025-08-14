#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SmartBoostTool 基准测试结果分析器
分析C++编译性能测试结果，生成详细的性能对比报告
"""

import json
import os
import glob
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# 配置matplotlib支持中文
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class BenchmarkAnalyzer:
    def __init__(self, results_dir="cpp_compile_results"):
        self.results_dir = Path(results_dir)
        self.results = []
        
    def load_results(self):
        """加载所有基准测试结果"""
        json_files = list(self.results_dir.glob("*.json"))
        json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        print(f"📊 发现 {len(json_files)} 个结果文件")
        
        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    data['file_path'] = str(file_path)
                    self.results.append(data)
                    print(f"✅ 已加载: {file_path.name}")
            except Exception as e:
                print(f"❌ 无法加载 {file_path.name}: {e}")
    
    def find_latest_comparison_pair(self):
        """找到最新的对比测试对"""
        # 按时间戳排序，找到最近的有/无P核激活的测试对
        no_boost_tests = [r for r in self.results if not r.get('with_p_core_boost', False)]
        with_boost_tests = [r for r in self.results if r.get('with_p_core_boost', False)]
        
        if not no_boost_tests or not with_boost_tests:
            return None, None
            
        # 找到最新的测试对
        latest_no_boost = max(no_boost_tests, key=lambda x: x['timestamp'])
        latest_with_boost = max(with_boost_tests, key=lambda x: x['timestamp'])
        
        return latest_no_boost, latest_with_boost
    
    def analyze_compilation_performance(self, no_boost_data, with_boost_data):
        """详细分析编译性能"""
        print("\n" + "="*60)
        print("🔬 详细性能分析报告")
        print("="*60)
        
        # 提取编译时间数据
        no_boost_times = []
        with_boost_times = []
        test_details = []
        
        for result in no_boost_data['compilation_results']:
            if result['success']:
                no_boost_times.append(result['compilation_time'])
                
        for result in with_boost_data['compilation_results']:
            if result['success']:
                with_boost_times.append(result['compilation_time'])
        
        # 按测试文件和编译器分组分析
        test_groups = {}
        
        for i, result in enumerate(no_boost_data['compilation_results']):
            if result['success']:
                key = f"{result['source_file']}_{result['compiler']}"
                if key not in test_groups:
                    test_groups[key] = {'no_boost': [], 'with_boost': []}
                test_groups[key]['no_boost'].append(result['compilation_time'])
        
        for i, result in enumerate(with_boost_data['compilation_results']):
            if result['success']:
                key = f"{result['source_file']}_{result['compiler']}"
                if key not in test_groups:
                    test_groups[key] = {'no_boost': [], 'with_boost': []}
                test_groups[key]['with_boost'].append(result['compilation_time'])
        
        # 总体统计
        avg_no_boost = np.mean(no_boost_times) if no_boost_times else 0
        avg_with_boost = np.mean(with_boost_times) if with_boost_times else 0
        total_no_boost = sum(no_boost_times)
        total_with_boost = sum(with_boost_times)
        
        improvement_percent = ((avg_no_boost - avg_with_boost) / avg_no_boost * 100) if avg_no_boost > 0 else 0
        time_saved = total_no_boost - total_with_boost
        
        print(f"📈 总体性能对比:")
        print(f"   基准平均编译时间: {avg_no_boost:.3f}秒")
        print(f"   P核激活平均时间: {avg_with_boost:.3f}秒")
        print(f"   🚀 性能提升: {improvement_percent:+.2f}%")
        print(f"   ⏱️  总时间节省: {time_saved:.3f}秒")
        print(f"   📊 总编译时间: {total_no_boost:.2f}s → {total_with_boost:.2f}s")
        
        # 详细分析每个测试
        print(f"\n📋 详细测试对比:")
        print("-" * 80)
        print(f"{'测试文件':<20} {'编译器':<12} {'基准时间':<10} {'优化时间':<10} {'提升%':<8} {'描述'}")
        print("-" * 80)
        
        for i, no_boost_result in enumerate(no_boost_data['compilation_results']):
            if no_boost_result['success'] and i < len(with_boost_data['compilation_results']):
                with_boost_result = with_boost_data['compilation_results'][i]
                if with_boost_result['success']:
                    no_boost_time = no_boost_result['compilation_time']
                    with_boost_time = with_boost_result['compilation_time']
                    improvement = ((no_boost_time - with_boost_time) / no_boost_time * 100) if no_boost_time > 0 else 0
                    
                    file_name = no_boost_result['source_file'].replace('.cpp', '')
                    compiler = no_boost_result['compiler']
                    description = no_boost_result.get('test_description', '')
                    
                    print(f"{file_name:<20} {compiler:<12} {no_boost_time:<10.3f} {with_boost_time:<10.3f} {improvement:<+8.2f} {description}")
        
        # 编译器对比
        msvc_no_boost = [r['compilation_time'] for r in no_boost_data['compilation_results'] 
                        if r['success'] and 'MSVC' in r['compiler']]
        msvc_with_boost = [r['compilation_time'] for r in with_boost_data['compilation_results'] 
                          if r['success'] and 'MSVC' in r['compiler']]
        
        clang_no_boost = [r['compilation_time'] for r in no_boost_data['compilation_results'] 
                         if r['success'] and 'Clang' in r['compiler']]
        clang_with_boost = [r['compilation_time'] for r in with_boost_data['compilation_results'] 
                           if r['success'] and 'Clang' in r['compiler']]
        
        print(f"\n🔧 编译器性能对比:")
        if msvc_no_boost and msvc_with_boost:
            msvc_avg_no = np.mean(msvc_no_boost)
            msvc_avg_with = np.mean(msvc_with_boost)
            msvc_improvement = ((msvc_avg_no - msvc_avg_with) / msvc_avg_no * 100) if msvc_avg_no > 0 else 0
            print(f"   MSVC v143: {msvc_avg_no:.3f}s → {msvc_avg_with:.3f}s ({msvc_improvement:+.2f}%)")
        
        if clang_no_boost and clang_with_boost:
            clang_avg_no = np.mean(clang_no_boost)
            clang_avg_with = np.mean(clang_with_boost)
            clang_improvement = ((clang_avg_no - clang_avg_with) / clang_avg_no * 100) if clang_avg_no > 0 else 0
            print(f"   Clang 19.1: {clang_avg_no:.3f}s → {clang_avg_with:.3f}s ({clang_improvement:+.2f}%)")
        
        return {
            'avg_improvement': improvement_percent,
            'time_saved': time_saved,
            'total_no_boost': total_no_boost,
            'total_with_boost': total_with_boost,
            'test_count': len(no_boost_times)
        }
    
    def analyze_system_impact(self, no_boost_data, with_boost_data):
        """分析系统资源影响"""
        print(f"\n🖥️  系统资源影响:")
        
        # CPU使用率对比
        no_boost_cpu_start = np.mean([r.get('start_cpu', 0) for r in no_boost_data['compilation_results'] if r['success']])
        no_boost_cpu_end = np.mean([r.get('end_cpu', 0) for r in no_boost_data['compilation_results'] if r['success']])
        
        with_boost_cpu_start = np.mean([r.get('start_cpu', 0) for r in with_boost_data['compilation_results'] if r['success']])
        with_boost_cpu_end = np.mean([r.get('end_cpu', 0) for r in with_boost_data['compilation_results'] if r['success']])
        
        print(f"   平均CPU使用率 (开始): {no_boost_cpu_start:.1f}% → {with_boost_cpu_start:.1f}%")
        print(f"   平均CPU使用率 (结束): {no_boost_cpu_end:.1f}% → {with_boost_cpu_end:.1f}%")
        
        # 内存使用对比
        no_boost_mem = np.mean([r.get('start_memory', 0) for r in no_boost_data['compilation_results'] if r['success']])
        with_boost_mem = np.mean([r.get('start_memory', 0) for r in with_boost_data['compilation_results'] if r['success']])
        
        print(f"   平均内存使用率: {no_boost_mem:.1f}% → {with_boost_mem:.1f}%")
    
    def generate_visualization(self, no_boost_data, with_boost_data):
        """生成可视化图表"""
        try:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle('SmartBoostTool P核激活性能分析', fontsize=16, fontweight='bold')
            
            # 1. 编译时间对比柱状图
            test_names = []
            no_boost_times = []
            with_boost_times = []
            
            for i, result in enumerate(no_boost_data['compilation_results']):
                if result['success'] and i < len(with_boost_data['compilation_results']):
                    with_boost_result = with_boost_data['compilation_results'][i]
                    if with_boost_result['success']:
                        test_name = f"{result['source_file'].replace('.cpp', '')}\n({result['compiler']})"
                        test_names.append(test_name)
                        no_boost_times.append(result['compilation_time'])
                        with_boost_times.append(with_boost_result['compilation_time'])
            
            x = np.arange(len(test_names))
            width = 0.35
            
            bars1 = ax1.bar(x - width/2, no_boost_times, width, label='基准测试', alpha=0.8, color='lightcoral')
            bars2 = ax1.bar(x + width/2, with_boost_times, width, label='P核激活', alpha=0.8, color='lightblue')
            
            ax1.set_xlabel('测试用例')
            ax1.set_ylabel('编译时间 (秒)')
            ax1.set_title('编译时间对比')
            ax1.set_xticks(x)
            ax1.set_xticklabels(test_names, rotation=45, ha='right')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # 添加数值标签
            for bar in bars1:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{height:.3f}s', ha='center', va='bottom', fontsize=8)
            for bar in bars2:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{height:.3f}s', ha='center', va='bottom', fontsize=8)
            
            # 2. 性能提升百分比
            improvements = []
            for i in range(len(no_boost_times)):
                if no_boost_times[i] > 0:
                    imp = ((no_boost_times[i] - with_boost_times[i]) / no_boost_times[i] * 100)
                    improvements.append(imp)
                else:
                    improvements.append(0)
            
            colors = ['green' if imp > 0 else 'red' for imp in improvements]
            bars3 = ax2.bar(test_names, improvements, color=colors, alpha=0.7)
            ax2.set_xlabel('测试用例')
            ax2.set_ylabel('性能提升 (%)')
            ax2.set_title('性能提升百分比')
            ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
            ax2.grid(True, alpha=0.3)
            plt.setp(ax2.get_xticklabels(), rotation=45, ha='right')
            
            # 添加数值标签
            for bar, imp in zip(bars3, improvements):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + (0.1 if height > 0 else -0.3),
                        f'{imp:+.2f}%', ha='center', va='bottom' if height > 0 else 'top', fontsize=9)
            
            # 3. 编译器性能对比
            msvc_times_no = [t for i, t in enumerate(no_boost_times) if i < len(test_names) and 'MSVC' in test_names[i]]
            msvc_times_with = [t for i, t in enumerate(with_boost_times) if i < len(test_names) and 'MSVC' in test_names[i]]
            clang_times_no = [t for i, t in enumerate(no_boost_times) if i < len(test_names) and 'Clang' in test_names[i]]
            clang_times_with = [t for i, t in enumerate(with_boost_times) if i < len(test_names) and 'Clang' in test_names[i]]
            
            compiler_data = []
            if msvc_times_no and msvc_times_with:
                compiler_data.extend([('MSVC\n基准', np.mean(msvc_times_no)), ('MSVC\nP核激活', np.mean(msvc_times_with))])
            if clang_times_no and clang_times_with:
                compiler_data.extend([('Clang\n基准', np.mean(clang_times_no)), ('Clang\nP核激活', np.mean(clang_times_with))])
            
            if compiler_data:
                labels, values = zip(*compiler_data)
                colors_comp = ['lightcoral', 'lightblue'] * (len(values) // 2)
                ax3.bar(labels, values, color=colors_comp, alpha=0.8)
                ax3.set_ylabel('平均编译时间 (秒)')
                ax3.set_title('编译器平均性能')
                ax3.grid(True, alpha=0.3)
                
                # 添加数值标签
                for i, (label, value) in enumerate(zip(labels, values)):
                    ax3.text(i, value + 0.01, f'{value:.3f}s', ha='center', va='bottom', fontsize=9)
            
            # 4. 总体统计饼图
            total_no_boost = sum(no_boost_times)
            total_with_boost = sum(with_boost_times)
            time_saved = total_no_boost - total_with_boost
            
            sizes = [total_with_boost, max(0, time_saved)]  # 确保没有负值
            labels_pie = ['实际编译时间', '节省时间']
            colors_pie = ['lightblue', 'lightgreen']
            explode = (0, 0.1)
            
            if time_saved > 0:
                ax4.pie(sizes, explode=explode, labels=labels_pie, colors=colors_pie, autopct='%1.1f%%',
                       shadow=True, startangle=90)
                ax4.set_title(f'时间分配\n(总节省: {time_saved:.3f}秒)')
            else:
                ax4.text(0.5, 0.5, f'总时间增加\n{abs(time_saved):.3f}秒', 
                        ha='center', va='center', transform=ax4.transAxes, fontsize=12)
                ax4.set_title('时间分配')
            
            plt.tight_layout()
            
            # 保存图表
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            chart_file = self.results_dir / f"performance_analysis_{timestamp}.png"
            plt.savefig(chart_file, dpi=300, bbox_inches='tight')
            print(f"📊 性能分析图表已保存: {chart_file}")
            
            plt.show()
            
        except Exception as e:
            print(f"❌ 生成图表时出错: {e}")
    
    def run_analysis(self):
        """运行完整分析"""
        print("🚀 SmartBoostTool 基准测试结果分析器")
        print("="*50)
        
        self.load_results()
        
        if len(self.results) < 2:
            print("❌ 需要至少2个测试结果进行对比")
            return
        
        no_boost_data, with_boost_data = self.find_latest_comparison_pair()
        
        if not no_boost_data or not with_boost_data:
            print("❌ 找不到匹配的对比测试数据")
            return
        
        print(f"\n✅ 找到对比测试对:")
        print(f"   基准测试: {no_boost_data['timestamp']}")
        print(f"   P核激活测试: {with_boost_data['timestamp']}")
        
        # 分析性能
        perf_stats = self.analyze_compilation_performance(no_boost_data, with_boost_data)
        
        # 分析系统影响
        self.analyze_system_impact(no_boost_data, with_boost_data)
        
        # 生成可视化
        self.generate_visualization(no_boost_data, with_boost_data)
        
        # 总结
        print(f"\n🎉 分析完成!")
        print(f"📈 总体性能提升: {perf_stats['avg_improvement']:+.2f}%")
        print(f"⏱️  总时间节省: {perf_stats['time_saved']:.3f}秒")
        print(f"🧪 测试用例数: {perf_stats['test_count']}")

if __name__ == "__main__":
    analyzer = BenchmarkAnalyzer()
    analyzer.run_analysis()
