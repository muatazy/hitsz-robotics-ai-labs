# Visual inspection under changing light

**AI-assisted prototype · awaiting personal replication · synthetic grayscale crops only**

A fixture holds one circular part under an overhead camera. Can a two-feature classifier tell a through-hole from a solid blank when light, glare and alignment change? The positive class is **solid**. This study assumes an approximate center and a fixed scale. It does not find parts in arbitrary images.

![Actual replay of the first false alarm from the stress set](demo.png)

## Reproduce

Use Python 3.12 and Node 20+ with no extra packages for this exercise. Run from the repository root.

```sh
python vision/train.py --check
python -m unittest discover -s vision
node --test tests/vision.test.js
```

Open [web/vision/index.html](../web/vision/index.html) in a browser after downloading the repository. Select a solid blank and set light to 32%. Try **Replay a mistake** to load the exact parameters of a misclassified stress sample. Append `?lang=zh` or `?lang=ar` for the other languages. The app does not request a camera or network connection.

Run `python vision/train.py` to deliberately regenerate the tracked model, test summaries and example. The check mode retrains and verifies them without writing. Review the diff and the reported examples before committing new results.

## Architecture

```mermaid
flowchart TD
 A["Paired scenes with separate seeds"] --> B["96 × 96 luminance crop"]
 B --> C["Mean center and rim intensities"]
 C --> D["Fit logistic regression on training data"]
 C --> E["Tune two rules on validation data"]
 D --> F["Frozen coefficients"]
 E --> F
 F --> G["Standard and stress evaluations"]
 F --> H["Interactive pixel inference"]
 G --> I["Recorded error replay"]
 I --> H
```

The [camera simulator](../web/vision/camera.js) draws a metal surface, optional bore, directional reflections, glare and noise. The classifier sees the pixel array alone. Each [pair](fixtures.js) shares a seed and all nuisance settings across labels. A seed belongs to only one split.

| Split | Seed range, inclusive | Images | Purpose |
| --- | --- | ---: | --- |
| Training | 110000–110399 | 800 | Fit the two weights and bias |
| Validation | 120000–120099 | 200 | Select the thresholds |
| Standard test | 130000–130199 | 400 | Same parameter ranges, unseen seeds |
| Stress test | 140000–140199 | 400 | Wider parameter ranges, unseen seeds |

Standard scenes use a brightness multiplier from 0.50 to 1.45, horizontal shift up to 6 px and glare up to 0.28. Stress scenes use 0.24 to 1.81, up to 14 px and glare up to 0.95. Both add up to 2 px of center jitter on each axis. These sets share the renderer, so even unseen seeds cannot demonstrate transfer to a real camera.

An early pilot used consecutive seeds directly in a linear congruential generator. Nearly constant first draws gave entire splits different lighting. The retained generator mixes the seed before sampling. The pilot results were discarded, all four ranges were replaced, and a regression test now checks lighting coverage.

## Model and baselines

Let C be mean luminance inside an 8 px disk and R the mean in a 20–26 px annulus, both centered at (47.5, 47.5). The fixed rule predicts solid for C ≥ 78. The relative rule uses C ≥ 0.52 R. The validation search tests integer cutoffs 1–255 and relative cutoffs 0.01–1.50 in steps of 0.01, using minimum error and then the smaller cutoff.

[Python fitting](train.py) uses standardized training features, binary cross-entropy and L2 penalty 0.002 times half the squared weight norm. Full-batch gradient descent runs 600 steps of size 0.3. The model predicts solid when the logistic score is at least 0.5. Standardization is folded into the [export](../web/vision/model.js). With the current weights the score is sigmoid(0.07670115 C − 0.04688594 R − 0.97897488). It is not calibrated as a probability for real parts.

## Held-out results

| Set | Method | TP | FP | TN | FN | Accuracy | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard | Fixed | 197 | 7 | 193 | 3 | 97.50% | 96.57% | 98.50% |
| Standard | Relative | 200 | 3 | 197 | 0 | 99.25% | 98.52% | 100% |
| Standard | Logistic | 200 | 0 | 200 | 0 | 100% | 100% | 100% |
| Stress | Fixed | 179 | 127 | 73 | 21 | 63.00% | 58.50% | 89.50% |
| Stress | Relative | 200 | 145 | 55 | 0 | 63.75% | 57.97% | 100% |
| Stress | Logistic | 200 | 89 | 111 | 0 | 77.75% | 69.20% | 100% |

Precision = TP / (TP + FP). Recall = TP / (TP + FN). The logistic model missed no solid blanks in this stress sample but incorrectly rejected **89 of 200 through-holes**. Replay seed 140001. The hole moved left while the sampled center stayed fixed. Reducing offset and glare separately helps isolate the effect. Perfect standard accuracy hides this failure.

## Learning and next experiment

1. Trace one image through scene, features and predict. At light 0.32 a centered solid blank has center brightness about 44.7. Explain why a threshold of 78 fails.
2. Add an estimator of the part center using its silhouette. Sample both regions relative to that estimate. Keep the original baselines.
3. Freeze your method and reserve new seeds before evaluating. In an interview, explain why related images must remain in one split and why zero missed blanks can coexist with poor precision.

Future hardware work requires an independently labeled dataset, verified optics, controlled exposure and a separate audit for each new fixture. No physical inspection decisions should be based on this demo.
