#include <iostream>
using namespace std;
int main() {
    float a,b,c;
    cout<< "nhap vao so a: ";
    cin >> a;
    cout << "nhap vao so b: ";
    cin >> b;
    cout << "nhap vao so c: ";
    cin >> c;
    float tong = a + b + c;
    float trungbinh = tong / 3;
    cout << "tong cua a,b,c la: " << tong <<endl;
    cout << "trung binh cua a,b,c la: " << trungbinh << endl;
    return 0;
}
