# Planar arm · two revolute joints

**AI-assisted kinematic simulation · awaiting personal replication**

Where can a two-link arm place its tip, and when do two different joint configurations work? Drag a target or use the keyboard sliders. The solid links show the selected solution, and the dashed path shows the other one. The reach boundary is an annulus. An unreachable target hides the pose instead of placing the tip at an incorrect location.

![Simulation captured from the working browser application](demo.png)

## Run and reproduce

Download this repository and open [the arm demo](../web/arm/index.html) locally. A modern browser is sufficient. Add `?lang=ar` or `?lang=zh` to change language. To run the numerical checks from the repository root, use Node 20+.

```sh
node --test tests/arm.test.js
node -e "const {solve}=require('./web/arm/kinematics'); console.log(solve(.32,.22,.36,.22,1))"
```

## System

```mermaid
flowchart TD
  A["Pointer or slider in mm"] --> B["World target in metres"]
  B --> C{"Reachable?"}
  C -->|No| D["Report inner or outer limit"]
  C -->|Yes| E["Solve for both elbow signs"]
  E --> F["Forward kinematics"]
  F --> G["Tip error and singularity check"]
  G --> H["Draw both poses"]
```

[The solver](../web/arm/kinematics.js) uses SI units and radians. [The view](../web/arm/view.js) converts to millimetres and degrees, flips the vertical axis and maps pointer coordinates through the inverse SVG transform.

## Geometry

For link lengths a and b, the distance d = hypot(x,y) must satisfy |a − b| ≤ d ≤ a + b. Here a = 0.32 m and b = 0.22 m, giving a reach of 100 to 540 mm.

1. Compute c = (d² − a² − b²) / (2ab). After the reach check, clamp c to [−1,1] to guard against rounding.
2. Choose q₂ = ±acos(c). The elbow sign selects one of the two solutions.
3. Compute q₁ = atan2(y,x) − atan2(b sin q₂, a + b cos q₂).
4. Reconstruct the tip as (a cos q₁ + b cos(q₁ + q₂), a sin q₁ + b sin(q₁ + q₂)). Measure the Euclidean residual to the target.

The Jacobian determinant is ab sin q₂. At full fold or extension the determinant vanishes and the two branches meet. The tolerance is 10⁻¹⁰ m. For equal links at the origin, any base angle works, and the solver returns zero by convention.

## Checks and limits

| Target in mm | Expected response |
| --- | --- |
| (360, 220) | Positive branch approximately 0.7° and 78.9° |
| (540, 0) | Singular, fully extended |
| (0, 0) | Inside the unreachable disk for the displayed links |
| (565, 160) | Beyond reach |

The automated grid covers 3,721 distinct targets spaced 20 mm apart over a 1.2 m square. For both signs together, 4,440 queries were reachable and 3,002 were rejected. Peak tip residual on the reachable queries was below 10⁻¹² m in Node. This measures floating-point consistency of ideal geometry. It says nothing about the positioning accuracy of hardware.

No loads, motor limits, collisions or physical motion are modeled. Changing the branch can jump between poses. The demo issues no motion commands.

## Learning exercise

Set a target of (320,220) mm and predict one right-angle solution before using the sliders. Change the sign of q₂ and check that the endpoint stays put. Then implement a joint-limit predicate in a separate function and test a reachable target that violates those limits. Explain in an interview why a geometric solution alone cannot guarantee a safe continuous path. An appropriate next experiment is continuity-aware branch selection along a sampled curve.
