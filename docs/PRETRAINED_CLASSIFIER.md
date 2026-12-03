# Public waste classifier evaluation

## Scope and provenance

On 2026-12-03, the selected [public project 676696](https://studio.edgeimpulse.com/public/676696/live)
was copied to [evaluation project 1181541](https://studio.edgeimpulse.com/studio/1181541).
Restore job 57021033 succeeded. The free account had no private project slots,
so the clone is public and contains only the already-public source data/model.
Main private project 1168582, its camera photos and the installed pilot are separate.

Creator Junfeng Zou declares **BSD-3-Clause** for the public project. This is the
declared model license, not an independent upstream-rights audit of every image.
[Edge Impulse terms, section 3.14](https://www.edgeimpulse.com/legal/terms-of-service)
distinguish creator-licensed public projects; the [Developer Plan](https://www.edgeimpulse.com/pricing)
permits development, testing and prototype deployment. Preserve attribution and
license notices when distributing model binaries. No weights or source images
are redistributed in this repository.

The standard **TensorFlow Lite** C++ deployment v2 was also downloaded and inspected.
Its `model-parameters/model_metadata.h` and `model_variables.h` contain an active
paid-subscription requirement. Choosing the standard engine did not remove this
notice. The 6,101,586-byte ZIP (SHA-256
`f061d2085fea8d3a330bc6ff9a9c83dc3adfad0988a8dae06ce344917287c3a2`)
remains unused with all notices intact. No generated SDK file was compiled or
copied into the firmware. Ask Edge Impulse to clarify these file-specific terms
before using that SDK. The local benchmark instead uses separately downloaded
raw model files and the independently licensed LiteRT runtime.

## Acquired baseline

Impulse 1 / Image block 8 / learning block 9: MobileNetV1 0.1, 16-neuron head,
dropout 0.1, 96x96 grayscale, fit-shortest-axis resize, 30-class softmax.
Source settings are 20 epochs, learning rate 0.0005, CPU and augmentation.

| Item | Verified value |
|---|---|
| Raw int8 weights | 88,152 bytes; `cf28c820cb2239a1a5539168742b8cfbf4f31deed92134ce923bc532a4117dcb` |
| Raw float32 weights | 172,272 bytes; `cf29a760d9a83b60e66891c8c3a162b43b5d98557f904b95f2eead3d0029c3c2` |
| Int8 input | `[1,96,96,1]`, scale 0.003921568859368563, zero point -128 |
| Int8 output | `[1,30]`, scale 1/256, zero point -128 |
| Operators | CONV_2D v3, DEPTHWISE_CONV_2D v3, PAD v2, MEAN v2, FULLY_CONNECTED v4, SOFTMAX v2 |
| Source split | 8,439 training images (1,688 internal validation), 2,092 test images |
| Local test vectors | 2,092 unique source IDs; float32 normalized features, integer 1-based labels |

Exact ordered labels, tensor contracts and all download checksums are pinned in
[`config/pretrained_classifier_676696.json`](../config/pretrained_classifier_676696.json).
They describe object types, not guaranteed disposal destinations. There are no
empty, unknown or multiple-item labels, and no batteries, light bulbs or electronics.
All outputs from this host evaluator have **no bin mapping and no actuation**.
In particular, paper cups are not silently mapped to recyclable paper.
The firmware's central mapping and metadata checks remain unchanged.

This is a model-artifact evaluation, not a third full dataset audit. Feature files
are finite, correctly shaped and labeled, with unique sample IDs. Raw-image
corruption, duplicate photographs, object/session overlap, split leakage and
upstream image licenses are not established by those checks. Source test images
are not a held-out ESP32-CAM collection.

## Measured host results

Both variants executed all 2,092 test tensors with LiteRT 2.4.1 reference CPU
kernels, one thread, NumPy 2.5.5. The [machine-readable report](reports/pretrained_classifier_676696.json)
contains all 30 per-class precision/recall/F1 values and confusion matrices.

| Metric | Int8 | Float32 |
|---|---:|---:|
| Source validation top-1 | 25.95% | 34.60% |
| Studio test top-1 | 25.48% (533/2092) | 34.56% (723/2092) |
| Local reference test top-1 | 25.43% (532/2092) | 34.56% (723/2092) |
| Local weighted F1 | 0.2382 | 0.3243 |
| Local confidence >=0.6, without top tie | 67 | 131 |
| Correct among those confident results | 51 | 114 |
| Tied highest scores | 130 | 0 |
| Confusion matrix matches Studio | No | Yes |

Studio's threshold-aware headline was 2.34% for int8 and 5.45% for float32;
it is different from ordinary top-1 accuracy. Source threshold 0.6 is retained
only for reporting, not selected as a safe actuator threshold. Local int8
round-half-up input conversion produces a confusion-matrix L1 count difference
of 230 from Studio; the similar aggregate accuracy does not establish per-image
parity. Local output digests are regression references, not independent golden
outputs from Studio. Float32 does reproduce the full Studio confusion matrix.

Three diagnostic variants did not resolve int8 parity: truncation after adding
the zero point gave 26.10% / L1 difference 256; ties-to-even rounding gave 25.38%
/ 234; optimized builtins with round-half-up gave 26.39% / 228. Neither the
rounding variant nor kernel choice alone establishes Studio equivalence. No
further speculative changes were made. The reference evaluator remains pinned
to the documented round-half-up conversion and reference CPU kernels.

The baseline fails useful recognition and rejection requirements. No confidence
threshold can supply absent hazardous classes or prove open-set recognition.
It is not accepted for sorting, installed, or flashed.

## Resource boundary

After selecting ESP-EYE / ESP32 240 MHz in the evaluation clone, Studio's standard
TensorFlow Lite int8 profile showed **56.1K RAM, 147.3K flash, 711 ms inference +
15 ms DSP = 726 ms**. Float32 showed **144.6K RAM, 229.4K flash, 1,365 ms total**.
These are Studio estimates, not our TFLite Micro link, arena or physical timing.
The actual board remains configured at 160 MHz. No SDK profile is substituted
for measured camera, HTTP, task, allocator or PSRAM peaks.

The installed four-label pilot remains 1,310,800 bytes, with 225,200 bytes free
in its unchanged 1,536,000-byte application partition. The selected public model
contributes zero bytes to that firmware. Its 30 outputs, PAD operator and missing
reject classes do not meet the existing four-label adapter contract. Do not
relax those checks to make this candidate compile. Any future device diagnostic
adapter must remain non-actuating and validate its own exact tensor contract.

## Reproduction

In evaluation project 1181541, select **impulse 1**. Dashboard -> Download block
output provides learning block 9 raw int8/float32 models and metrics; Image block
8 provides testing features and labels. Run Model testing -> Classify all with
the int8 checkbox enabled before downloading the test metrics. Download filenames
contain block numbers; save the corresponding files locally as listed in the
manifest under ignored `build/model-artifacts/ei1181541-impulse1/`.

Do not fetch the full 3.2 GB image archive for this benchmark. Do not use a private
token URL in scripts. Training/refreshed metrics can change a download; archive
the original files and review any new hashes rather than bypassing verification.

```bat
python -m venv build\model-smoke-venv
build\model-smoke-venv\Scripts\python -m pip install -r tools\model\requirements-smoke.txt
build\model-smoke-venv\Scripts\python tools\model\evaluate_classifier.py
python -m unittest discover -s tests -p test_classifier_evaluation.py
```

Reuse the existing environment when present. The evaluator verifies file hashes,
provenance, model schema/operators, tensor metadata, label order, numeric outputs,
tie rejection and pinned host output digests. Its full per-image result stays in
ignored `build/classifier-676696-report.json`. Offline unit tests need no downloaded
weights, credentials or internet.

## One bounded follow-up experiment

Baseline validation is poor, and the source's larger RGB MobileNetV2 model exceeds
the flash budget. Impulse **3** therefore tests 96x96 RGB **MobileNetV1 0.25**
with the catalog's default direct classification head and 0.1 dropout. It starts
from pretrained transfer-learning features, not the differently sized 0.1 waste
checkpoint. This tests a combined capacity/color change, not an isolated proof
that color caused any improvement.

Feature generation job **57023487** and training job **57023730** completed:
20 epochs, learning rate 0.0005, CPU, augmentation, batch 32, 20% internal validation,
no class weighting, int8 profiling enabled. After 20 initial epochs, Studio
automatically runs 10 fine-tuning epochs in this same job. The original train/test membership
is retained; the internal random validation subset is not proven identical to
the source model's subset. Test results already inspected here are a comparison
benchmark, not a new untouched test set. No hyperparameter sweep is planned.

## RGB experiment result and stopping condition

Impulse 3 / Image block 15 / learning block 16 / C++ deployment v3 completed on
2026-12-03. The [RGB manifest](../config/classifier_1181541_rgb.json) pins the
307,752-byte raw int8 model, SHA-256
`b7a244c9fa05ccb8dc5daca186d2b5509ec238324519eff4da6cc66818db90ad`.
The 885,540-byte float model is for host comparison only and exceeds the 512 KiB
model budget. Input is `[1,96,96,3]`, int8 scale 1/255, zero point -128; output
is `[1,30]` with scale 1/256, zero point -128. Operators match the baseline
except that **PAD is absent**. Label ordering is unchanged.

| Metric | RGB int8 | RGB float32 |
|---|---:|---:|
| Studio validation top-1 (1,688 images) | 54.92% | 56.64% |
| Studio test top-1 (2,092 images) | 56.79% | 58.27% |
| Local reference test top-1 | 56.41% | 58.27% |
| Local weighted F1 | 0.5590 | 0.5780 |
| Local confident / correct confident at source 0.6 | 867 / 717 | 921 / 760 |
| Studio threshold-aware test headline | 34.13% | 36.33% |
| Standard TFLite ESP32 profile: model / DSP / total | 957 / 15 / 972 ms | 2,838 / 15 / 2,853 ms |
| Standard TFLite ESP32 profile: RAM / flash | 123.4K / 357.1K | 356.7K / 921.3K |

The profile target is 240 MHz, not the board's 160 MHz. Source test IDs and labels
are byte-identical to the baseline's test-label file. Float32 again reproduces
Studio's confusion matrix exactly. Int8 has a confusion-count L1 difference of
116; the unresolved numeric parity limitation remains. This is substantially
better source-data recognition, but not validated camera-domain performance.

Selected local int8 class results (all 30 appear in the
[complete report](reports/classifier_1181541_rgb.json)):

| Label | Precision | Recall | F1 | Images |
|---|---:|---:|---:|---:|
| aerosol_cans | 0.5758 | 0.3878 | 0.4634 | 49 |
| office_paper | 0.4462 | 0.3372 | 0.3841 | 86 |
| paper_cups | 0.3652 | 0.5122 | 0.4264 | 82 |
| food_waste | 0.4844 | 0.6327 | 0.5487 | 49 |
| coffee_grounds | 0.6863 | 0.7447 | 0.7143 | 47 |
| eggshells | 0.7195 | 0.7468 | 0.7329 | 79 |

The fresh standard TensorFlow Lite C++ v3 ZIP is 6,276,479 bytes, SHA-256
`02d397533601158d217a4a232fe12111dbebecb1191c6ef6b293687b6f04f68d`.
Both generated metadata headers still carry the paid-subscription notice. This
archive is also unused and unmodified. The source public-project BSD declaration,
personal Developer Plan prototype use and independent runtime remain separate
from these generated-file restrictions; no redistribution grant for SDK code is
inferred. No paid plan, restricted EON engine or license removal was needed for
the raw-model host evaluation.

The existing **12 private ESP32-CAM pilot photos** were then evaluated locally;
none were uploaded to the public clone or used for this training. The diagnostic
uses Pillow JPEG decoding and the actual firmware C center-crop code before RGB
quantization. None reached 0.6 confidence (maximum 0.5820). None of the three
paper views had `office_paper` as the highest score. One of three cup views chose
`paper_cups`, with only 0.4219 confidence. Empty and multiple-item scenes have
no matching reject labels in this model, so their ordinary top-1 outputs are not
valid bin decisions. These correlated handheld views are a diagnostic, not an
independent accuracy estimate or evidence that every future scene will fail.

This establishes a concrete **recognition/data blocker** for sorter deployment.
Do not lower thresholds, alias arbitrary labels to bins, flash a misleading
replacement, or start another experiment on the same inadequate camera sample.
The next deployment candidate needs representative camera-domain material and
reject examples, with separate physical objects/sessions for validation and test.
The evaluation tools and hashes are ready; there is no login/upload blocker.
Before an RGB model can run on the board, it also needs a separate checked
30-output adapter or an explicitly non-actuating diagnostic adapter. The current
four-label grayscale adapter and FOMO metadata guards were not weakened.

Reproduce both RGB host checks with the existing environment:

```bat
build\model-smoke-venv\Scripts\python tools\model\evaluate_classifier.py --artifacts build/model-artifacts/ei1181541-impulse3 --manifest config/classifier_1181541_rgb.json --report build/classifier-1181541-rgb-report.json
build\model-smoke-venv\Scripts\python tools\model\evaluate_saved_captures.py
```

Use the same Dashboard downloads with blocks 15/16 for this experiment. The
second command additionally needs Pillow and the native C compiler already used
by the repository's preprocessing check. It retains private photos in `captures/`
and writes its detailed output only under ignored `build/`. No network, serial
access, motor command or firmware flashing occurs.
