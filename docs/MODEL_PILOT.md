# Camera classification workflow experiment - 2026-12-02

**2026-12-03 continuation:** [raw TensorFlow Lite integration](TFLITE_INTEGRATION.md)
uses the separately downloaded v1 model with an independent Apache-2.0 runtime.
The generated SDK below stays unused. Host vectors and preprocessing comparison
now pass; the ESP32 model build fits. After worker failure 57015220, feature
regeneration succeeded and continuation job **57017254** completed on the balanced
8-training/4-validation split. This local experiment 2 is archived, not installed
or assigned a new Studio deployment version. The board remains on v1.

The continuation used the same 96x96 grayscale MobileNetV1 0.25 configuration,
20 configured epochs, learning rate 0.0005, CPU, batch 32, dropout 0.1 and no
augmentation. Int8 accuracy is **50%**, loss **1.1908144**; float32 accuracy is
**25%**. These are four correlated views of the same objects, with no test set.

| Int8 class | Precision | Recall | F1 | Validation support |
|---|---:|---:|---:|---:|
| background | 0 | 0 | 0 | 1 |
| multiple_items | 0.3333 | 1 | 0.5 | 1 |
| paper | 0 | 0 | 0 | 1 |
| unknown | 1 | 1 | 1 | 1 |

Background and paper were classified as multiple_items; the other two samples
matched their labels. This result cannot establish reliable paper recognition,
general unknown rejection or hazardous recall. Thresholds remain provisional.
Four downloaded validation vectors run in host LiteRT reference kernels and
reproduce the int8 confusion matrix. The raw model is 300,848 bytes; input
quantization scale is 0.0022527643013745546, zero point -128. Its limited bright
range remains a consequence of the small, dim calibration dataset. The Studio
display still reports 350.3K flash, 101.8K RAM and 984 ms at 240 MHz; no fresh
profiling job or actual-device execution of this candidate was verified.

[The machine-readable continuation report](reports/model_pilot_1168582_balanced.json)
pins source, split, configuration, raw model/metrics/vector checksums and results.
Artifacts stay in ignored `build/model-artifacts/ei1168582-pilot2-job57017254`.
Use Dashboard's raw int8 and validation-vector downloads to reproduce this
candidate; do not overwrite the installed v1 manifest or component. No restricted
SDK is used and no public redistribution license for the private model is asserted.
Further training needs representative, independently grouped images; another
hyperparameter run on these same 12 photos is not justified.

The remaining sections preserve the original v1 experiment and its historical
verification boundary; current device evidence is in [project status](PROJECT_STATUS.md).

This experiment completed import, preprocessing, training and C++ export using
the existing camera photos. It is not the completed three-destination waste
classifier and cannot establish deployment thresholds or enable physical motion.
The user requested moving past repeated framing checks; no further setup batch
is required for this experiment.

## Data and reproducibility

