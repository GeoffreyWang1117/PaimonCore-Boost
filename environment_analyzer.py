#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SmartBoostTool 环境条件对比分析器
对比不同后台占用环境下的C++编译性能测试结果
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

class EnvironmentComparator:
    def __init__(self, results_dir="cpp_compile_results"):
        self.results_dir = Path(results_dir)
        self.results = []
        
    def load_all_results(self):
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
                    timestamp = data['timestamp']
                    boost_status = "P核激活" if data.get('with_p_core_boost') else "基准测试"
                    print(f"✅ 已加载: {timestamp} - {boost_status}")
            except Exception as e:
                print(f"❌ 无法加载 {file_path.name}: {e}")
    
    def categorize_by_environment(self):
        """根据系统资源使用情况分类测试结果"""
        high_usage_tests = []  # 高后台占用(内存>65%)
        low_usage_tests = []   # 低后台占用(内存<60%)
        
        for result in self.results:
            # 计算平均内存使用率
            memory_usage = []
            for comp_result in result.get('compilation_results', []):
                if comp_result.get('start_memory'):
                    memory_usage.append(comp_result['start_memory'])
            
            if memory_usage:
                avg_memory = np.mean(memory_usage)
                if avg_memory > 65:
                    high_usage_tests.append(result)
                elif avg_memory < 60:
                    low_usage_tests.append(result)
        
        return high_usage_tests, low_usage_tests
    
    def find_environment_pairs(self, test_group):
        """在同一环境组中找到对比测试对"""
        no_boost = [t for t in test_group if not t.get('with_p_core_boost', False)]
        with_boost = [t for t in test_group if t.get('with_p_core_boost', False)]
        
        pairs = []
        for nb_test in no_boost:
            # 找到时间最接近的with_boost测试
            nb_time = datetime.fromisoformat(nb_test['timestamp'])
            closest_wb = None
            min_time_diff = float('inf')
            
            for wb_test in with_boost:
                wb_time = datetime.fromisoformat(wb_test['timestamp'])
                time_diff = abs((wb_time - nb_time).total_seconds())
                if time_diff < min_time_diff:
                    min_time_diff = time_diff
                    closest_wb = wb_test
            
            if closest_wb and min_time_diff < 3600:  # 1小时内的测试认为是一对
                pairs.append((nb_test, closest_wb))
        
        return pairs
    
    def analyze_environment_impact(self):
        """分析环境条件对性能的影响"""
        print("\n" + "="*70)
        print("🌐 环境条件影响分析报告")
        print("="*70)
        
        high_usage_tests, low_usage_tests = self.categorize_by_environment()
        
        print(f"📈 高后台占用环境测试: {len(high_usage_tests)} 个")
        print(f"📉 低后台占用环境测试: {len(low_usage_tests)} 个")
        
        # 分析高后台占用环境
        high_pairs = self.find_environment_pairs(high_usage_tests)
        low_pairs = self.find_environment_pairs(low_usage_tests)
        
        print(f"\n🔍 找到对比测试对:")
        print(f"   高后台占用环境: {len(high_pairs)} 对")
        print(f"   低后台占用环境: {len(low_pairs)} 对")
        
        results = {}
        
        # 分析高后台占用环境性能
        if high_pairs:
            high_results = self.analyze_test_pairs(high_pairs, "高后台占用环境")
            results['high_usage'] = high_results
        
        # 分析低后台占用环境性能  
        if low_pairs:
            low_results = self.analyze_test_pairs(low_pairs, "低后台占用环境")
            results['low_usage'] = low_results
        
        # 环境对比总结
        if 'high_usage' in results and 'low_usage' in results:
            self.compare_environments(results['high_usage'], results['low_usage'])
        
        return results
    
    def analyze_test_pairs(self, pairs, environment_name):
        """分析测试对的性能"""
        print(f"\n🔬 {environment_name}详细分析:")
        print("-" * 60)
        
        all_improvements = []
        total_time_saved = 0
        test_details = []
        
        for no_boost, with_boost in pairs:
            print(f"\n📅 测试时间: {no_boost['timestamp'][:19]}")
            
            # 系统状态信息
            nb_results = no_boost.get('compilation_results', [])
            wb_results = with_boost.get('compilation_results', [])
            
            if nb_results and wb_results:
                # 计算平均系统资源使用
                avg_cpu_nb = np.mean([r.get('start_cpu', 0) for r in nb_results])
                avg_mem_nb = np.mean([r.get('start_memory', 0) for r in nb_results])
                avg_cpu_wb = np.mean([r.get('start_cpu', 0) for r in wb_results])
                avg_mem_wb = np.mean([r.get('start_memory', 0) for r in wb_results])
                
                print(f"📊 系统状态:")
                print(f"   CPU使用率: {avg_cpu_nb:.1f}% → {avg_cpu_wb:.1f}%")
                print(f"   内存使用率: {avg_mem_nb:.1f}% → {avg_mem_wb:.1f}%")
                
                # 计算编译时间对比
                nb_times = [r['compilation_time'] for r in nb_results if r.get('success')]
                wb_times = [r['compilation_time'] for r in wb_results if r.get('success')]
                
                if nb_times and wb_times and len(nb_times) == len(wb_times):
                    avg_nb = np.mean(nb_times)
                    avg_wb = np.mean(wb_times)
                    total_nb = sum(nb_times)
                    total_wb = sum(wb_times)
                    
                    improvement = ((avg_nb - avg_wb) / avg_nb * 100) if avg_nb > 0 else 0
                    time_saved = total_nb - total_wb
                    
                    all_improvements.append(improvement)
                    total_time_saved += time_saved
                    
                    print(f"🚀 性能结果:")
                    print(f"   平均编译时间: {avg_nb:.3f}s → {avg_wb:.3f}s")
                    print(f"   性能提升: {improvement:+.2f}%")
                    print(f"   时间节省: {time_saved:.3f}s")
                    
                    # 详细分项结果
                    for i, (nb_r, wb_r) in enumerate(zip(nb_results, wb_results)):
                        if nb_r.get('success') and wb_r.get('success'):
                            file_name = nb_r['source_file'].replace('.cpp', '')
                            compiler = nb_r['compiler']
                            nb_time = nb_r['compilation_time']
                            wb_time = wb_r['compilation_time']
                            item_improvement = ((nb_time - wb_time) / nb_time * 100) if nb_time > 0 else 0
                            
                            test_details.append({
                                'environment': environment_name,
                                'file': file_name,
                                'compiler': compiler,
                                'baseline_time': nb_time,
                                'boosted_time': wb_time,
                                'improvement': item_improvement,
                                'memory_usage': avg_mem_nb
                            })
        
        # 环境总结
        if all_improvements:
            avg_improvement = np.mean(all_improvements)
            print(f"\n📈 {environment_name}总结:")
            print(f"   平均性能提升: {avg_improvement:+.2f}%")
            print(f"   总时间节省: {total_time_saved:.3f}s")
            print(f"   测试对数量: {len(pairs)}")
            
            return {
                'avg_improvement': avg_improvement,
                'total_time_saved': total_time_saved,
                'test_pairs': len(pairs),
                'details': test_details
            }
        
        return None
    
    def compare_environments(self, high_usage_results, low_usage_results):
        """对比不同环境条件的影响"""
        print(f"\n🎯 环境条件对比总结:")
        print("="*60)
        
        high_improvement = high_usage_results['avg_improvement']
        low_improvement = low_usage_results['avg_improvement']
        
        print(f"📊 性能提升对比:")
        print(f"   高后台占用环境: {high_improvement:+.2f}%")
        print(f"   低后台占用环境: {low_improvement:+.2f}%")
        print(f"   🎉 环境优化效果: {low_improvement - high_improvement:+.2f}个百分点")
        
        improvement_ratio = (low_improvement / high_improvement) if high_improvement > 0 else 0
        print(f"   📈 性能提升倍数: {improvement_ratio:.1f}x")
        
        # 时间节省对比
        high_time_saved = high_usage_results['total_time_saved']
        low_time_saved = low_usage_results['total_time_saved']
        
        print(f"\n⏱️  时间节省对比:")
        print(f"   高后台占用环境: {high_time_saved:.3f}s")
        print(f"   低后台占用环境: {low_time_saved:.3f}s")
        print(f"   🚀 额外时间节省: {low_time_saved - high_time_saved:.3f}s")
        
        # 建议
        print(f"\n💡 优化建议:")
        if low_improvement > high_improvement * 1.5:
            print(f"   ⭐ 强烈建议在编译前关闭不必要的后台应用")
            print(f"   ⭐ 低后台占用环境下P核激活效果显著提升")
        elif low_improvement > high_improvement * 1.2:
            print(f"   ✅ 建议在编译前适当清理后台应用")
            print(f"   ✅ 干净环境有助于发挥P核激活的优势")
        else:
            print(f"   📝 环境条件对P核激活效果影响相对较小")
    
    def generate_environment_comparison_chart(self, high_results, low_results):
        """生成环境对比图表"""
        try:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle('SmartBoostTool 环境条件影响分析', fontsize=16, fontweight='bold')
            
            # 1. 环境性能提升对比
            env_names = ['高后台占用\n(内存>65%)', '低后台占用\n(内存<60%)']
            improvements = [high_results['avg_improvement'], low_results['avg_improvement']]
            colors = ['lightcoral', 'lightgreen']
            
            bars1 = ax1.bar(env_names, improvements, color=colors, alpha=0.8)
            ax1.set_ylabel('性能提升 (%)')
            ax1.set_title('不同环境下P核激活性能提升对比')
            ax1.grid(True, alpha=0.3)
            
            # 添加数值标签
            for bar, imp in zip(bars1, improvements):
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{imp:+.2f}%', ha='center', va='bottom', fontsize=12, fontweight='bold')
            
            # 2. 时间节省对比
            time_saved = [high_results['total_time_saved'], low_results['total_time_saved']]
            bars2 = ax2.bar(env_names, time_saved, color=colors, alpha=0.8)
            ax2.set_ylabel('时间节省 (秒)')
            ax2.set_title('不同环境下总时间节省对比')
            ax2.grid(True, alpha=0.3)
            
            # 添加数值标签
            for bar, time_s in zip(bars2, time_saved):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                        f'{time_s:.3f}s', ha='center', va='bottom', fontsize=11, fontweight='bold')
            
            # 3. 详细测试项目对比
            if high_results['details'] and low_results['details']:
                # 组合数据按测试文件分组
                high_details = pd.DataFrame(high_results['details'])
                low_details = pd.DataFrame(low_results['details'])
                
                # 按文件和编译器分组计算平均值
                high_grouped = high_details.groupby(['file', 'compiler'])['improvement'].mean()
                low_grouped = low_details.groupby(['file', 'compiler'])['improvement'].mean()
                
                # 创建对比数据
                test_labels = []
                high_vals = []
                low_vals = []
                
                for idx in high_grouped.index:
                    if idx in low_grouped.index:
                        test_labels.append(f"{idx[0]}\n({idx[1]})")
                        high_vals.append(high_grouped[idx])
                        low_vals.append(low_grouped[idx])
                
                if test_labels:
                    x = np.arange(len(test_labels))
                    width = 0.35
                    
                    bars3 = ax3.bar(x - width/2, high_vals, width, label='高后台占用', color='lightcoral', alpha=0.8)
                    bars4 = ax3.bar(x + width/2, low_vals, width, label='低后台占用', color='lightgreen', alpha=0.8)
                    
                    ax3.set_xlabel('测试用例')
                    ax3.set_ylabel('性能提升 (%)')
                    ax3.set_title('各测试用例环境对比')
                    ax3.set_xticks(x)
                    ax3.set_xticklabels(test_labels, rotation=45, ha='right')
                    ax3.legend()
                    ax3.grid(True, alpha=0.3)
                    
                    # 添加数值标签
                    for bar in bars3:
                        height = bar.get_height()
                        if height != 0:
                            ax3.text(bar.get_x() + bar.get_width()/2., height + (0.05 if height > 0 else -0.1),
                                    f'{height:.1f}%', ha='center', va='bottom' if height > 0 else 'top', fontsize=8)
                    for bar in bars4:
                        height = bar.get_height()
                        if height != 0:
                            ax3.text(bar.get_x() + bar.get_width()/2., height + (0.05 if height > 0 else -0.1),
                                    f'{height:.1f}%', ha='center', va='bottom' if height > 0 else 'top', fontsize=8)
            
            # 4. 环境优化效果总结饼图
            improvement_diff = low_results['avg_improvement'] - high_results['avg_improvement']
            
            if improvement_diff > 0:
                sizes = [high_results['avg_improvement'], improvement_diff]
                labels = ['基础P核激活效果', '环境优化额外收益']
                colors_pie = ['lightblue', 'gold']
                explode = (0, 0.1)
                
                ax4.pie(sizes, explode=explode, labels=labels, colors=colors_pie, autopct='%1.2f%%',
                       shadow=True, startangle=90)
                ax4.set_title(f'环境优化总体效果\n(额外提升{improvement_diff:.2f}个百分点)')
            else:
                ax4.text(0.5, 0.5, f'环境条件影响\n较小\n({improvement_diff:+.2f}%)', 
                        ha='center', va='center', transform=ax4.transAxes, fontsize=12)
                ax4.set_title('环境影响评估')
            
            plt.tight_layout()
            
            # 保存图表
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            chart_file = self.results_dir / f"environment_comparison_{timestamp}.png"
            plt.savefig(chart_file, dpi=300, bbox_inches='tight')
            print(f"📊 环境对比分析图表已保存: {chart_file}")
            
            plt.show()
            
        except Exception as e:
            print(f"❌ 生成环境对比图表时出错: {e}")
    
    def run_environment_analysis(self):
        """运行完整的环境条件分析"""
        print("🌐 SmartBoostTool 环境条件影响分析器")
        print("="*60)
        
        self.load_all_results()
        
        if len(self.results) < 2:
            print("❌ 需要至少2个测试结果进行分析")
            return
        
        results = self.analyze_environment_impact()
        
        # 生成对比图表
        if 'high_usage' in results and 'low_usage' in results:
            self.generate_environment_comparison_chart(results['high_usage'], results['low_usage'])
        
        print(f"\n🎉 环境条件影响分析完成!")

if __name__ == "__main__":
    comparator = EnvironmentComparator()
    comparator.run_environment_analysis()
