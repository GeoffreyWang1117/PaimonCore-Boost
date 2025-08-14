// optimization_heavy.cpp - 编译器优化密集型测试
// 测试编译器优化器的性能，包含复杂的循环和数学计算

#include <iostream>
#include <vector>
#include <cmath>
#include <algorithm>
#include <numeric>
#include <random>
#include <chrono>

// 1. 复杂的数学计算函数
double complex_mathematical_function(double x, double y) {
    double result = 0.0;
    
    // 三角函数组合
    result += std::sin(x) * std::cos(y) + std::tan(x * y);
    result += std::sinh(x) * std::cosh(y) + std::tanh(x + y);
    
    // 指数和对数
    result += std::exp(x * 0.1) * std::log(std::abs(y) + 1.0);
    result += std::pow(x, 2.5) * std::sqrt(std::abs(y) + 1.0);
    
    // 复杂的条件分支
    if (result > 0) {
        result = std::atan2(result, x) + std::asin(std::min(1.0, std::max(-1.0, y * 0.1)));
    } else {
        result = std::atan(result) + std::acos(std::min(1.0, std::max(-1.0, x * 0.1)));
    }
    
    return result;
}

// 2. 嵌套循环密集型函数
std::vector<std::vector<double>> matrix_operations(size_t size) {
    std::vector<std::vector<double>> matrix1(size, std::vector<double>(size));
    std::vector<std::vector<double>> matrix2(size, std::vector<double>(size));
    std::vector<std::vector<double>> result(size, std::vector<double>(size, 0.0));
    
    // 初始化矩阵
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_real_distribution<double> dist(-10.0, 10.0);
    
    for (size_t i = 0; i < size; ++i) {
        for (size_t j = 0; j < size; ++j) {
            matrix1[i][j] = dist(gen);
            matrix2[i][j] = dist(gen);
        }
    }
    
    // 矩阵乘法 (O(n³) 复杂度)
    for (size_t i = 0; i < size; ++i) {
        for (size_t j = 0; j < size; ++j) {
            for (size_t k = 0; k < size; ++k) {
                result[i][j] += matrix1[i][k] * matrix2[k][j];
                // 额外的数学运算增加编译复杂度
                result[i][j] += complex_mathematical_function(matrix1[i][k], matrix2[k][j]) * 0.001;
            }
        }
    }
    
    // 矩阵转置和额外操作
    for (size_t i = 0; i < size; ++i) {
        for (size_t j = i + 1; j < size; ++j) {
            std::swap(result[i][j], result[j][i]);
            result[i][j] = std::sin(result[i][j]) + std::cos(result[j][i]);
        }
    }
    
    return result;
}

// 3. 递归和动态规划组合
class OptimizationTester {
private:
    mutable std::vector<std::vector<double>> memo;
    
public:
    OptimizationTester(size_t size) : memo(size, std::vector<double>(size, -1.0)) {}
    
    // 复杂递归函数（带记忆化）
    double complex_recursive_function(size_t i, size_t j) const {
        if (i == 0 || j == 0) return 1.0;
        if (i >= memo.size() || j >= memo[0].size()) return 0.0;
        
        if (memo[i][j] != -1.0) {
            return memo[i][j];
        }
        
        double result = 0.0;
        
        // 多重递归调用
        result += 0.3 * complex_recursive_function(i-1, j) * std::sin(static_cast<double>(i));
        result += 0.3 * complex_recursive_function(i, j-1) * std::cos(static_cast<double>(j));
        result += 0.4 * complex_recursive_function(i-1, j-1) * std::tan(static_cast<double>(i+j) * 0.1);
        
        // 复杂数学运算
        result = std::pow(std::abs(result), 0.8) * std::exp(-0.01 * (i + j));
        
        memo[i][j] = result;
        return result;
    }
    
    // 向量化操作（测试编译器自动向量化）
    std::vector<double> vectorized_operations(const std::vector<double>& input) const {
        std::vector<double> result(input.size());
        
        // 复杂的向量运算
        for (size_t i = 0; i < input.size(); ++i) {
            double x = input[i];
            
            // 多重数学函数调用
            result[i] = std::sin(x) * std::cos(x * 2) + std::exp(-x * x * 0.1);
            result[i] += std::log(std::abs(x) + 1) * std::sqrt(std::abs(x) + 1);
            result[i] *= std::pow(1.1, static_cast<double>(i % 10));
            
            // 条件分支（影响向量化）
            if (i % 3 == 0) {
                result[i] += std::sinh(x * 0.1);
            } else if (i % 3 == 1) {
                result[i] += std::cosh(x * 0.1);
            } else {
                result[i] += std::tanh(x * 0.1);
            }
        }
        
        // 后处理：累积操作
        for (size_t i = 1; i < result.size(); ++i) {
            result[i] += result[i-1] * 0.01; // 数据依赖，阻止部分优化
        }
        
        return result;
    }
    