Private Edge Impulse project [1168582](https://studio.edgeimpulse.com/studio/1168582),
impulse 1. Imported 12 original 320x240 session01 JPEGs: three each `background`,
`paper`, `unknown` (paper cup), and `multiple_items` (paper plus cup).
These are user-directed original captures; no public redistribution license has
been assigned. Images are not in Git. The SHA-256 capture-manifest snapshot is
`7de3a342b3f152638f99f12566e141e895b1d3607e5cd4b68f468a882a869f96`.
See [integrity and visual findings](CAMERA_PILOT_REVIEW.md).

Prepare a fresh ignored output directory:

```bat
.venv\Scripts\python tools\data\prepare_pilot.py captures --session session01 --output build\edge-impulse-pilot-session01
```

The tool validates source checksums and JPEG decoding, copies original bytes,
and emits `info.labels` plus `pilot-manifest.json`. It refuses an existing output,
output inside captures, and any non-training source split. It never changes review
flags or converts a held-out sample into training data. Upload only the 12 JPEGs
and `info.labels` through Data acquisition > Add data > Upload data.
Do not upload `pilot-manifest.json` as a sample or reupload the same batch.

The [supported annotation format](https://docs.edgeimpulse.com/tools/specifications/data-annotation/ei-labels)
preserves exact labels, source checksum, session/object IDs, original review flag,
`purpose=pipeline_pilot_only`, and `deployment_accepted=false` in Studio.
Import was verified: Training 12, Validation 0, Test 0; labels matched and one
representative image per class rendered correctly. Visual uncertainty in several
paper/multiple-item samples remains recorded; uploading does not resolve it.

## Baseline configuration

- 96x96 image classification, fit shortest axis, grayscale Image processing block.
- Transfer Learning (Images): MobileNetV1 96x96 0.25, no final dense layer,
  dropout 0.1, four-class probability output.
- 20 cycles, learning rate 0.0005, CPU, default batch size, augmentation off,
  learned optimizer off, auto class weighting off, int8 profiling enabled.
- All 12 source records remain in Training. Test remains empty.

First job **57011685** failed before training because explicit validation was
enabled but had zero samples. For this workflow experiment only, disabled the
empty explicit validation category and selected a **33% internal validation split**.
This contains views of the same physical objects/session and is not independent
evaluation. It must not be used to choose thresholds, claim real-world accuracy,
or select the final application model. No held-out data was moved or fabricated.
Restore explicit grouped validation when a deployment dataset exists.

The corrected job completed. Impulse 1 / learning block 3 was exported as
**deployment version 1**, quantized int8, standard TensorFlow Lite C++ library.
No second architecture or optimization run was justified by these 12 views.

Classification fits the one-centered-item mechanism and the available image
labels; location/counting is unnecessary. FOMO would require genuine object
annotations and more integration complexity. A learned `multiple_items` class
does not guarantee object counting. See [architecture decision](MODEL_SELECTION.md).
This pilot uses transfer learning from Studio's MobileNetV1 backbone; it does
not reuse the separate public battery/cotton-bud detector as a waste classifier.

## Results: workflow success, application model rejected

Studio's internal validation contains **four correlated images**, with no paper
examples. Quantized accuracy is **25%**, loss 1.09845, weighted precision 0.0625,
recall 0.25 and F1 0.10. These are internal workflow metrics, not independent test
or real-world accuracy. Every int8 validation image was predicted `multiple_items`.

| Label | Validation support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| background | 1 | 0 | 0 | 0 |
| multiple_items | 1 | 0.25 | 1 | 0.40 |
| paper | 0 | Not evaluable | Not evaluable | Not evaluable |
| unknown (cup) | 2 | 0 | 0 | 0 |

Confusion matrix, rows=true and columns=predicted, label order
`background, multiple_items, paper, unknown`:

```text
0 1 0 0
0 1 0 0
0 0 0 0
0 2 0 0
```

Float32 also scored 25%, with weighted F1 0.3333. Quantization changed confusion
behavior (float32 recognized one unknown cup; int8 recognized none), although
overall accuracy stayed equal. Four correlated images cannot quantify the
general accuracy consequence. There is no evidence for hazardous recall, paper
recall, generalized unknown rejection or an empty-frame false-actuation rate.
Do not tune thresholds or keep retraining against this same tiny split.

## Export, provenance and resources

[Machine-readable evidence](reports/model_pilot_1168582_v1.json) records artifact
checksums, shapes, quantization, operators, configuration and validation metrics.
Local data/model files remain ignored in `build/model-artifacts/ei1168582-pilot1/`.
The C++ ZIP remains in Downloads as
`esp32-waste-sorter-fomo-cpp-mcu-v1-impulse-#1.zip`; the project name is historical.

- Raw int8 TFLite: **300,848 bytes**, SHA-256
  `45ae5ffcdab4321eb740c917bd1256adf53bcdab55dce95c25b18e0517e051ed`.
- C++ ZIP: **6,278,004 bytes**, SHA-256
  `e05a5067e0f659264f61cfca821f267bcc729c8d346d2fec64d46d9d182fbc31`.
- Metadata: grayscale `[1,96,96,1]` int8 input, `[1,4]` int8 output,
  fit-shortest-axis resize, labels in the order above, classification output.
- Generated tensor-arena estimate: **103,897 bytes**. This is not measured RAM.
- Studio TensorFlow Lite profile: **350.3K flash**, **101.8K peak RAM**,
  **984 ms model + 15 ms Image processing = about 999 ms**, at configured ESP32
  **240 MHz**. Display units are retained as shown. These are estimates, not a
  linked firmware result or a device measurement. The existing board runs at
  **160 MHz**, so meeting its 1000 ms target has not been demonstrated.
- Existing 96x96 firmware preprocessing allocates 258,048 bytes in PSRAM
  (230,400 QVGA RGB decode + 27,648 RGB model-input buffer). Together with the
  arena, this is a **361,945-byte subtotal**, excluding SDK, camera, tasks,
  allocator and other buffers; actual peak and heap placement remain unmeasured.
- Firmware remains the previously verified **892,368-byte mock build**, with
  **643,632 bytes (41.9%)** of its 1,536,000-byte app partition free; IRAM 93,635
  and static DRAM 51,043 bytes. Model firmware size/static RAM are pending.

**Licensing clarification, 2026-12-03:** the user confirms a free account and
personal, non-commercial use. The current [Developer plan](https://www.edgeimpulse.com/pricing)
is free and includes development, testing, training, demonstrations and prototyping.
The [official FAQ](https://www.edgeimpulse.com/faqs) also describes deployment to
up to 1000 devices. [Developer terms](https://www.edgeimpulse.com/legal/terms-of-service)
section 3.2 grants use of available offerings, including SDK assets, subject to
the plan's terms and limits. A paid plan is not generally required for this
personal prototype; the previous wording overstated the payment requirement.

However, this ZIP's `model-parameters/model_metadata.h`, `model_variables.h` and
generated model source contain an explicit paid-subscription notice. The header
also references the older Community/Professional plan names and the current
terms URL. Standard TensorFlow Lite export retains the same notice. This is a
documented inconsistency, not proof that the user must upgrade or that the notice
can be discarded. No authoritative resolution for this exact notice was found.
Preserve notices and keep the generated export out of Git while seeking vendor
clarification for local personal use. Do not assume public redistribution rights.

Minimal question for the [Edge Impulse forum](https://forum.edgeimpulse.com/):
"On the free Developer plan, may I use my generated C++ library locally on one
ESP32 for a personal prototype? Its model_metadata.h says an active paid
subscription is required, but your pricing and FAQ permit free prototyping and
deployment. Which applies, and is there a corrected export?"
No message has been sent on the user's behalf. Do not purchase an upgrade merely
to resolve contradictory boilerplate. Firmware integration of this export stays
pending that clarification, independently of the model's poor validation result.
No separately declared SDK version was recorded; the archive checksum pins the
exact generated SDK snapshot. No generated sources are committed.

Re-export through Studio Deployment > C++ library > TensorFlow Lite, or download
deployment v1 from its history. Compare its SHA-256 with the report before use;
a changed export needs a new record, not an edited checksum silently accepting it.
The raw model and training tensors were inspected for shape/type/metadata only;
no local forward inference, model firmware build or board inference was run.

## Deployment boundary

Only `paper` has a bin mapping in this experiment. Background, unknown cup and
multiple items reject. Organic and hazardous examples are absent. Existing
confidence/margin settings remain provisional; all real-model actuation gates
stay disabled. Camera movement is expected in this exploratory batch; a final
mechanism still needs evaluation in its actual mounting and lighting conditions.

The generated SDK notice still needs clarification if that SDK is ever needed.
The independent raw-model path now completes host verification and firmware
integration without using it. Poor validation remains a separate blocker for
sorting, regardless of subscription status. See the continuation link above.

The next device step requires a licensed, metadata-compatible exported model,
host known-vector verification, and a successful ESP-IDF model build/resource
check. Until then use the existing mock firmware. No new flashing, model latency,
RAM measurement, or physical motor result is claimed by this experiment.

For later device bring-up: keep VMOT disconnected, motors simulated and
`SORTER_MODEL_VALIDATED` disabled; first verify the licensed artifact and build
using [the existing import workflow](AI_MODEL.md). Flash only that verified
inference-only configuration to the identified serial device. Observe model
identity, initialization, memory and a single bounded inference with no arm/sort
command. Check cancellation/rejection before collecting held-out device results.
The present experiment does not authorize enabling physical sorting.

## Local verification

The preparation tool has three focused tests for byte/label/review preservation,
held-out split protection, corruption and output-path rejection. All **47 Python
tests** and the native/metadata/model-tool suite (`npm test`) pass. No firmware,
sdkconfig, partition, motor policy or dependency changed, so this host/data/docs
milestone does not require another ESP-IDF or hardware-profile build. Previous
successful firmware checks remain historical, not fresh model-build evidence.
