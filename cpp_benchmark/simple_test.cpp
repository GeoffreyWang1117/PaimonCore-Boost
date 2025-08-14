// simple_test.cpp - 简化的编译测试
#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
#include <chrono>

// 模板函数测试
template<int N>
struct Factorial {
    static const int value = N * Factorial<N-1>::value;
};

template<>
struct Factorial<0> {
    static const int value = 1;
};

// 简单的计算密集型函数
double compute_heavy_math(double x) {
    double result = 0;
    for(int i = 0; i < 1000; ++i) {
        result += std::sin(x + i) * std::cos(x - i);
        result += std::sqrt(std::abs(result)) * 0.001;
    }
    return result;
}

int main() {
    std::cout << "C++ Compilation Test" << std::endl;
    
    auto start = std::chrono::high_resolution_clock::now();
    
    // 模板计算
    std::cout << "Factorial<10> = " << Factorial<10>::value << std::endl;
    
    // 向量计算
    std::vector<double> data(10000);
    std::iota(data.begin(), data.end(), 1.0);
    
    std::transform(data.begin(), data.end(), data.begin(),
                  [](double x) { return compute_heavy_math(x * 0.001); });
    
    double sum = std::accumulate(data.begin(), data.end(), 0.0);
    
    auto end = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
    
    std::cout << "Sum: " << sum << std::endl;
    std::cout << "Time: " << duration.count() << " ms" << std::endl;
    
    return 0;
}