    // 复杂的模板函数（编译时优化）
    template<int N>
    double template_unrolled_computation(double x) const {
        if constexpr (N <= 0) {
            return 1.0;
        } else {
            double partial = template_unrolled_computation<N-1>(x);
            return partial + std::pow(x, N) / static_cast<double>(factorial<N>());
        }
    }
    
private:
    template<int N>
    constexpr double factorial() const {
        if constexpr (N <= 1) {
            return 1.0;
        } else {
            return N * factorial<N-1>();
        }
    }
};

// 4. 内联函数测试
inline double __forceinline heavy_inline_function(double a, double b, double c) {
    double result = a;
    
    for (int i = 0; i < 50; ++i) {
        result = result * b + c;
        result = std::sin(result * 0.01) * 100;
        result = std::log(std::abs(result) + 1);
        
        if (i % 5 == 0) {
            result += complex_mathematical_function(result, b);
        }
    }
    
    return result;
}

// 5. 函数对象和lambda测试
auto create_complex_lambda() {
    return [](const std::vector<double>& data) {
        std::vector<double> result;
        result.reserve(data.size());
        
        std::transform(data.begin(), data.end(), std::back_inserter(result),
                      [](double x) {
                          double temp = x;
                          for (int i = 0; i < 10; ++i) {
                              temp = std::sin(temp) + std::cos(temp * 2);
                              temp *= std::exp(-0.01 * i);
                          }
                          return temp;
                      });
        
        // 排序和去重（复杂STL操作）
        std::sort(result.begin(), result.end());
        result.erase(std::unique(result.begin(), result.end()), result.end());
        
        return result;
    };
}

int main() {
    std::cout << "=== C++ Optimization Heavy Compilation Benchmark ===" << std::endl;
    
    auto start_time = std::chrono::high_resolution_clock::now();
    
    // 1. 矩阵运算测试
    std::cout << "Running matrix operations..." << std::endl;
    auto matrix_result = matrix_operations(50);
    std::cout << "Matrix result sum: " 
              << std::accumulate(matrix_result.begin(), matrix_result.end(), 0.0,
                               [](double sum, const auto& row) {
                                   return sum + std::accumulate(row.begin(), row.end(), 0.0);
                               }) << std::endl;
    
    // 2. 递归函数测试
    std::cout << "Running recursive function test..." << std::endl;
    OptimizationTester tester(30);
    double recursive_sum = 0.0;
    for (size_t i = 1; i < 20; ++i) {
        for (size_t j = 1; j < 20; ++j) {
            recursive_sum += tester.complex_recursive_function(i, j);
        }
    }
    std::cout << "Recursive function sum: " << recursive_sum << std::endl;
    
    // 3. 向量化操作测试
    std::cout << "Running vectorized operations..." << std::endl;
    std::vector<double> test_data(10000);
    std::iota(test_data.begin(), test_data.end(), -5000.0);
    std::transform(test_data.begin(), test_data.end(), test_data.begin(),
                  [](double x) { return x * 0.001; });
    
    auto vectorized_result = tester.vectorized_operations(test_data);
    double vec_sum = std::accumulate(vectorized_result.begin(), vectorized_result.end(), 0.0);
    std::cout << "Vectorized operations sum: " << vec_sum << std::endl;
    
    // 4. 模板展开测试
    std::cout << "Running template unroll test..." << std::endl;
    double template_result = tester.template_unrolled_computation<15>(2.0);
    std::cout << "Template unroll result: " << template_result << std::endl;
    
    // 5. 内联函数测试
    std::cout << "Running inline function test..." << std::endl;
    double inline_sum = 0.0;
    for (int i = 0; i < 1000; ++i) {
        inline_sum += heavy_inline_function(i * 0.01, 1.1, 0.5);
    }
    std::cout << "Inline function sum: " << inline_sum << std::endl;
    
    // 6. Lambda和STL算法测试
    std::cout << "Running lambda and STL test..." << std::endl;
    auto lambda_processor = create_complex_lambda();
    auto lambda_result = lambda_processor(std::vector<double>(test_data.begin(), test_data.begin() + 1000));
    std::cout << "Lambda result size: " << lambda_result.size() << std::endl;
    
    auto end_time = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end_time - start_time);
    
    std::cout << "\nTotal execution time: " << duration.count() << " ms" << std::endl;
    std::cout << "Optimization heavy benchmark completed successfully!" << std::endl;
    
    return 0;
}
