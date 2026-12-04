# AI model status and operating contract

A new [private three-category baseline](PRIVATE_RESEARCH_MODEL.md) has trained
in project 1168582, impulse 2, on a reviewed GD subset. It is separate from the
installed camera pilot described below. Int8 validation accuracy is 59.18%; no
new model is approved for sorting and physical actuation remains prohibited.

**2026-12-03: raw pilot integration is available; no model is approved for sorting.**
The [independent TFLite Micro path](TFLITE_INTEGRATION.md) uses the separately
downloaded raw model under Developer Plan personal-prototype terms, preserves
third-party notices, and prohibits arming. It does not compile the restricted
generated Edge Impulse SDK. Host known-vector and preprocessing checks pass;
the real-model ESP32 firmware fits the unchanged application partition. See
[current status](PROJECT_STATUS.md) for exact build/device evidence.

Existing private project
[1168582](https://studio.edgeimpulse.com/studio/1168582), impulse 1, deployment v1:
96x96 grayscale MobileNetV1 0.25 classification, int8, four labels. The
[pilot report](MODEL_PILOT.md) records configuration, checksums, per-class metrics
and resource estimates. Twelve original camera photos produced 25% accuracy on
four correlated internal-validation views; paper had no validation support.
This is unsuitable for sorting. The user confirmed a free account for personal
use on 2026-12-03. The free Developer plan supports prototyping and deployment,
but this export contains a contradictory paid-subscription notice. The
[licensing clarification](MODEL_PILOT.md#export-provenance-and-resources) records
the official sources and exact unresolved question; no upgrade is presumed
necessary. This inconsistency remains specific to the unused generated SDK;
it no longer blocks the independent raw-model integration path.

Studio target remains ESP32 240 MHz / AI-Thinker ESP32-CAM, 512 KB model RAM,
512 KB model ROM and 1000 ms. The board's unchanged configuration is 160 MHz;
Studio timing is not measured device timing. Two public datasets were audited but
neither was approved: upstream rights, independent splits, annotation semantics
and real reject examples remain unresolved. The pilot uses private originals
instead and has no organic or hazardous examples or independent test set.

A separate [pretrained smoke test](PRETRAINED_SMOKE.md) now runs original public
FOMO battery/cotton-bud weights on the host. The approved export clone is 1181130;
it does not replace this project's model or relax its metadata/label guards.
Its generated C++ export is not installed, and its two labels/latency do not meet
the full application's requirements.

The v1 pilot used a 33% internal split. Explicit validation is now restored:
8 training and 4 validation samples (two/one per class), zero test samples.
The [predeclared split](reports/model_pilot_1168582_v2_split.json) fixes absent
paper coverage. Initial continuation job 57015220 failed in Studio infrastructure.
After successful feature regeneration, job **57017254** completed: int8 accuracy
50% on the four correlated validation views, with paper recall 0/1. The raw
candidate and four validation vectors were archived and host-checked; its
confusion matrix matches Studio. It is not approved or installed, and the board
remains on v1. See [the continuation report](reports/model_pilot_1168582_balanced.json).
Upload reviewed, independently grouped local splits into their corresponding
Training, Validation or Test category, preserving object/session assignments.
The [official uploader](https://docs.edgeimpulse.com/studio/projects/data-acquisition/dataset/uploader)
documents this category control. Never relabel the pilot's correlated internal
split as an independent held-out test set.

See [dataset selection](DATASET_SELECTION.md), [audit workflow](DATASET_AUDIT.md)
and [architecture decision](MODEL_SELECTION.md).

The selected [30-label public classifier](PRETRAINED_CLASSIFIER.md) has now been
acquired and benchmarked on 2,092 source test tensors. It is separate from the
installed pilot and is not accepted for sorting. Its standard C++ export still
contains paid-subscription notices, so the raw models use independent LiteRT only.

## Taxonomy and rejection

The authoritative real-model mapping is
[`components/fsm/waste_labels.def`](../components/fsm/waste_labels.def):

| Destination | Exact labels |
|---|---|
| Recyclable | plastic_bottle, aluminum_can, cardboard, paper, glass_bottle |
| Organic | banana_peel, food_scraps |
| Hazardous/Special Waste | battery, light_bulb, electronics, aerosol_can |
| No actuation | background, unknown, multiple_items; all unmapped labels |

This is prototype routing policy, not proof of composition, contamination, contents,
municipal acceptance or safe handling. A mapped label is not evidence it has been
trained. Real metadata labels must be unique and known; classification requires
all three reject classes. Simulation's broad labels remain separate.

FOMO accepts exactly one non-padding detection with finite confidence at or above
threshold. Every multiple detection, including same-category objects, rejects.
Classification consumes the entire vector: unique known labels, finite [0,1]
scores, and sum within 0.02 of one (quantized-softmax numeric tolerance). Equal top
scores or an insufficient top-two margin reject. The winner must map to a bin and
meet threshold. Bin probabilities are not combined. Class probabilities describe
alternatives for one image, not separate objects.

The 80% confidence and 10-point margin are **provisional test settings**, not
validation-derived thresholds. `SORTER_MODEL_VALIDATED` defaults off and blocks
real-model physical arming. Missing/incompatible models fail configuration,
compilation or initialization. SDK errors, invalid output, timeout, cancellation
and stale results never choose a fallback bin. Simulation remains default.

For camera/model bring-up, the independent `inspect` command runs while disarmed
and returns to unhomed without motor actions, even for an accepted decision.
It does not bypass model metadata validation or change sorting thresholds.
See [inference-only bring-up](BRING_UP.md#inference-only-check) for status fields
and [recorded live evaluation](DEVICE_EVALUATION.md#recorded-run) for the real
pilot's device boundary: four requests completed, all rejected, including paper.
Arming remains prohibited; real execution has not established useful recognition.

## Validation and thresholds

Use object/session-separated training, explicit validation and held-out test sets
with background, unfamiliar items, hazardous confusions and multiple items.
Record dataset hashes, split counts, project/deployment version, architecture,
epochs/learning rate, augmentation, dimensions/color, quantization and target.
Export validation scores and compare coverage as confidence and top-two margin
increase. Select a useful operating point meeting documented hazardous-misrouting
and negative-frame false-actuation criteria; freeze it before test evaluation.
Report counts/sample sizes, per-class precision/recall/F1, ordinary and rejection-
aware confusion, hazardous false negatives, incorrect hazardous predictions and
known-item rejection. Zero errors in a small sample is not proof of zero risk.
If no useful operating point exists, collect data or reject the model.

Whole-image classification cannot guarantee multiple-object or unknown rejection.
Require an enforced one-item loading procedure; use sensing/detection if object
count must be verified. Studio accuracy alone cannot authorize physical control.

## Export and install

1. After dataset acceptance, train the baseline in MODEL_SELECTION.md in project
   1168582, preserving explicit validation/test splits. Visually reconcile labels
   and counts after import. The existing 12-image pilot bundle exercises the
   workflow only; it is not the deployment dataset.
2. Profile on ESP32 and export the quantized **C++ library**, with EON optimization
   if its measured profile fits. Save under ignored `build/model-artifacts/`.
3. Copy `config/model_manifest.example.json` to a release-specific manifest.
   Fill every unknown from actual evidence: archive/model SHA-256, model path,
   deployment/SDK version, resize, dimensions, channels, labels, license file,
   quantization, resource profile, validation report and thresholds.
4. Run `python tools/verify_model.py ARCHIVE MANIFEST --extract build/ei-staging-VERSION`.
   It verifies checksums, declared budgets/taxonomy and safe extraction, not license
   ownership, measured performance or SDK compatibility. Review actual licenses
   and metadata. Incomplete manifests and existing output directories are rejected.
5. Create ignored `components/edge_impulse/` from the inspected export, containing
   `edge-impulse-sdk/`, `model-parameters/`, `tflite-model/` and a component CMake
   source list using the **Espressif** port. Never compile every platform port.
   This final CMake integration needs the actual export; it is not yet verified.
   Follow the [official ESP32 guide](https://docs.edgeimpulse.com/hardware/deployments/run-cpp-espressif-esp32).
6. In `tools\idf.cmd menuconfig`, select **Waste sorter → External Edge Impulse
   image classification component** (or the independent FOMO backend). Keep motor
   hardware and model validated off. Metadata must declare project 1168582, camera
   input, 1–256 pixel dimensions, known labels, grayscale/RGB Image features and
   fit-shortest-axis resize. Do not remove checks for a mismatched export.
7. Run `npm test`, `tools\idf.cmd build size size-components` and the hardware
   regression. Compare Studio/desktop known-vector probabilities with this adapter
   on identical decoded RGB pixels before on-device tests. Fake SDK tests cannot
   substitute for a real-model build or vector test.

Commit reviewed release metadata and appropriately licensed small test vectors;
keep datasets, archives and generated SDK/model trees ignored. Never record private
download URLs. Updates repeat checksum, metadata, regression, size and camera-domain
validation. No root sdkconfig or partition change was made for this infrastructure.

## Resource accounting

Original baseline binary: 890,992 bytes. The installed raw pilot now occupies
**1,311,392 bytes** with telemetry, leaving **224,608 bytes** in the 1,536,000-byte partition.
Raw weights are **300,848 bytes**; its model component including known vector and
labels is 310,088 bytes. See [linked and measured resources](TFLITE_INTEGRATION.md#linked-and-measured-resources)
for static RAM, runtime components, reserved arena and measured pilot timing.
The public 30-label candidate is not linked into this firmware.

96×96 preprocessing uses 230,400-byte QVGA decode + 27,648-byte RGB input = **258,048
bytes of PSRAM allocations**. JPEG scratch is 3,100 bytes; concurrent preview can
allocate another 131,072 PSRAM bytes. Camera framebuffer, SDK/tensor arena, stacks
and allocator overhead are additional. Grayscale DSP does not remove the RGB
buffer. Peak memory and physical latency require export and board measurements;
catalog RAM plus static DRAM is not a measured peak.

Keep the partition table. If the real model exceeds budgets, diagnose component
sizes, then try quantization or smaller backbone/input/grayscale with accuracy
trade-offs recorded. Partition changes require a documented OTA/recovery review.
