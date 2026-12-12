# Interactive PID control laboratory

**AI-assisted simulation · pending personal review.** How much damping does a position loop need? Adjust the gains for a unit step from rest while the actuator is limited to ±6 N.

```mermaid
flowchart TD
 R["Target 1 m"] --> E["Position error"]
 E --> P["PID with conditional integration"]
 P --> F["Force limit"]
 F --> M["Mass and viscous friction"]
 M --> X["Position and velocity"]
 X --> E
 X --> P
 X --> G["Plot and error metrics"]
```

## Run

Download the repository and open [web/index.html](../web/index.html) in a modern browser. Select PID, vary one slider, then choose Replay. No packages are needed. From the repository root, run the model tests with Node 20+.

```sh
node --test tests/models.test.js
node -e "const {points,...metrics}=require('./web/models').pid(12,1,5); console.log(metrics)"
```

![Actual PID simulation and gain controls](demo.png)

## Model

The mass is 1 kg, viscous damping is 1 N·s/m, and acceleration is (F − bv)/m. The simulated sensor supplies velocity directly. The controller uses error e = 1 − x, a trial integral I + Ki e Δt and command Kp e + trial − Kd v. The force is clipped. Reject the integral update when the clipped part and the error have the same sign. Gains have units N/m, N/(m·s) and N·s/m respectively.

Use semi-implicit Euler for 8 s at Δt = 0.01 s. Advance velocity from net force, then position from the new velocity. Integrated absolute error is the left sum of |e|Δt. Overshoot is the positive part of peak position minus the 1 m target, divided by 1 m and expressed as a percentage. Final error is signed.

| Kp | Ki | Kd | Overshoot | Integrated absolute error |
| --- | --- | --- | --- | --- |
| 12 | 0 | 0 | 53.565% | 1.23967 m·s |
| 12 | 0 | 5 | 0.294% | 0.55233 m·s |
| 12 | 1 | 5 | 3.233% | 0.69371 m·s |

These are outputs of [this model](../web/models.js). Halving Δt changes the last overshoot to 3.294%. No derivative noise, delay or static friction is modeled. A finite trace cannot establish stability. Next add a constant disturbance to investigate the benefit of integral action. [Learning guide](../docs/ownership.md)
