// fast_math_test.cpp - 数学计算密集型测试
#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
#include <chrono>
#include <random>

// 数学计算函数
double complex_math_function(double x, double y) {
    double result = 0.0;
    
    // 三角函数
    result += std::sin(x) * std::cos(y);
    result += std::tan(x * 0.1) + std::atan(y * 0.1);
    
    // 指数和对数
    result += std::exp(x * 0.01) * std::log(std::abs(y) + 1.0);
    result += std::pow(x, 1.5) + std::sqrt(std::abs(y) + 1.0);
    
    return result;
}

// 矩阵运算类
class SimpleMatrix {
private:
    std::vector<std::vector<double>> data;
    size_t rows, cols;
    
public:
    SimpleMatrix(size_t r, size_t c) : rows(r), cols(c) {
        data.resize(rows);
        for (auto& row : data) {
            row.resize(cols, 0.0);
        }
    }
    
    double& operator()(size_t i, size_t j) { return data[i][j]; }
    const double& operator()(size_t i, size_t j) const { return data[i][j]; }
    
    SimpleMatrix multiply(const SimpleMatrix& other) const {
        SimpleMatrix result(rows, other.cols);
        
        for (size_t i = 0; i < rows; ++i) {
            for (size_t j = 0; j < other.cols; ++j) {
                for (size_t k = 0; k < cols; ++k) {
                    result(i, j) += data[i][k] * other(k, j);
                }
            }
        }
        
        return result;
    }
    
    void fill_random() {
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<double> dist(-10.0, 10.0);
        
        for (size_t i = 0; i < rows; ++i) {
            for (size_t j = 0; j < cols; ++j) {
                data[i][j] = dist(gen);
            }
        }
    }
    
    double sum() const {
        double total = 0.0;
        for (const auto& row : data) {
            total += std::accumulate(row.begin(), row.end(), 0.0);
        }
        return total;
    }
};

// 优化数学计算函数
double optimized_recursive_computation(double x, int depth = 10) {
    // 使用循环代替递归以避免编译深度问题
    double result = x;
    for (int i = 1; i <= std::min(depth, 10); ++i) {
        result = result * 0.9 + x;
    }
    return result;
}

// 向量化测试
std::vector<double> vectorized_math(const std::vector<double>& input) {
    std::vector<double> result(input.size());
    
    // 复杂的数学运算
    std::transform(input.begin(), input.end(), result.begin(),
                  [](double x) {
                      double temp = x;
                      for (int i = 0; i < 20; ++i) {
                          temp = std::sin(temp * 0.1) + std::cos(temp * 0.2);
                          temp += std::exp(-temp * temp * 0.001);
                      }
                      return temp;
                  });
    
    return result;
}

int main() {
    std::cout << "Fast Math Compilation Test" << std::endl;
    
    auto start = std::chrono::high_resolution_clock::now();
    
    // 1. 基本数学函数测试
    double math_sum = 0.0;
    for (int i = 0; i < 1000; ++i) {
        math_sum += complex_math_function(i * 0.01, (i + 1) * 0.01);
    }
    std::cout << "Math function sum: " << math_sum << std::endl;
    
    // 2. 矩阵运算测试
    SimpleMatrix m1(20, 20), m2(20, 20);
    m1.fill_random();
    m2.fill_random();
    
    auto m3 = m1.multiply(m2);
    std::cout << "Matrix multiply result sum: " << m3.sum() << std::endl;
    
    // 3. 优化计算测试
    double recursive_result = optimized_recursive_computation(2.0, 10);
    std::cout << "Optimized computation result: " << recursive_result << std::endl;
    
    // 4. 向量化数学运算
    std::vector<double> test_data(5000);
    std::iota(test_data.begin(), test_data.end(), -2500.0);
    std::transform(test_data.begin(), test_data.end(), test_data.begin(),
                  [](double x) { return x * 0.001; });
    
    auto vectorized_result = vectorized_math(test_data);
    double vec_sum = std::accumulate(vectorized_result.begin(), vectorized_result.end(), 0.0);
    std::cout << "Vectorized math sum: " << vec_sum << std::endl;
    
    auto end = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
    
    std::cout << "Total execution time: " << duration.count() << " ms" << std::endl;
    
    return 0;
}
