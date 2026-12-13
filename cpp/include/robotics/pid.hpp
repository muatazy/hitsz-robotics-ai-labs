#pragma once
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace robotics {
// Fixed gains, symmetric output limit. Differentiate measurement to avoid setpoint kick.
class PID {
    double kp_, ki_, kd_, limit_;
    double sum_ = 0, previous_ = 0;
    bool ready_ = false;
public:
    PID(double kp, double ki, double kd, double limit)
        : kp_(kp), ki_(ki), kd_(kd), limit_(limit) {
        if (!(std::isfinite(kp) && std::isfinite(ki) && std::isfinite(kd)
              && std::isfinite(limit) && limit > 0 && kp >= 0 && ki >= 0 && kd >= 0))
            throw std::invalid_argument("expected nonnegative finite gains and a positive limit");
    }
    void reset() { sum_ = previous_ = 0; ready_ = false; }
    double step(double target, double measured, double dt) {
        if (!(dt > 0 && std::isfinite(dt) && std::isfinite(target) && std::isfinite(measured)))
            throw std::invalid_argument("expected finite samples and a positive time step");
        const double e = target - measured;
        const double rate = ready_ ? (measured - previous_) / dt : 0;
        previous_ = measured;
        ready_ = true;
        const double pd = kp_ * e - kd_ * rate;
        const double candidate = sum_ + ki_ * e * dt;
        const double command = pd + candidate;
        // Freeze integration only when the error pushes further into saturation.
        if (!((command > limit_ && e > 0) || (command < -limit_ && e < 0)))
            sum_ = candidate;
        return std::clamp(command, -limit_, limit_);
    }
};
}  // namespace robotics
