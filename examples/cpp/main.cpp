#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>

long long total(std::vector<int> values) {
    return std::accumulate(values.begin(), values.end(), 0LL);
}

int main() {
    const char* size = std::getenv("PERF_SIZE");
    std::vector<int> values(size ? std::stoul(size) : 100000, 3);
    long long result = 0;
    for (int i = 0; i < 100; ++i) result += total(values);
    std::cout << result << '\n';
    return result != 300LL * static_cast<long long>(values.size());
}
