# Model selection and architecture decision

## Selected candidate follow-up - 2026-12-03

After approval, EI 676696 impulse 1 was acquired through public clone 1181541.
The [artifact and evaluation record](PRETRAINED_CLASSIFIER.md) supersedes the
pre-download unknowns below: raw int8 weights are 88,152 bytes, local top-1 is
25.43% on 2,092 source test tensors, and the model is not accepted for sorting.
The standard C++ export still contains a paid-subscription notice and is unused.
One RGB MobileNetV1 0.25 experiment completed against the same public dataset:
54.92% int8 validation and 56.41% local test accuracy, with a 307,752-byte model.
The saved camera photos still fail paper recognition; missing reject coverage
also prevents approval. No second dataset or repeated camera collection was requested.

## Additional pretrained candidates - 2026-12-03

Read-only search after the live pilot missed paper. Three additional candidates
were inspected; no new dataset was downloaded, project cloned, model installed,
or firmware flashed. Public Studio training/configuration pages were inspected
in the signed-in browser; GitHub artifacts were checked against a pinned tree.
None is a verified drop-in replacement for all three destinations.

| Candidate / declared license | Trained model and evidence | Disposition |
| --- | --- | --- |
| [EI 676696, recyclable_waste_classification](https://studio.edgeimpulse.com/public/676696/live), BSD-3-Clause | 10,531 source images, 30 visual labels. Impulse 1: MobileNetV1 0.1, 96x96 grayscale classification, int8 validation **25.9%**, weighted precision/recall/F1 **0.30/0.26/0.24**. EON RAM-optimized estimate **121.8K flash / 60.3K RAM**, **2 ms inference** on **Raspberry Pi 5**. | Compact fine-tuning/benchmark lead only. Poor reported accuracy; Pi latency and EON memory are not raw-TFLM ESP32 results. |
| [EI 703925, WASTE](https://studio.edgeimpulse.com/public/703925/live), BSD-3-Clause | 64 source images; FOMO MobileNetV2 0.35, grayscale, 9,216 input features; labels `recyclable`, `non-recyclable`. Int8 validation non-background precision/recall/F1 **1.00/1.00/1.00**; test headline unavailable. ESP32 240 MHz EON RAM-optimized estimate **90.9K flash / 119.4K RAM**, **1,218 ms inference / 1,233 ms total**. | Integration-only detector candidate. Tiny source dataset, inadequate taxonomy and latency above 1,000 ms. Does not distinguish organic from hazardous waste. |
| [kbvinay001/mobilenetv2-waste-classifier](https://github.com/kbvinay001/mobilenetv2-waste-classifier), Apache-2.0 repository | MobileNetV2, 224x224 RGB, seven-way classification. Public Git LFS TFLite artifact **3,084,528 bytes**. Export script quantizes internals but explicitly retains **float32 input/output**. Author reports 93.43% transfer-model test accuracy and approximately 92.9% TFLite accuracy; not independently reproduced. | Downloadable weights exist, but unsuitable for this ESP32 build: about **5.88x** the 512 KiB model budget and larger than the entire 1,536,000-byte application partition. Dataset provenance is incomplete. |

### Label meanings and artifact availability

676696 has: `aerosol_cans`, `aluminum_food_cans`, `aluminum_soda_cans`,
`cardboard_boxes`, `cardboard_packaging`, `clothing`, `coffee_grounds`,
`disposable_plastic_cutlery`, `eggshells`, `food_waste`,
`glass_beverage_bottles`, `glass_cosmetic_containers`, `glass_food_jars`,
`magazines`, `newspaper`, `office_paper`, `paper_cups`, `plastic_cup_lids`,
`plastic_detergent_bottles`, `plastic_food_containers`, `plastic_shopping_bags`,
`plastic_soda_bottles`, `plastic_straws`, `plastic_trash_bags`,
`plastic_water_bottles`, `shoes`, `steel_food_cans`, `styrofoam_cups`,
`styrofoam_food_containers`, `tea_bags`. These are visual object/material labels,
not disposal guarantees. There are no explicit empty/unknown/multiple-item
classes, batteries, electronics or light bulbs. In particular, `paper_cups` is
not permission to route a coated paper cup to paper recycling.

Its existing impulse 2 uses MobileNetV2 0.35, 96x96 RGB, an eight-neuron head
and dropout 0.1. Int8 validation is **34.7%** (weighted F1 **0.34**), with
**589.4K flash / 232.9K RAM**, 5 ms inference on Pi 5. Int8 class precision/recall/F1
includes office paper **0.23/0.14/0.18**, paper cups **0.15/0.14/0.14**, food waste
**0.47/0.70/0.56**, aerosol cans **0.15/0.35/0.21**. It exceeds the flash budget
and does not establish safe paper/hazardous recognition. Source details:
[impulse 1](https://studio.edgeimpulse.com/public/676696/live/impulse/1/learning/keras-transfer-image/9),
[impulse 2](https://studio.edgeimpulse.com/public/676696/live/impulse/2/learning/keras-transfer-image/13).

703925's [learning page](https://studio.edgeimpulse.com/public/703925/live/impulse/1/learning/keras-object-detection/3)
shows 60 cycles, learning rate 0.01 and augmentation. Adjacent source sample
names contain close timestamps; independence of its splits has not been audited.
Its perfect validation figure must not be treated as field accuracy.

Both public EI projects advertise cloning for deployment; the inspected public
pages expose no raw weight download. Export bytes, hashes, operator versions,
tensor arenas, raw-TFLM latency, resize metadata and target compatibility remain
unverified. Project BSD licenses do not override separate generated SDK notices.
No new clone was created: the user's existing exception permits only 337762's
clone 1181130. A source clone for either new candidate needs that scope extended.

The GitHub candidate is pinned to
`6501296f1a08ef3edd3be1ca3c4581640ec1c2c3`.
Its [artifact pointer](https://github.com/kbvinay001/mobilenetv2-waste-classifier/blob/6501296f1a08ef3edd3be1ca3c4581640ec1c2c3/models/garbagesort_int8.tflite)
declares SHA-256 `fad3e36324423242a0221f980b5efbcdaa188bcb05ded6a316806ffb5c87ee04`;
this is the publisher's LFS digest, **not a locally verified binary checksum**.
Labels are Battery, Cardboard, Clothes, Glass, Metal, Paper, Plastic; there is no
organic or explicit rejection class. The
[license](https://github.com/kbvinay001/mobilenetv2-waste-classifier/blob/6501296f1a08ef3edd3be1ca3c4581640ec1c2c3/LICENSE)
is Apache-2.0, but the README only describes its dataset as collected from public
repositories, without enough source/license provenance to approve reuse for this
project. MCU operators, arena and ESP32 latency remain unknown; no binary was
downloaded because its size already rules out direct integration. Raw TFLite
conversion/import is plausible but not tested; float I/O also fails our current
int8 pilot adapter's contract.

### Decision after this bounded search

The newly found 676696 impulse 1 is the smallest relevant classification lead,
but its 25.9% validation result does not justify replacing the installed pilot.
The previously reviewed ten-class 676802 has stronger reported accuracy but
exceeds the model flash budget; it remains a possible optimization starting
point, not a verified ready-to-flash artifact. The already acquired 337762 model
remains the only compact pretrained waste artifact executed locally, limited
to battery/cotton-bud detection. None proves the complete sorter is ready.

Prioritize artifact acquisition, license/metadata checks and a host benchmark
before any further firmware change. Reusing a compact classifier can avoid
starting from random weights, but weak source metrics still require adaptation
and independent evaluation. Do not restart the same 12-image training loop,
loosen rejection thresholds, silently expand partitions or enable motors.

Additional quick screens were excluded before shortlisting:
[YOLO-TrashDet-Pruned](https://huggingface.co/alexNova/YOLO-TrashDet-Pruned/tree/main/TFLite%20Format)
declares AGPL-3.0 and its smallest listed int8 TFLite is 2.8 MB;
[SSHAOCC/GarbageClassifier](https://github.com/SSHAOCC/GarbageClassifier) has
9,518,668-byte TFLite artifacts and no verified license file;
[LinardFernandes' recycling system](https://github.com/LinardFernandes/Computer-Vision-Guided-Robotic-Recycling-System)
provides Arduino sketches but no tracked trained weights or formal license.
These were not downloaded, executed or adopted.

## Pretrained export and execution - 2026-12-02

The user subsequently approved a source clone for export/testing. Clone **1181130**
now exists; main project 1168582 is retained. Acquired original Apache-2.0 TFLite
weights (56,616 bytes) and executed all 38 source test tensors using independent
LiteRT reference CPU kernels. Fresh Studio int8 test headline: 89.47%. ESP32
240 MHz EON estimate: **1,499 ms**, above the 1000 ms target; 239.5K RAM / 78.2K flash.
No camera-domain performance or MCU execution was demonstrated.

Generated C++ deployment v3 contains a separate active paid-subscription notice;
it was inspected but not compiled. The host test uses the original public model
and no generated EI SDK. This is a two-label smoke test, not the application
model. See [artifact hashes, licensing, metrics and reproduction](PRETRAINED_SMOKE.md).
The earlier no-clone/no-export notes below describe the preceding investigation.

## Faster pretrained demo investigation - 2026-12-02

At the user's renewed request to prioritize an already-trained artifact, inspected
one additional compact candidate directly in signed-in Studio, replacing the
unusable hosted Roboflow model as the active export lead:
[GARBAGE, public project 337762](https://studio.edgeimpulse.com/public/337762/live).
It declares Apache-2.0, FOMO MobileNetV2 0.35, 96x96 **RGB**, fit-shortest-axis,
and labels **battery** and **cotton bud**. Training settings show 60 cycles,
learning rate 0.001 and augmentation; there are 184 source samples. No new dataset
audit or download was performed.

The quantized int8 EON profile reports **78.2K flash**, **239.5K peak RAM**, and
**957 ms total** (7 ms preprocessing + 950 ms inference) for **Cortex-M4F 80 MHz**.
These are source-project estimates, not ESP32 measurements or a complete firmware
link result. Int8 validation F1 is reported as 100%; the visible 89.47% test figure
belongs to float32. Int8 held-out metrics, class-wise errors and unknown-object
behavior have not been verified. Full operator/export compatibility and artifact
checksum remain unknown until an actual export is available.

Disposition: **potential integration-only smoke test**, not the final waste model.
It lacks recyclable/organic coverage and cannot validate the three destinations.
Cotton bud is not an existing routing label. Preserve unmapped-label rejection,
project/model metadata checks and disabled physical actuation; do not relabel
cotton buds as a supported waste class or fabricate rejection outputs to compile.
Classification remains the planned full-application baseline unless new evidence
supports replacing it.

The public [C++ deployment page](https://studio.edgeimpulse.com/public/337762/live/impulse/1/deployment)
requires cloning the project and exposes no direct export download. No clone was
created because the user explicitly restricted work to project 1168582. A temporary
source clone for export requires an explicit exception; any later import/export
and ESP32 profile must be verified before claiming an integration result.

A separate repository screen of
[Adarshbijesh/Waste-classification-using-cnn](https://github.com/Adarshbijesh/Waste-classification-using-cnn)
at `452dfd29a1f956ad23bab3198c4d6192fadba6b1` found no declared license or tracked
TFLite/Keras/H5 artifact. Its TinyML inference instructions alone are not reusable
licensed weights, so it was not added to the shortlist.

## Search refresh - 2026-12-02

Recommendation remains **Edge Impulse's pretrained MobileNetV1 96x96 0.25** as
the transfer-learning starting point, not an already validated waste classifier.
The [current official catalog](https://docs.edgeimpulse.com/studio/projects/learning-blocks/blocks/transfer-learning-images)
lists ImageNet pretraining, grayscale/RGB support, approximately 105.9K RAM and
301.6K ROM. These are catalog estimates; the classification head, generated
runtime, camera buffers and actual ESP32 build must be profiled together. The
board currently runs at 160 MHz, unlike Studio's earlier 240 MHz target.
The 0.1 variant (53.2K RAM / 101K ROM in the catalog) is the one smaller fallback
if the baseline demonstrates a resource limitation; it is not another planned
experiment without evidence. Verify the exact supplied weight/export license
before adopting an artifact; the catalog does not establish its license or hash.

The existing three waste-model candidates below were rechecked without adding
another dataset audit or cloning a second EI project:

- WasteNet's public Git tree at `8d793623ee43af5d4fd98b057163921e7060b693`
  confirms `tflite/model.tflite` is **20,675,188 bytes** (19.72 MiB), over 39 times
  the 512 KiB model limit. The pinned [license](https://github.com/KrisnaSantosa15/wastenet-garbage-classifier/blob/8d793623ee43af5d4fd98b057163921e7060b693/LICENSE)
  is MIT; its [training script](https://github.com/KrisnaSantosa15/wastenet-garbage-classifier/blob/8d793623ee43af5d4fd98b057163921e7060b693/garbage-classification.py)
  and [labels](https://github.com/KrisnaSantosa15/wastenet-garbage-classifier/blob/8d793623ee43af5d4fd98b057163921e7060b693/tflite/labels.txt)
  are available. The broad biological/plastic/metal/trash meanings and absent
  reject labels do not satisfy our visual taxonomy. No binary download is needed
  to establish this size failure; microcontroller operators remain unverified.
- EI 676802's public dashboard still reports BSD-3-Clause, ten classes, 82.5%
  float32 validation / 75.9% float32 test accuracy, and **Raspberry Pi 5** as target.
  The earlier detailed int8 profile below was observed on 2026-11-19; its
  deployment/learning subpages could not be refreshed through the web reader.
  Do not relabel those figures as current ESP32 measurements or an acquired export.
- The Roboflow page still identifies a 52-label, multi-label classifier and
  advertises a serverless prediction API. CC-BY-4.0 is stated for the dataset;
  separately licensed downloadable MCU weights remain unverified. Hosted access
  is not an ESP32 model artifact.

A bounded search also screened out obvious mismatches before shortlisting:
[1akin1/waste-classifier](https://github.com/1akin1/waste-classifier) explicitly
reserves all rights, and [ESP32-CAM + STM32 waste classification](https://github.com/Dhouhaga/Edge-Waste-Classifier_ESP32-CAM_STM32_X-CUBE-AI)
reports an approximately 630 KB model running on the STM32, with ESP32 used for
capture. Neither displaces the three reviewed candidates. No weights were
downloaded, used, imported or trained in this refresh.

Fresh `/capture` images are now user-confirmed. The next training milestone is to
collect and review original plate images including rejection classes, then train the recommended
backbone in existing project 1168582. Reusing pretrained features still requires
our labeled examples and a held-out test set. Adaptation alone does not make an
oversized network small or demonstrate reliable rejection. Physical actuation
remains disabled until model and mechanism validation.

## Original bounded review - 2026-11-19

2026-11-19: bounded review of three reusable candidates. **None selected for
deployment or used as a smoke-test model.** Public model descriptions and
repository files are evidence of availability, not independently reproduced scores.

| Candidate | Artifact, license and input/output | Resources / compatibility / disposition |
|---|---|---|
| [KrisnaSantosa15 / WasteNet](https://github.com/KrisnaSantosa15/wastenet-garbage-classifier) | MIT LICENSE present; downloadable `tflite/model.tflite`, SavedModel and Keras files. MobileNetV2-based, 224×224 RGB, 12-way classification: battery, biological, brown/green/white-glass, cardboard, clothes, metal, paper, plastic, shoes, trash. Conversion source enables TFLite builtins without integer quantization. | TFLite file **20,675,188 bytes**, far above 512 KiB. Tensor arena/ESP32 latency unknown; TFLite builtins do not prove Micro compatibility. EI supports import formats, but this artifact is unsuitable as the final MCU model; possible transfer-learning reference only after upstream data-license review. Not downloaded. |
| [Junfeng Zou / recyclable_waste_classification4, EI 676802](https://studio.edgeimpulse.com/public/676802/live) | Public project declares BSD-3-Clause; grayscale 96x96 MobileNetV2 0.35, 10-class classifier, 32-unit head with 0.1 dropout. Source reports 13 epochs, LR 0.0005, augmentation. Labels shown include battery, biological, cardboard, clothes and glass; complete meanings and upstream dataset rights remain unverified. Public cloning is offered, but no second project or weight download was created. | Directly inspected int8 result: validation 81.6%, loss 0.82, weighted precision 0.82 / recall 0.82 / F1 0.81. EON RAM-optimized **Raspberry Pi 5** profile: 214.6K RAM, **619.9K flash**, 5 ms. Not ESP32 measurements; above the 512 KB flash budget even quantized. MCU operators/export and complete reject coverage unverified. Not selected; reported float32 82.5% validation / 75.9% test do not establish int8 test accuracy. |
| [Waste segregation / waste-classification-e2jvj/1](https://universe.roboflow.com/waste-segregation-cxcrv/waste-classification-e2jvj) | Dataset declares CC BY 4.0; Roboflow 2.0 **multi-label** classifier, 52 mixed labels including `_multiple` variants. Hosted prediction API is advertised. Separate model-weight license and downloadable MCU weights unverified. | Architecture/input/color/quantization/ROM/arena/MCU ops/ESP32 latency unavailable. Cloud API is not an embedded artifact. Multi-label output violates the planned softmax contract. Unsuitable for direct integration. |

No candidate meets verified licensing, downloadable MCU weights, complete visual
taxonomy and resource requirements together. Missing evidence is not estimated
as zero. No ONNX/SavedModel or FOMO waste artifact with sufficient verified
metadata displaced these candidates in this bounded screen. No training ran.

## Decision record

Select **compact image classification as the next baseline experiment**, subject
to dataset audit and measured results. Assume a single centered item on a fixed
plate, fixed camera, manual trigger, stable lighting, and an enforced single-item
loading procedure. Neither location nor count is needed to choose a bin.

Classification can use reviewed whole-image labels, with lower output/firmware
complexity. FOMO would require reliable boxes and learns centroids useful for
counting/location; it remains supported if that physical assumption changes.
FOMO can separate background spatially, whereas classification needs explicit
reject examples and cannot guarantee detection of multiple or unfamiliar items.
Do not claim the classifier is an object-count safety sensor.

Begin with 96×96 grayscale, Image processing, MobileNetV1 0.25 transfer learning,
integer quantization, fit-shortest-axis resize, and class probabilities.
The [official model catalog](https://docs.edgeimpulse.com/studio/projects/learning-blocks/blocks/transfer-learning-images)
lists approximately 105.9K RAM / 301.6K ROM for this backbone, supporting a
plausible starting point under the 512 KiB limits. These are catalog figures,
**not this project's model profile**; latency is unknown. Grayscale is provisional:
compare RGB only if inspected images/confusions demonstrate a color requirement.

No accuracy advantage over FOMO has been measured. FOMO is deferred because
location/count are unnecessary and the battery annotations mark chemistry text,
not full objects. Garbage annotations also separate bottle caps and jar lids from
containers. Neither provides reliable whole-item counting without reannotation.
No comparative speed or memory advantage has been measured. Train a FOMO baseline only if those requirements
become material; preserve its independent compile-time checks. After a measured
baseline limitation, allow one smaller configuration (for example MobileNetV1
0.1), documenting per-class accuracy loss and resource changes. No broad tuning
or reinforcement learning.
