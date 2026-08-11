#include <iostream>
using namespace std;
int main() {
    float diem;
    string KhuVuc;
    const float KV1 = 0.75;
    const float KV2 = 0.5;
    const float DIEM_SAN = 20;
    cout << "nhap diem: ";
    cin >> diem;
    cout << "nhap khu vuc: ";
    cin >> KhuVuc;
    if (diem >= DIEM_SAN) {
        if (KhuVuc == "KV1") {
            diem = diem + KV1;
        }
        if (KhuVuc == "KV2") {
            diem = diem + KV2;
        }
        cout << "diem: " << diem << endl;

    } else {
        cout << "khong du dieu kien xet tuyen";
    }
}
