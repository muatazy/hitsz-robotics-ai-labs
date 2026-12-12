# C++17 robotics fundamentals

**AI-assisted simulation · pending personal review.** Given a point in a moving robot frame and two calibrated wheel rim speeds, predict its world position without dividing by zero on straight paths. The header-only library also includes a discrete PID controller.

```mermaid
flowchart TD
  A["Wheel speeds, track, time"] --> B["advance"]
  B --> C["Pose and yaw"]
  C --> D["World or local point"]
  E["Vec2 rotation"] --> D
  F["Target and measurement"] --> G["PID with output limit"]
  G --> H["Scalar command"]
```

## Run

Linux, CMake 3.20+, Make and a C++17 compiler. From this directory run

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
./build/odometry > build/path.csv
tail -1 build/path.csv
```

![Actual console output from the example and tests](demo.png)

The example moves for 4 s with speeds 0.30 and 0.60 m/s and track 0.40 m. The last row is `4.000000000,0.084672005,1.193995498,3.000000000`. The example outputs the axle midpoint. Transform any local point using the pose at the required time.

## Mathematics and use

A robot facing +x has yaw 0. Positive yaw is counterclockwise. World points are p + R(θ)q. Invert by subtracting p first, then rotating by −θ. Velocities use rotation alone. The library stores unwrapped radians.

```cpp
#include <robotics/motion.hpp>
#include <robotics/pid.hpp>

int main() {
    auto pose = robotics::advance({}, 0.30, 0.60, 0.40, 4.0);
    auto point = pose.world({0.10, 0});
    robotics::PID controller(2, 0.5, 0.1, 1);
    double command = controller.step(1, point.x, 0.02);
    return command > 1;
}
```

For half-turn a = (right − left) Δt / (2b), the chord length is v Δt sin(a)/a, with v the mean wheel speed and b the track width. The chord points along θ + a. A Taylor approximation near zero avoids an undefined ratio. See [motion.hpp](include/robotics/motion.hpp).

[pid.hpp](include/robotics/pid.hpp) differentiates the measured value to avoid a target kick. The first derivative is zero. It clamps the provisional output and freezes integration if error would push further into saturation. Call reset between unrelated experiments. The controller does not drive the odometry example.

## Review

Tests cover frame inversion, spin, reverse, near-straight motion and controller state. The [cross-check](../tests/compare.js) compares 101 samples. There is no slip model, unit type system or noise filtering. Use ordinary finite laboratory scales. Next add encoder quantization and compare position drift. [Learning guide](../docs/ownership.md)
