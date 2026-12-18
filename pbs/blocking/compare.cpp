// Reference projection only. Text I/O is included in the measured wall time.
#include <cmath>
#include <iostream>
#include <iomanip>
int main() {
    double lens, yaw, h, d, x, y, z;
    int count;
    std::cin >> lens;
    std::cout << std::setprecision(15);
    while(std::cin >> yaw >> h >> d >> count) {
        double a = std::sin(yaw), b = std::cos(yaw);
        double length = std::hypot(h - .9,d), pitch = (h-.9)/length, flat=d/length;
        for(int i=0;i<count;i++) {
            if(!(std::cin >> x >> y >> z)) return 1;
            double horizontal = x*b-z*a, along = x*a+z*b-d;
            double depth = -along*flat-(y-h)*pitch;
            double up = -along*pitch+(y-h)*flat;
            if(depth<.1 || depth>300) std::cout << "nan nan\n";
            else std::cout << 240+lens*horizontal/depth << ' ' << 135-lens*up/depth << '\n';
        }
    }
}
