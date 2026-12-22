#include <iostream>
using namespace std;

int main() {
    int s, i;
    s = 0;
    i = 01;
    while (i <= 0x0A) {
        s = s + i;
        i = i + 1;
    }
    cout << s << endl;
    return 0;
}
