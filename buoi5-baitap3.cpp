#include <iostream>
using namespace std;
int main() {
    int tuoi;
    double thunhap;
    cout << "nhap tuoi: ";
    cin >> tuoi;
    cout << "thu nhap cua bn: ";
    cin >> thunhap;
    cout << (tuoi == 18 && thunhap >= 5000000);
    return 0;
}
