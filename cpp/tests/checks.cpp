#include <robotics/motion.hpp>
#include <robotics/pid.hpp>
#include <iostream>
#include <limits>
#include <string>

using namespace robotics;
static void near(double actual, double expected) {
    if (!(std::abs(actual - expected) < 1e-10))
        throw std::runtime_error(std::to_string(actual) + " != " + std::to_string(expected));
}
template<class F> void rejects(F fn) {
    try { fn(); } catch (const std::invalid_argument&) { return; }
    throw std::runtime_error("invalid input accepted");
}
int main(int argc, char** argv) {
    if (argc != 2) return 2;
    const std::string test = argv[1];
    const double pi = std::acos(-1.0);
    if (test == "vector") {
        const Vec2 v{3, 4};
        near(v.norm(), 5); near(v.dot({-4, 3}), 0); near((v * 2).y, 8);
    } else if (test == "frames") {
        const Pose p{{4, -2}, pi/2};
        auto w = p.world({2, 1});
        near(w.x, 3); near(w.y, 0); near((p.local(w) - Vec2{2, 1}).norm(), 0);
    } else if (test == "straight") {
        auto p = advance({{1, 2}, pi/2}, .5, .5, .4, 2);
        near(p.position.x, 1); near(p.position.y, 3);
    } else if (test == "arc") {
        auto p = advance({}, 0, 2, 2, pi/2);
        near(p.position.x, 1); near(p.position.y, 1); near(p.yaw, pi/2);
    } else if (test == "spin") {
        auto p = advance({}, -1, 1, .5, 1);
        near(p.position.norm(), 0); near(p.yaw, 4);
    } else if (test == "reverse") {
        auto p = advance(advance({}, .2, .6, .3, 4), -.2, -.6, .3, 4);
        near(p.position.norm(), 0); near(p.yaw, 0);
    } else if (test == "near_straight") {
        near(advance({}, 1, 1 + 1e-13, .4, 3).position.x, 3);
    } else if (test == "invalid") {
        rejects([] { advance({}, 0, 1, 0, 1); });
        rejects([] { advance({}, 0, 1, 1, -1); });
        rejects([] { PID(0, 0, 0, 1).step(1, 0, 0); });
        rejects([] { PID(-1, 0, 0, 1); });
        rejects([] { advance({}, std::numeric_limits<double>::infinity(), 0, 1, 1); });
    } else if (test == "proportional") {
        near(PID(2, 0, 0, 5).step(3, 1, .1), 4);
    } else if (test == "derivative") {
        PID c(0, 0, 1, 10);
        near(c.step(5, 1, .1), 0); near(c.step(8, 1, .1), 0); near(c.step(8, 1.5, .1), -5);
    } else if (test == "integral") {
        PID c(0, 2, 0, 5);
        near(c.step(1, 0, .25), .5); near(c.step(1, 0, .25), 1);
    } else if (test == "saturation") {
        PID c(2, 1, 0, 1);
        for (int i=0; i<100; ++i) near(c.step(10, 0, .1), 1);
        near(c.step(0, 0, .1), 0); near(c.step(-10, 0, .1), -1);
    } else if (test == "reset") {
        PID c(0, 1, 1, 5);
        c.step(2, 1, 1); c.reset(); near(c.step(0, 0, 1), 0);
    } else return 2;
}
