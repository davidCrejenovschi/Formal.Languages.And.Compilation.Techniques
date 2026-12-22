#include <iostream>
using namespace std;

int main() {
    int a, b, c, d;
    a = 1'000'000;
    b = 0x1F + 0b1010;
    c = 017u;
    d = 42LL;
    cout << a + b + c + d << endl;
    return 0;
}
