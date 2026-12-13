# Robotics & AI · learning laboratory

**Muataz Yahya · Robotics & Artificial Intelligence Engineering · HITSZ**

[中文](docs/zh.md) · [العربية](docs/ar.md) · [Portfolio](https://muatazy.github.io/) · [Study guide](docs/ownership.md)

Six AI-assisted simulations exploring motion, feedback and sensing. Automated tests cover the supplied examples. My personal replication is pending. All data is synthetic. No hardware trials or university assessments are included.

**Try two experiments** · [Replay a visual inspection error](https://muatazy.github.io/lab/vision/index.html?example=miss) · [Move a two-link arm](https://muatazy.github.io/lab/arm/index.html)

The inspection model caught all 200 solid blanks in the stress set, but also flagged 89 of the 200 through-holes. In the replay, set the horizontal offset to zero and compare the decision. [Inspect the benchmark](vision/README.md) · [Read the test](tests/vision.test.js)

| Question | Start here | Reproduce |
| --- | --- | --- |
| How do I move a point from the robot frame into the world? | [C++17 library](cpp/README.md) | CMake and CTest |
| Where will two wheel speeds take the robot? | [Differential drive](drive/README.md) | [Run simulator](https://muatazy.github.io/lab/index.html?mode=drive) · Node |
| What limits overshoot? | [Interactive PID lab](pid/README.md) | [Run controller](https://muatazy.github.io/lab/index.html?mode=pid) · Node |
| When does smoothing increase error? | [Python sensor lab](sensors/README.md) | Python and Matplotlib |
| Can an inspection model distinguish a bore from solid metal? | [Visual inspection](vision/README.md) | Python, Node and browser |
| Can two arm poses reach the same target? | [Planar arm](arm/README.md) | Browser and Node |

## Run the demos

Download the repository and open **web/index.html** locally. For the other demos open [visual inspection](web/vision/index.html) or [the arm](web/arm/index.html) from the same download. No server or packages are needed for the browser interfaces. On the motion page select Drive or PID. Use the arrow keys on any slider. Replay traces the response over simulated time, while the numbers summarize the entire run. Each tab remembers its settings while the page is open. Reset restores only the selected model. The examples are independent of physical devices.

[![Try the arm demo locally](arm/demo.png)](arm/README.md)

[Inspection benchmark](vision/README.md) · [Motion example](drive/README.md) · [Feedback example](pid/README.md)

## Reproduce all checks

Use Linux, Python 3.12 with venv, CMake 3.20+, Make, a C++17 compiler and Node 20+. From the repository root run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r sensors/requirements.txt
bash verify.sh
```

The script builds and tests the library, runs the browser models under Node, compares the C++ CSV with the browser trajectory, checks Python dependencies and writes two sets of plots and CSVs under sensors/out. The [reproduction record](docs/results.md) describes the fixtures and their limits.

## Repository boundaries

This is a personal learning repository. Each directory describes its problem, assumptions, example, evidence and next experiment. The shared web code lives once in [web](web/index.html). The C++ and browser implementations are separate, so a shared fixture can catch integration mistakes. The moving-average lab stands alone. Future notes and exercises belong here only when I have permission to share them.

Next I want to verify these models by hand and add one new regression test for each. ROS 2 navigation, embedded control and circuit simulation are future study topics.
