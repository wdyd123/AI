#include <iostream>
#include <vector>

int main() {
    const std::vector<int> numbers{1, 2, 3, 4, 5};
    int sum = 0;
    for (const int number : numbers) {
        sum += number; // Set a breakpoint here and press F5.
    }
    std::cout << "Hello, C++! MSVC is ready.\n";
    std::cout << "Sum = " << sum << '\n';
    return 0;
}
