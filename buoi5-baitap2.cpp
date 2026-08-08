#include <iostream>
using namespace std;
int main()
 {
     const float PI = 3.14159;
     short bankinh;
     cout << "nhap ban kinh: ";
     cin >> bankinh;
     cout << "chu vi hinh tron la: " << 2*bankinh * PI << endl;
     cout << "dien tich: " << PI * bankinh * bankinh;
     return 0;
 }
