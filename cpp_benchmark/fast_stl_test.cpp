// fast_stl_test.cpp - STL和标准库密集型测试
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <numeric>
#include <map>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <queue>
#include <stack>
#include <memory>
#include <functional>
#include <iterator>
#include <chrono>
#include <random>
#include <sstream>

class DataProcessor {
private:
    std::unordered_map<std::string, std::vector<double>> data;
    std::map<std::string, double> results;
    
public:
    void process_data(size_t data_size) {
        // 生成测试数据
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<double> dist(0.0, 100.0);
        
        for (size_t i = 0; i < 10; ++i) {
            std::string key = "dataset_" + std::to_string(i);
            std::vector<double> values;
            values.reserve(data_size);
            
            // 生成随机数据
            std::generate_n(std::back_inserter(values), data_size,
                           [&]() { return dist(gen); });
            
            // 排序
            std::sort(values.begin(), values.end());
            
            // 统计计算
            double sum = std::accumulate(values.begin(), values.end(), 0.0);
            double mean = sum / values.size();
            
            // 查找和过滤
            auto median_it = values.begin() + values.size() / 2;
            double median = *median_it;
            
            // 计数操作
            size_t above_mean = std::count_if(values.begin(), values.end(),
                                            [mean](double x) { return x > mean; });
            
            // 变换操作
            std::transform(values.begin(), values.end(), values.begin(),
                          [mean](double x) { return (x - mean) * (x - mean); });
            
            double variance = std::accumulate(values.begin(), values.end(), 0.0) / values.size();
            
            data[key] = values;
            results[key + "_mean"] = mean;
            results[key + "_median"] = median;
            results[key + "_variance"] = variance;
            results[key + "_above_mean_count"] = static_cast<double>(above_mean);
        }
    }
    
    void analyze_results() {
        std::cout << "Analysis Results:" << std::endl;
        
        // 使用STL算法进行分析
        std::vector<std::pair<std::string, double>> sorted_results(results.begin(), results.end());
        
        std::sort(sorted_results.begin(), sorted_results.end(),
                 [](const auto& a, const auto& b) { return a.second > b.second; });
        
        std::cout << "Top 5 results:" << std::endl;
        for (size_t i = 0; i < std::min(static_cast<size_t>(5), sorted_results.size()); ++i) {
            std::cout << "  " << sorted_results[i].first << ": " << sorted_results[i].second << std::endl;
        }
        
        // 使用优先队列
        std::priority_queue<double> pq;
        for (const auto& pair : results) {
            pq.push(pair.second);
        }
        
        std::cout << "Max value: " << pq.top() << std::endl;
        
        // 字符串流处理
        std::stringstream report;
        report << "Total datasets processed: " << data.size() << "\n";
        report << "Total results: " << results.size() << "\n";
        std::cout << report.str() << std::endl;
    }
    
    size_t get_data_count() const { return data.size(); }
    size_t get_results_count() const { return results.size(); }
};

int main() {
    std::cout << "Fast STL Compilation Test" << std::endl;
    
    auto start = std::chrono::high_resolution_clock::now();
    
    DataProcessor processor;
    processor.process_data(1000);
    processor.analyze_results();
    
    auto end = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
    
    std::cout << "Processing completed in: " << duration.count() << " ms" << std::endl;
    std::cout << "Data count: " << processor.get_data_count() << std::endl;
    std::cout << "Results count: " << processor.get_results_count() << std::endl;
    
    return 0;
}
