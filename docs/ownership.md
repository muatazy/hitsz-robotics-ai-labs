# Learning guide · from reading to independent replication

Start with a prediction on paper. Run the smallest example, change one variable, add a test and record any disagreement. The code was prepared with AI assistance. Personal review remains open for every exercise. Describe only the parts you can reproduce and explain.

## 1 · Frames and geometry

Trace [Vec2 and Pose](../cpp/include/robotics/motion.hpp). A point at (2,1) rotated by a quarter turn becomes (−1,2). Translating by (4,−2) gives (3,0). Reversing the order changes the frame. Build [the tests](../cpp/tests/checks.cpp) and run `ctest --test-dir build -R frames -V` from the repository root after verify.sh.

**Change it.** Add an inverse test with a negative yaw. Add a method for transforming a velocity vector and show why translation drops out. Explain in an interview why rotations preserve lengths but translating a point can change its distance from the origin.

## 2 · Wheel motion

Start in [drive](../web/models.js), then find X and Y in [the renderer](../web/lab.js). With speeds 0.30 and 0.60 m/s, the midpoint moves at 0.45 m/s. Dividing 0.30 m/s by 0.40 m gives 0.75 rad/s. Over 4 s the heading changes by 3 rad. Divide forward speed by yaw rate to get a radius of 0.60 m.

**Change it.** Swap the wheels and write a Node test that x is unchanged and y is negated. Double the track and predict the new turn rate before moving the slider. Explain why equal world scales matter for checking a circle and why equal wheel speeds require a special limit.

## 3 · Feedback

Read pid in [models.js](../web/models.js) and compare [the C++ controller](../cpp/include/robotics/pid.hpp). One has direct access to velocity, while the other estimates it from successive observations. At rest with gains (12,1,5) the requested force exceeds the 6 N limit. The accepted integral stays zero. After 0.01 s velocity reaches 0.06 m/s and position reaches 0.0006 m.

**Change it.** Set Ki to zero, compare Kd at 0 and 5, then add a constant opposing load to the acceleration equation. Test the final error with and without integral action. Explain the difference between derivative kick, damping and integrator windup. A quiet final sample alone does not prove a well-damped loop.

## 4 · Ranging

Read [smooth](../sensors/lab.py). With values [1,3,5,9] and window 2, the running means are [1,2,4,7]. The first average contains only one value. Recalculate the five samples ending at 5.10 s in data/step.csv. Check the result against filtered.csv.

**Change it.** Compare windows 1, 5 and 11. Add a median filter and inject one outlier into a separate signal. Test the first sample and an oversized window. Explain how a cleaner plateau can coexist with a worse overall error.

## 5 · Visual inspection

Follow a pixel crop through [feature extraction](../web/vision/camera.js) and [training](../vision/train.py). Compare a dim solid part with the recorded false alarm. Before modifying the feature locations, explain why a threshold chosen using the stress set would compromise its role as an independent evaluation. [Experiment and interview prompts](../vision/README.md)

## 6 · Arm geometry

Trace a target from the pointer to SI coordinates and into [the solver](../web/arm/kinematics.js). Predict the maximum and minimum radii. Show both elbow branches on paper, then design a joint-limit test. [Derivation and exercise](../arm/README.md)

## Record ownership

For each project write a dated note with the initial prediction, command, output, one failed idea, one original code change and the new test. Keep the assistance disclosure when presenting these exercises. Mark an experiment personally reproduced only after you can rerun and debug it independently.

Copy the table for each experiment. Record the prediction before running the test. Change one variable at a time and review your local notes before sharing them.

| Field | Record |
| --- | --- |
| Study and date | Revision, command or interface settings |
| Prediction | Number with units or predicted class and reason |
| Observation | Actual value and difference from the prediction |
| Your change | File, function and hypothesis |
| Verification | New test and its result before and after your edit |
| Limits | Failure conditions and untested cases |
| Contribution | Your own work, tools and references used |
