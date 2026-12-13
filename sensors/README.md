# Python robotics sensor data lab

**AI-assisted synthetic experiment · pending personal review.** Test when smoothing a noisy range measurement helps and when delay dominates.

```mermaid
flowchart TD
 A["Step or sine reference"] --> B["Seeded Gaussian noise"]
 B --> C["CSV validation"]
 C --> D["Trailing mean"]
 A --> E["RMSE and delay"]
 D --> E
 C --> E
 E --> F["Matplotlib and CSV"]
```

## Reproduce

Run from this directory on Linux with Python 3.12. The CSVs are included. Regeneration uses a fixed seed of 42 in [generate.py](generate.py). It replaces the two sample files, so save custom recordings separately.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate.py --check
python -m unittest discover -s tests
python lab.py data/step.csv --window 5 --out out/step
python lab.py data/wave.csv --window 5 --out out/wave
python lab.py data/step.csv --window 11 --out out/wide
```

Each output directory contains filtered.csv and signal.png. The plot below was produced by the five-sample step run.

![Matplotlib output with raw, reference and smoothed traces](signal.png)

## Interpretation

Each file has 201 samples at 20 Hz. The reference is 1 m until 5 s then 2 m, or 1.5 + 0.3 sin(πt/2) m. The same seeded noise sequence with nominal standard deviation 0.08 m is reused. CSV units are seconds and metres. Timestamps must be finite and strictly increasing.

[The filter](lab.py) maintains a rolling sum and queue in O(window) memory. Divide the sum of the last k observations by k, where k is the smaller of window length and samples seen. The plotting and CSV stages still store complete traces. RMSE is the square root of the mean squared difference to the reference, including warm-up. Delay uses the first crossing of the midpoint after one upward step.

| Signal | Window | Raw RMSE (m) | Filtered RMSE (m) | Delay (s) |
| --- | --- | --- | --- | --- |
| Step | 5 | 0.075213 | 0.077128 | 0.100 |
| Step | 11 | 0.075213 | 0.120646 | 0.250 |
| Sine | 5 | 0.075213 | 0.043219 | n/a |

On the first 100 flat samples of the step, RMSE falls from 0.070325 m to 0.032749 m with window five. The lag at the jump reverses that improvement over the full signal. Delay is sample-quantized. The lab assumes uniformly sampled data for timing interpretation. It lacks dropouts, outliers and real calibration. Next run multiple independent seeds. [Learning guide](../docs/ownership.md)
