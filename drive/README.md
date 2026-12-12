# Differential drive simulator

**AI-assisted kinematic simulation · pending personal review.** Predict planar motion from constant left and right wheel rim velocities. A change in speed difference changes curvature. A change in mean speed changes translation.

```mermaid
flowchart TD
 A["Left and right speeds"] --> B["Mean speed and yaw rate"]
 C["Track width"] --> B
 B --> D["Sample exact poses"]
 E["Duration"] --> D
 D --> F["Equal-scale path and arrow"]
 D --> G["End coordinates"]
```

## Run and test

Open [the local HTML file](../web/index.html) from a downloaded copy in a modern browser. Choose Drive. No installation is needed for the UI. To test both models from the repository root with Node 20+, run

```sh
node --test tests/models.test.js
```

![Drive tab with default simulated settings](demo.png)

## Why the path turns

With b in metres and wheel speeds in m/s, v = (R + L)/2 and ω = (R − L)/b in rad/s. From zero heading and position, θ = ωt, x = (v/ω)sin θ and y = (v/ω)(1 − cos θ). At zero angular speed x = vt and y = 0. [The model](../web/models.js) uses an equivalent half-angle expression to preserve the straight-line limit. The arrow indicates heading. The chart auto-scales with identical horizontal and vertical scales.

| L, R (m/s) | b (m) | Duration (s) | Check |
| --- | --- | --- | --- |
| 0.30, 0.60 | 0.40 | 4 | Radius 0.6 m, endpoint (0.084672, 1.193995) m |
| 0.30, 0.30 | 0.40 | 4 | East 1.2 m |
| −0.30, 0.30 | 0.40 | 4 | Fixed midpoint, yaw 6 rad |

The controls prescribe velocity directly. There is no motor dynamics, localization or traction model. Overlapping turns can share the same path. Use Replay to observe direction. Next try piecewise commands and compare integration error. [Learning guide](../docs/ownership.md)
