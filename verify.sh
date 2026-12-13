#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
cmake -S cpp -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
node --test tests/*.test.js
python -m unittest discover -s vision
python vision/train.py --check
node tests/compare.js build/odometry
cd sensors
python generate.py --check
python -m unittest discover -s tests
python -m pip check
python lab.py data/step.csv --out out/step
python lab.py data/wave.csv --out out/wave
