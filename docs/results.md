# Reproduction record · simulation only

This AI-assisted check used GCC 14.2, CMake 4.5.1, Python 3.12.16, Matplotlib 3.10.8 and Node 24.24.0 on Linux. Use [verify.sh](../verify.sh) in the documented environment. These results describe the supplied fixtures, with no hardware or personal verification claimed.

| Check | Observed |
| --- | --- |
| C++ release-mode tests | 13 passed with checks active in release builds |
| Browser model tests in Node | 12 passed across the two models |
| Python unittest | 9 passed, including independent window means for two signals and five window lengths |
| Cross-language trajectory | Maximum Euclidean discrepancy 6.23 × 10⁻¹⁰ m or less over 101 rows after CSV rounding |
| Default PID trace | 801 states, 18 force-limited steps, signed end error −0.017678 m |
| Default step filter | 201 rows, midpoint reached at 5.10 s, full-trace RMSE increased by 0.001915 m |

The first test design assumed a lower full-step RMSE. That assumption failed. Direct averaging of each window independently reproduced the result, so the regression now checks both plateau improvement and full-trace error. The drive comparison tests two expressions of the same motion law. Use the quarter-turn and straight-path analytical cases to check the law itself. The PNGs are actual program outputs or captures from the local applications. To reproduce the console view run the odometry example and CTest. To reproduce the charts open the browser tabs at their default settings or run the Python steps in [the sensor lab](../sensors/README.md).

## Extension · inspection and arm kinematics

The same verification script runs six Python vision tests, eight Node vision tests, model regeneration in check mode and eight Node arm tests. Total across the repository is 56 automated cases, plus the trajectory comparison and regeneration checks.

The [vision study](../vision/README.md) reports a confusion matrix for each baseline and the trained model. The [arm sweep](../arm/README.md) distinguishes reachable targets and singular positions. Both examples remain software-only and AI-assisted.
