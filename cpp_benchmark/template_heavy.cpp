// template_heavy.cpp - 模板元编程密集型测试
// 这个文件专门测试编译器的模板实例化能力，非常依赖CPU性能

#include <iostream>
#include <vector>
#include <string>
#include <memory>
#include <algorithm>
#include <type_traits>
#include <tuple>
#include <chrono>
#include <array>

// 1. 复杂的模板元编程 - 编译时计算
template<int N>
struct Factorial {
    static constexpr int value = N * Factorial<N-1>::value;
};

template<>
struct Factorial<0> {
    static constexpr int value = 1;
};

// 2. 变参模板递归
template<typename... Args>
struct TypeCounter;

template<>
struct TypeCounter<> {
    static constexpr size_t value = 0;
};

template<typename First, typename... Rest>
struct TypeCounter<First, Rest...> {
    static constexpr size_t value = 1 + TypeCounter<Rest...>::value;
};

// 3. SFINAE 和 type_traits 大量使用
template<typename T>
typename std::enable_if<std::is_integral<T>::value, T>::type
complex_function(T value) {
    return value * 2;
}

template<typename T>
typename std::enable_if<std::is_floating_point<T>::value, T>::type
complex_function(T value) {
    return value * 3.14;
}

template<typename T>
typename std::enable_if<std::is_same<T, std::string>::value, std::string>::type
complex_function(const T& value) {
    return value + "_processed";
}

// 4. 复杂的模板类层次结构
template<typename T, size_t N>
class Matrix {
private:
    std::array<std::array<T, N>, N> data;
    
public:
    Matrix() {
        for(size_t i = 0; i < N; ++i) {
            for(size_t j = 0; j < N; ++j) {
                data[i][j] = T{};
            }
        }
    }
    
    template<typename U>
    Matrix<T, N> operator*(const Matrix<U, N>& other) const {
        Matrix<T, N> result;
        for(size_t i = 0; i < N; ++i) {
            for(size_t j = 0; j < N; ++j) {
                for(size_t k = 0; k < N; ++k) {
                    result.data[i][j] += data[i][k] * other.data[k][j];
                }
            }
        }
        return result;
    }
    
    T& operator()(size_t i, size_t j) { return data[i][j]; }
    const T& operator()(size_t i, size_t j) const { return data[i][j]; }
};

// 5. 大量的模板特化
template<typename T, int N>
struct PowerCalculator {
    static T calculate(T base) {
        return base * PowerCalculator<T, N-1>::calculate(base);
    }
};

template<typename T>
struct PowerCalculator<T, 0> {
    static T calculate(T base) {
        return T{1};
    }
};

template<typename T>
struct PowerCalculator<T, 1> {
    static T calculate(T base) {
        return base;
    }
};

// 6. 变参模板和完美转发
template<typename Func, typename... Args>
auto time_function(Func&& f, Args&&... args) 
    -> decltype(std::forward<Func>(f)(std::forward<Args>(args)...)) {
    auto start = std::chrono::high_resolution_clock::now();
    auto result = std::forward<Func>(f)(std::forward<Args>(args)...);
    auto end = std::chrono::high_resolution_clock::now();
    
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    std::cout << "Function took: " << duration.count() << " microseconds" << std::endl;
    
    return result;
}

// 7. 复杂的 constexpr 函数
constexpr int fibonacci(int n) {
    return (n <= 1) ? n : fibonacci(n-1) + fibonacci(n-2);
}

// 8. 模板元编程实现类型列表
template<typename... Types>
struct TypeList {};

template<typename List>
struct ListSize;

template<typename... Types>
struct ListSize<TypeList<Types...>> {
    static constexpr size_t value = sizeof...(Types);
};

template<size_t Index, typename List>
struct TypeAt;

template<size_t Index, typename Head, typename... Tail>
struct TypeAt<Index, TypeList<Head, Tail...>> {
    using type = typename TypeAt<Index-1, TypeList<Tail...>>::type;
};

template<typename Head, typename... Tail>
struct TypeAt<0, TypeList<Head, Tail...>> {
    using type = Head;
};

int main() {
    std::cout << "=== C++ Template Heavy Compilation Benchmark ===" << std::endl;
    
    // 测试编译时计算
    std::cout << "Factorial<10> = " << Factorial<10>::value << std::endl;
    std::cout << "Factorial<15> = " << Factorial<15>::value << std::endl;
    
    // 测试类型计数
    using TestTypes = TypeList<int, double, std::string, std::vector<int>>;
    std::cout << "Type count: " << ListSize<TestTypes>::value << std::endl;
    
    // 测试SFINAE
    std::cout << "complex_function(42) = " << complex_function(42) << std::endl;
    std::cout << "complex_function(3.14) = " << complex_function(3.14) << std::endl;
    std::cout << "complex_function(\"test\") = " << complex_function(std::string("test")) << std::endl;
    
    // 测试矩阵计算
    Matrix<double, 3> m1, m2;
    m1(0,0) = 1.0; m1(1,1) = 2.0; m1(2,2) = 3.0;
    m2(0,0) = 2.0; m2(1,1) = 3.0; m2(2,2) = 4.0;
    
    auto result = m1 * m2;
    std::cout << "Matrix multiplication result(1,1): " << result(1,1) << std::endl;
    
    // 测试幂计算
    std::cout << "PowerCalculator<double, 5>::calculate(2.0) = " 
              << PowerCalculator<double, 5>::calculate(2.0) << std::endl;
    
    // 测试计时函数
    auto lambda = [](int n) { return fibonacci(n); };
    std::cout << "fibonacci(35) = " << time_function(lambda, 35) << std::endl;
    
    // 大量模板实例化
    std::vector<int> vec = {1, 2, 3, 4, 5};
    std::transform(vec.begin(), vec.end(), vec.begin(), 
                   [](int x) { return PowerCalculator<int, 3>::calculate(x); });
    
    std::cout << "Transformed vector: ";
    for(auto x : vec) std::cout << x << " ";
    std::cout << std::endl;
    
    return 0;
}
