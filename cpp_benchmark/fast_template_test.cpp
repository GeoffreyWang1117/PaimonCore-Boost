// fast_template_test.cpp - 快速模板编译测试
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <memory>
#include <chrono>

// 简单的模板元编程
template<int N>
struct Factorial {
    enum { value = N * Factorial<N-1>::value };
};

template<>
struct Factorial<0> {
    enum { value = 1 };
};

// 模板类
template<typename T, size_t N>
class FixedVector {
private:
    T data[N];
    size_t size_;
    
public:
    FixedVector() : size_(0) {}
    
    void push_back(const T& item) {
        if (size_ < N) {
            data[size_++] = item;
        }
    }
    
    T& operator[](size_t index) { return data[index]; }
    const T& operator[](size_t index) const { return data[index]; }
    
    size_t size() const { return size_; }
    
    template<typename Func>
    void for_each(Func f) {
        for (size_t i = 0; i < size_; ++i) {
            f(data[i]);
        }
    }
};

// 函数模板
template<typename Container, typename Predicate>
auto count_if_custom(const Container& c, Predicate p) -> decltype(c.size()) {
    decltype(c.size()) count = 0;
    for (const auto& item : c) {
        if (p(item)) {
            ++count;
        }
    }
    return count;
}

int main() {
    std::cout << "Fast Template Compilation Test" << std::endl;
    
    // 使用编译时计算
    std::cout << "Factorial<5> = " << Factorial<5>::value << std::endl;
    std::cout << "Factorial<10> = " << Factorial<10>::value << std::endl;
    
    // 使用模板类
    FixedVector<int, 100> vec;
    for (int i = 0; i < 50; ++i) {
        vec.push_back(i * 2);
    }
    
    // 使用lambda和模板函数
    auto even_count = count_if_custom(std::vector<int>{1,2,3,4,5,6,7,8,9,10}, 
                                     [](int x) { return x % 2 == 0; });
    
    std::cout << "Even numbers count: " << even_count << std::endl;
    
    // 模板方法调用
    vec.for_each([](int& x) { x *= 2; });
    
    std::cout << "Vector size: " << vec.size() << std::endl;
    std::cout << "First element: " << vec[0] << std::endl;
    
    return 0;
}
