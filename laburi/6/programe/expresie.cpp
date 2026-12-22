#include <iostream>
using namespace std;

int main() {
    int a, b, c;
    int e;
    cin >> a;
    cin >> b;
    cin >> c;
    e = (a + b) * (a - b) - 2 * c;
    cout << e << endl;
    return 0;
}
