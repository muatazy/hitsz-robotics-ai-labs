#include <robotics/motion.hpp>
#include <iomanip>
#include <iostream>

int main() {
    robotics::Pose pose{};
    std::cout << "t_s,x_m,y_m,yaw_rad\n" << std::fixed << std::setprecision(9);
    for (int i = 0; i <= 100; ++i) {
        std::cout << i * .04 << ',' << pose.position.x << ','
                  << pose.position.y << ',' << pose.yaw << '\n';
        pose = robotics::advance(pose, .3, .6, .4, .04);
    }
}
