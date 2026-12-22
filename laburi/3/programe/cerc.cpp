#include <iostream>
using namespace std;

struct Cerc {
    double raza;
};

int main() {
    Cerc c;
    double pi, p, a;
    pi = 3.14159;
    cin >> c.raza;
    p = 2 * pi * c.raza;
    a = pi * c.raza * c.raza;
    cout << p << endl;
    cout << a << endl;
    return 0;
}
