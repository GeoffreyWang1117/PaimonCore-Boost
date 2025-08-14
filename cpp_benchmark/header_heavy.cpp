// header_heavy.cpp - 大量头文件包含和STL使用
// 测试预处理器和头文件解析性能

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <memory>
#include <unordered_map>
#include <unordered_set>
#include <map>
#include <set>
#include <queue>
#include <stack>
#include <deque>
#include <list>
#include <forward_list>
#include <array>
#include <tuple>
#include <utility>
#include <functional>
#include <iterator>
#include <numeric>
#include <random>
#include <chrono>
#include <thread>
#include <mutex>
#include <atomic>
#include <condition_variable>
#include <future>
#include <exception>
#include <stdexcept>
#include <typeinfo>
#include <type_traits>
#include <limits>
#include <complex>
#include <regex>
#include <sstream>
#include <fstream>
#include <iomanip>

// 大量使用STL容器和算法
class DataProcessor {
private:
    std::unordered_map<std::string, std::vector<double>> data_cache;
    std::unordered_set<std::string> processed_keys;
    std::map<std::chrono::system_clock::time_point, std::string> timeline;
    mutable std::mutex data_mutex;
    std::atomic<size_t> operation_count{0};
    
public:
    void process_batch_data(const std::vector<std::string>& keys) {
        std::lock_guard<std::mutex> lock(data_mutex);
        
        for(const auto& key : keys) {
            if(processed_keys.find(key) != processed_keys.end()) {
                continue;
            }
            
            // 生成随机数据
            std::random_device rd;
            std::mt19937 gen(rd());
            std::uniform_real_distribution<double> dist(0.0, 100.0);
            
            std::vector<double> values;
            values.reserve(1000);
            
            std::generate_n(std::back_inserter(values), 1000, 
                           [&]() { return dist(gen); });
            
            // 数据处理
            std::sort(values.begin(), values.end());
            
            // 统计计算
            double sum = std::accumulate(values.begin(), values.end(), 0.0);
            double mean = sum / values.size();
            
            // 标准差计算
            double variance = std::inner_product(values.begin(), values.end(),
                                               values.begin(), 0.0,
                                               std::plus<double>(),
                                               [mean](double a, double b) {
                                                   return (a - mean) * (b - mean);
                                               }) / values.size();
            
            std::transform(values.begin(), values.end(), values.begin(),
                          [variance](double x) { return x / std::sqrt(variance); });
            
            data_cache[key] = std::move(values);
            processed_keys.insert(key);
            timeline[std::chrono::system_clock::now()] = key;
            
            operation_count++;
        }
    }
    
    std::vector<std::string> get_top_keys(size_t count) const {
        std::lock_guard<std::mutex> lock(data_mutex);
        
        std::vector<std::pair<double, std::string>> key_scores;
        
        for(const auto& pair : data_cache) {
            const auto& values = pair.second;
            double score = std::accumulate(values.begin(), values.end(), 0.0) / values.size();
            key_scores.emplace_back(score, pair.first);
        }
        
        std::partial_sort(key_scores.begin(), 
                         key_scores.begin() + std::min(count, key_scores.size()),
                         key_scores.end(),
                         std::greater<std::pair<double, std::string>>());
        
        std::vector<std::string> result;
        std::transform(key_scores.begin(),
                      key_scores.begin() + std::min(count, key_scores.size()),
                      std::back_inserter(result),
                      [](const auto& pair) { return pair.second; });
        
        return result;
    }
    
    void async_process_data(const std::vector<std::string>& keys) {
        std::vector<std::future<void>> futures;
        
        const size_t chunk_size = std::max(static_cast<size_t>(1), keys.size() / std::thread::hardware_concurrency());
        
        for(size_t i = 0; i < keys.size(); i += chunk_size) {
            auto end = std::min(i + chunk_size, keys.size());
            std::vector<std::string> chunk(keys.begin() + i, keys.begin() + end);
            
            futures.push_back(std::async(std::launch::async, [this, chunk]() {
                this->process_batch_data(chunk);
            }));
        }
        
        for(auto& future : futures) {
            future.wait();
        }
    }
    
    size_t get_operation_count() const {
        return operation_count.load();
    }
    
    void export_to_file(const std::string& filename) const {
        std::lock_guard<std::mutex> lock(data_mutex);
        std::ofstream file(filename);
        
        if(!file.is_open()) {
            throw std::runtime_error("Cannot open file: " + filename);
        }
        
        file << std::fixed << std::setprecision(6);
        
        for(const auto& pair : data_cache) {
            file << "Key: " << pair.first << "\n";
            file << "Data: ";
            
            std::copy(pair.second.begin(), pair.second.end(),
                     std::ostream_iterator<double>(file, " "));
            file << "\n\n";
        }
    }
    
    std::string generate_report() const {
        std::lock_guard<std::mutex> lock(data_mutex);
        std::stringstream ss;
        
        ss << "=== Data Processing Report ===\n";
        ss << "Total processed keys: " << processed_keys.size() << "\n";
        ss << "Total operations: " << operation_count.load() << "\n";
        ss << "Cache size: " << data_cache.size() << "\n";
        
        if(!timeline.empty()) {
            ss << "First operation: " 
               << std::chrono::duration_cast<std::chrono::seconds>(
                   timeline.begin()->first.time_since_epoch()).count() << "\n";
            ss << "Last operation: " 
               << std::chrono::duration_cast<std::chrono::seconds>(
                   timeline.rbegin()->first.time_since_epoch()).count() << "\n";
        }
        
        return ss.str();
    }
};

int main() {
    std::cout << "=== C++ Header Heavy Compilation Benchmark ===" << std::endl;
    
    DataProcessor processor;
    
    // 生成测试数据
    std::vector<std::string> test_keys;
    for(int i = 0; i < 100; ++i) {
        test_keys.push_back("key_" + std::to_string(i));
    }
    
    auto start_time = std::chrono::high_resolution_clock::now();
    
    // 同步处理
    processor.process_batch_data(std::vector<std::string>(test_keys.begin(), test_keys.begin() + 50));
    
    // 异步处理
    processor.async_process_data(std::vector<std::string>(test_keys.begin() + 50, test_keys.end()));
    
    auto end_time = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end_time - start_time);
    
    std::cout << "Processing completed in: " << duration.count() << " ms" << std::endl;
    
    // 获取结果
    auto top_keys = processor.get_top_keys(10);
    std::cout << "\nTop 10 keys:" << std::endl;
    std::copy(top_keys.begin(), top_keys.end(),
             std::ostream_iterator<std::string>(std::cout, "\n"));
    
    std::cout << "\n" << processor.generate_report() << std::endl;
    
    // 导出数据（如果需要）
    try {
        processor.export_to_file("benchmark_results.txt");
        std::cout << "Results exported to benchmark_results.txt" << std::endl;
    } catch(const std::exception& e) {
        std::cout << "Export failed: " << e.what() << std::endl;
    }
    
    std::cout << "Total operations performed: " << processor.get_operation_count() << std::endl;
    
    return 0;
}
