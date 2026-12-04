# Project status

## Private three-category baseline trained - 2026-12-04

The clarified personal/noncommercial scope supersedes the earlier requirement
for individual permission manifests. The MIT-declared GD subset of MWCD v1
(CC BY 4.0 curator attribution retained) supports a private baseline. See the
[reassessment, fixed splits and experiment](PRIVATE_RESEARCH_MODEL.md).

630 GD candidates reviewed; 243 images automatically imported into private
project 1168582: 146 training, 49 validation, 48 test. There are 60 examples per
waste class and 63 unknown/reject examples, including three existing training-only
camera backgrounds. Related views/hash clusters stay together. Old 12 entries
are disabled, preserved. Impulse 2 / job 57098066 trained one RGB MobileNetV1 0.25
baseline. Int8 validation accuracy 59.18%, float32 67.35%; independent LiteRT
validation results match Studio. Held-out int8 top-1 is 52.08% (48 images),
battery recall 5/12. Frozen validation thresholds allow 13 wrong test bin
assignments: deployment rejected. Motor actuation remains prohibited; no
firmware, partition, installed-model change or flash.

Six new focused tests, the existing `npm.cmd test` regression and full offline
243-image preparation replay passed. The private raw int8 model is 300,992 bytes;
Studio TFLite estimates 970 ms / 123.4K RAM / 350.5K flash at 240 MHz. These are
not compiled sorter size or measured board resources. Next: improve category
and reject coverage within the accepted source; do not tune on the observed test.

## New dataset candidates: hazardous provenance unresolved - 2026-12-04

Reviewed the three newly requested sources in order, starting from `dbb19c7`.
Downloaded only ZIP metadata and 48 sample images through public byte ranges;
no complete archive or previously rejected Roboflow dataset was downloaded.
Mayank's 770-image archive contains stock-watermarked and mismatched scene/graphic
samples with unresolved source grants. Mendeley's organic/recyclable v1 derives
from web-scraped imagery and lacks hazardous coverage. MWCD's 1,727 battery files
all come from `garbage_12` or `gd`; source declarations do not identify which
images have the necessary upstream permission. Its size/CRC32 scan also flags
2,463 possible duplicate groups, not verified object or leakage counts.

See [ordered decisions and next evidence](DATASET_SELECTION.md) and
[sample hashes/counts](reports/new_sources_20261204.json). No new training images
accepted, Studio import, experiment, firmware edit, SDK change or flash. Motor
actuation remains prohibited. The existing pilot and 1,536,000-byte application
partition are unchanged; previous measurements below are not a new-model result.

Next evidence: a curator manifest of original/permission-cleared battery filenames,
license, exact source version and object/session groups; then audit eligible
other-category and rejection coverage. No manual user photos requested. Review
record validation and `git diff --check` are sufficient for this documentation-only
milestone; no repeated ESP-IDF build or hardware test is needed.

## Previous three-category screen: data acceptance blocked - 2026-12-04

Reused both completed Roboflow audits and the Edge Impulse model evaluations.
Checked the newly requested sources and official TACO annotation metadata;
no image archive or previous audit was downloaded/repeated. TrashNet lacks
organic/special classes; TACO has only 8 food, 2 battery and 10 aerosol annotations;
the relevant eight-class Roboflow source still has no verifiable image license in
its inspected pages/export flow. Independent object splits remain unresolved.
See [bounded source decisions](DATASET_SELECTION.md) and
[metadata counts](reports/three_category_screen_20261204.json).

Accepted training images: **0 in each requested category**. Per the user's stop
condition, no new training, deployment, firmware changes or continuous mode.
The existing measured pilot remains disarmed. Next input: documented image rights
and provenance for the eight-class source, or an alternative source that can pass
the existing review/split checks. No further hardware test is needed at this point.

## Live prediction and memory recorded - 2026-12-04

The single live paper check completed on unchanged firmware `7a57e22`. Prediction
was **multiple_items**, confidence **0.710938**, with no tied top score. Firmware
rejected it (`unknown_label`, bin `none`) and returned to unhomed without a fault.
This verifies camera-to-model execution and guarded rejection; it failed the
operator-labelled paper recognition check. There is no paired saved-image audit
or accuracy claim. Arming remains prohibited and motors simulated.

Measured Invoke: **924 ms**; adapter inference: **953 ms**; capture/resize:
**248 ms**; pipeline subtotal: **1,201 ms**, excluding phone/network response.
Arena used/reserved: **98,636 / 196,608 bytes**. After Invoke, free internal RAM:
**131,831 bytes**, largest block **47,104**, lifetime minimum free **122,083**;
free PSRAM **3,717,292 bytes**. These are snapshots, not isolated peak usage.

[Live report](reports/live_telemetry_20261204.json) retains the observed values
and provenance. The reduced integration proof of concept is complete; no new
dataset, training, firmware change or repeat capture is needed for this milestone.
Model recognition quality remains unresolved. Keep actuation disabled.

## Reduced proof-of-concept scope: device telemetry - 2026-12-03

Resumed with the existing 12-image, four-class raw model and Apache-2.0
Espressif TFLite Micro runtime. No dataset download, training, model replacement,
threshold or motor change. Added USB prediction/confidence and memory telemetry;
the logger associates live values with the existing guarded inference cycle.

Flashed COM3 with verified write hashes. Automatic on-device known-input test:
saved **paper** tensor predicted **multiple_items**, confidence **0.410156**,
Invoke **992 ms** at 160 MHz. Arena used/reserved: **98,636 / 196,608 bytes**.
After application startup, free internal RAM was **128,007 bytes** and free
PSRAM **3,717,292 bytes**. These are measured snapshots, not isolated peak memory
or an accuracy estimate. Startup confirmed camera ready, unhomed, disarmed,
unreferenced and simulated motors. No motor command was issued.

Firmware is **1,311,392 bytes** (+592), leaving **224,608 bytes** of the unchanged
partition. Original sdkconfig and model checksum are unchanged. Targeted
controller/arming, classification and pixel tests passed; 12 USB-observer tests
and the incremental real-model build passed. No broad regression/retraining loop
was run under the user's reduced scope.

[Measured report](reports/tflite_telemetry_20261203.json) distinguishes the saved
input from a fresh camera result. Next physical step is one paper scene through
`tools\evaluate-device.cmd --scene paper`; it records actual camera prediction,
confidence, Invoke time, pipeline time and memory while disarmed.

## RGB classifier training and camera-photo diagnostic complete - 2026-12-03

The single bounded follow-up in public evaluation project **1181541**, impulse
**3**, training job **57023730**, completed 20 initial and 10 automatic fine-tuning
epochs. RGB MobileNetV1 0.25 achieved **54.92% int8 validation**, **56.79% Studio
test**, and **56.41% local reference test** accuracy. All 2,092 test tensors ran
for both int8 and float32. Float32 reproduces Studio's full confusion matrix;
int8 parity remains unresolved and is not claimed. The 307,752-byte int8 export
fits the raw model budget; the standard ESP32 240 MHz profile is 123.4K RAM,
357.1K flash and 972 ms including DSP. These are estimates, not board measurements.

The 12 already-saved camera photos were checked locally using actual firmware
center-crop code, without another collection request or public upload. All were
below the source 0.6 confidence setting; all three paper views missed office
paper. Missing reject/hazardous coverage and this camera-domain mismatch block
sorting approval. No threshold was relaxed, new adapter installed or board
flashed. The installed four-label pilot, sdkconfig, partition table and physical
arming prohibition remain unchanged. C++ deployment v3 again contains paid
notices; separately downloaded raw weights use the independent host runtime.

[Evaluation record](PRETRAINED_CLASSIFIER.md#rgb-experiment-result-and-stopping-condition),
[RGB hashes/contract](../config/classifier_1181541_rgb.json), and
[all per-class metrics](reports/classifier_1181541_rgb.json) preserve the completed
work. A representative camera-domain dataset and rejection evaluation are needed
before another deployment candidate; no repetitive tiny capture/training loop
or broad tuning sweep is planned.

Verification: all 13 native targets and associated metadata/artifact checks pass;
all **65 Python tests** pass in a fresh external temporary directory. One full
run first hit the pre-existing intermittent Windows `WinError 5` during atomic
replacement of a temporary capture CSV. The isolated test and fresh-directory
full suite pass; its underlying Windows cause is unresolved, and capture code
was not changed. Both model variants for both experiments pass pinned host
output checks. `tools\idf.cmd build size`, `tools\verify-hardware.cmd`, and
`tools\idf-tflite.cmd build size` / `size-components` pass. Firmware source and
root sdkconfig are unchanged; these are compile checks, not new hardware tests.

## Selected classifier acquired and benchmarked - 2026-12-03

Following approval, public source EI 676696 was cloned to public evaluation
project **1181541**. The free account has no private slots; only the already-public
source data/model were copied. Private project 1168582 and camera photos remain
separate. Impulse 1 is 96x96 grayscale MobileNetV1 0.1 with 30 labels. Its raw
int8 model is 88,152 bytes, under the source project's declared BSD-3-Clause
license. Standard TensorFlow Lite C++ export v2 still contains paid-subscription
notices in generated headers; it is retained unused with notices intact.

All 2,092 source test tensors ran locally through independent LiteRT reference
kernels. Float32 top-1 is 34.56% and matches Studio's confusion matrix exactly;
int8 top-1 is 25.43% versus Studio's 25.48%, so exact int8 parity is not claimed.
The source threshold 0.6 is a benchmark setting, not an approved actuation
threshold. There are no empty/unknown/multiple-item classes, and several special
waste types are absent. This model is not accepted for sorting or installed.

Baseline: 13 native targets and associated checks, all 58 existing Python tests,
and incremental `tools\idf-tflite.cmd build size` passed. Installed pilot binary
remains 1,310,800 bytes with 225,200 bytes of application-partition headroom.
Root sdkconfig, partitions, arming prohibition and board firmware are unchanged.
One separate optimization experiment (impulse 3, 96 RGB MobileNetV1 0.25) uses
the existing public data. RGB feature job 57023487 and training job 57023730
completed; the results and stopping condition are recorded above.
No fresh image-collection loop, hardware test or flash was performed.

## Additional pretrained candidates inspected - 2026-12-03

Completed the requested bounded search for additional reusable models. The new
shortlist is EI 676696 (30-label compact classifier, BSD-3-Clause), EI 703925
(two-label FOMO detector, BSD-3-Clause), and kbvinay001's seven-label MobileNetV2
(Apache-2.0 repository with a downloadable TFLite artifact). The first reports
only 25.9% int8 validation accuracy; the second has inadequate category coverage
and a 1,233 ms ESP32 estimate; the third's verified LFS metadata says 3,084,528
bytes, exceeding the whole application partition. Dataset provenance for the
GitHub model is incomplete. None is approved as the final sorting model.

[Model selection](MODEL_SELECTION.md#additional-pretrained-candidates---2026-12-03)
records sources, labels, metrics, profile targets, licenses and artifact limits.
No new source clone was created under the existing project restriction. The
next useful operation is a licensed raw-artifact export and host benchmark of
a selected compact candidate, not another handheld capture/training loop.
The installed pilot, SDK notices, arming prohibition, sdkconfig and partitions
remain unchanged. This documentation-only milestone requires no ESP-IDF rebuild
or flash. Baseline native checks and all 58 Python tests passed.

Post-edit native checks passed. One Python regression run encountered WinError 5
while replacing a temporary `metadata.csv`; the underlying Windows denial was
not identified. The six affected pilot tests pass serially with a fresh external
temporary directory. A trial under `build/` correctly failed the existing capture
location guard, so it is not a valid test-temporary location. No collection code
was changed or filesystem repair claimed; logs remain ignored under `build/`.

## Four live inference scenes completed - 2026-12-03

The USB evaluation completed cycles 1-4 for the operator's empty view, paper,
paper cup and paper-plus-cup scenes. All returned to unhomed without a recorded
fault, selecting no bin. Empty view rejected as `ambiguous_scores`; the remaining
three rejected as `unknown_label`. The latter is a policy rejection reason that
also covers known reject classes mapped to no bin; it does not disclose the
winning label. Paper failed the expected recyclable acceptance. These results
verify real camera-to-model execution, not useful paper recognition or 75%
classification accuracy. Confidence and class probabilities were not logged.

Live inference took **938-945 ms** (mean **940.75 ms**); capture/decode/resize took
**238-264 ms**. Their paired sums were **1,181-1,202 ms**, excluding queue/control,
HTTP and phone-display overhead. This is four measurements, not a worst-case
latency guarantee. The model remains installed v1; the balanced-split candidate
was not flashed. Motor arming stays prohibited. No firmware, configuration,
threshold, partition or hardware wiring changed, and no new flash was performed.

[Audited machine-readable evidence](reports/live_inference_20261203.json) preserves
the parsed observations and source checksum; [the result table](DEVICE_EVALUATION.md#recorded-run)
explains the limits. The raw report remains ignored under `build/device-evaluation/`.
This closes the four-scene integration check; repeating it is unnecessary.
Next model work needs representative, independently grouped training/validation
images, particularly paper and rejection examples. Do not loosen thresholds or
enable motors to compensate for failed paper recognition.

The 13 native targets, metadata/artifact checks and all 58 Python tests pass.
Only documentation and the audited observation record changed; no ESP-IDF rebuild
is needed. The source report checksum and computed timing summaries were checked.

## Live evaluation prepared - 2026-12-03

Added `tools\evaluate-device.cmd` and a USB observer for four phone-triggered,
disarmed inference scenes: background, paper, paper cup (unknown), and paper plus
cup. No new photos, network switching, firmware edits or flashing are required.
The logger verifies the exact pilot and startup self-test, matches controller
cycle transitions, records decision/bin/timing only after completion, and stops
on resets, faults, unmatched results or timeouts. Confidence and predicted label
remain null because current serial telemetry does not contain them. Raw serial
output and credential-bearing lines are not saved.

The interactive terminal was opened on COM3. Its deliberate normal-boot reset
confirmed camera ready, the real pilot, a 991 ms known-vector test and unhomed,
unarmed, unreferenced startup with simulated motors. It is awaiting operator
scenes; successful startup is not a completed live evaluation. Reports remain
ignored under `build/device-evaluation/`. See [the short procedure](DEVICE_EVALUATION.md).

Baseline native and Python suites passed. Eight added observer tests cover
identity/arming guards, log ordering, stale/duplicate/cancelled cycles, numeric
timing, runtime failure, credential filtering, partial lines and bounded waits;
all 58 Python tests pass. Replaying the previously recorded real boot also passes.
Firmware and root sdkconfig checksums remain unchanged, so no ESP-IDF rebuild or
reflash is needed for this host-only change.

Studio successfully regenerated image features for the existing balanced 8/4/0
split, with all four training classes. One continuation was started afterwards,
retaining MobileNetV1 0.25, 96x96 grayscale, 20 epochs, learning rate 0.0005 and
CPU training. This replaces neither the installed model nor its known limitations.

Training job **57017254** then completed successfully. Int8 validation is **50%**
on four correlated samples, with paper recall **0/1**; float32 is **25%**. Four
downloaded validation feature vectors run through host LiteRT reference kernels
and reproduce Studio's int8 confusion matrix exactly. The raw 300,848-byte
candidate, metrics and vectors are archived under ignored
`build/model-artifacts/ei1168582-pilot2-job57017254`, with checksums and per-class
metrics in [the continuation report](reports/model_pilot_1168582_balanced.json).
This is local experiment 2, not a new Studio deployment version. No generated
SDK was used and the candidate was not installed or flashed. The previous cloud
worker blocker is resolved; insufficient representative data and paper recall
remain the model limitations. The displayed resource estimates were unchanged
and no fresh profiling job was verified, so they are not new device measurements.

## Real TensorFlow Lite inference verified - 2026-12-03

Reestablished baseline: `npm test`, incremental build/size/component analysis and
hardware-profile compile passed. Mock firmware remains 893,312 bytes; root
sdkconfig checksum is unchanged. The existing standard-TensorFlow-Lite C++ ZIP
was inspected again: all three generated model/metadata sources retain the paid
subscription notice. No part of that SDK is installed or stripped of notices.

An independent backend now targets the separately downloaded raw pilot through
Espressif's Apache-2.0 TFLite Micro runtime, with local personal-prototype use under
the Developer Plan terms. Model rights and runtime rights remain separate; no
model redistribution grant is asserted. The backend prohibits arming even with
simulated motors and rejects hardware-enabled compilation. Native pixel/arming
and missing-artifact checks pass. All 12 pinned raw model input vectors execute
successfully in LiteRT reference kernels. The real-model ESP32 build was flashed
to CH340 COM3 with all write hashes verified. A bounded 30-second USB observation
confirmed camera initialization, model identity, and the known-vector self-test
passing in **991 ms**, with **98,636 bytes** of arena used (**196,608 reserved in
PSRAM**). Startup remained unhomed, unarmed, unreferenced and motors simulated.
The first monitor had asserted DTR and selected download mode; releasing DTR
before reset restored normal flash boot. No firmware repair was needed for that.

The user then confirmed the phone displayed the real backend and **Classify only
- no motion** completed a paper-camera request with `result_ready=true`,
`fault=none`, and `armed=false`. This is user-observed camera-to-model completion;
the decision, bin and live-image timing were not supplied. No classification
accuracy or successful paper recognition is inferred from the confirmation.

Firmware is **1,310,800 bytes**, up **417,488** from mock, leaving **225,200 bytes
(14.66%)** of the unchanged app partition. IRAM is **93,651**, static DRAM
**51,443** bytes. Linked model/test-vector storage is **310,088** bytes; raw
weights alone are **300,848**. Runtime flash contributions: TFLM **57,025** and
ESP-NN **17,758** bytes. Camera preprocessing reserves **258,048** bytes in PSRAM;
arena plus preprocessing reservation is **454,656** bytes, excluding other
camera/RTOS/runtime allocations. Boot free internal RAM was **127,995** and free
PSRAM **3,717,292**. These are snapshots, not a total peak-memory measurement.
The 991 ms measurement excludes capture/resize/quantization and is not a latency
guarantee. [Device/build evidence](reports/tflite_device_20261203.json),
[host vectors](reports/tflite_pilot_host_v1.json), and
[preprocessing comparison](reports/tflite_pilot_preprocessing_v1.json) are recorded.

One bounded continuation run was configured with a deterministic balanced split
(8 training, 4 validation, 0 test), fixing the baseline's absent paper validation
class. The [split manifest](reports/model_pilot_1168582_v2_split.json) was recorded
before assignment. Studio job **57015220** failed before training with an internal
worker password-authentication error, exit 1. The signed-in browser remains
functional. No local credential change or unchanged retry is justified. Version 1
remains the only trained main-project model; version 2 is not claimed. The split
is still correlated pilot data and cannot validate deployment thresholds.

Local milestone checks: **13 native targets**, metadata/missing-artifact checks,
**50 Python tests**, real-model build/size/component analysis, default mock and
hardware-profile regression passed. Switching back to the real-model profile
also passed with the identical firmware checksum. Git diff, text-file syntax,
artifact exclusion and credential-pattern checks passed. No model/dataset binary,
SDK source, credential, root sdkconfig or
partition change is included. The only model is still the low-accuracy v1 pilot;
all physical motion remains prohibited.

Intentionally retained ignored local artifacts: original captures, raw model and
test tensors, host virtual environment, generated `build/tflite-model/sorter_model`
and its pre-self-test backup, firmware/build logs, and managed runtime dependencies.
The original restricted ZIP remains unchanged in Downloads. None is staged.

## Phone inspection verified - 2026-12-03

The user's phone screenshot confirms the flashed no-motion path completed cycle 1:
`inference_only=true`, `result_ready=true`, `vision_busy=false`, `state=unhomed`,
`fault=none`, and both armed/referenced false. It reports mock inference,
simulation-no-model, simulated motors and camera ready. Capture/decode/resize took
308 ms; the mock call reports 0 ms and its fixed recyclable/0.95 output. This is
successful camera-to-mock pipeline evidence, not AI accuracy or real-model timing.
The queued-message text is an acknowledgement; the completed status is authoritative.

The [observation record](reports/inspection_phone_20261203.json) preserves the
displayed board fields and screenshot checksum without committing the image.
Heap/stack values are one post-operation snapshot, not peak inference-memory
measurements. No repeat camera framing or mock inspection is needed. Next is a
licensed real-model smoke test/build through the same disarmed path; the existing
export notice still needs clarification and the small pilot remains unsuitable
for sorting. No new hardware command or firmware change accompanied this record.

## Disarmed inference command implemented and flashed - 2026-12-03

Added **Classify only - no motion** (`inspect`) to the authenticated control
route. It is admitted only while healthy, camera-ready, unhomed, unarmed,
unreferenced and with no vision/motor work outstanding. Separate capture and
inference states share the existing vision worker and deadlines, then return to
unhomed for both accepted and rejected decisions. They never emit arm,
reference, sort or return actions. Stop/fault invalidates the result; cycle guards
discard late completions and recovery waits for outstanding vision work.
Normal armed sorting remains available through its existing separate command.

Status adds `inference_only` (last request mode) and `result_ready` (current result
completed, not model acceptance). New requests, Stop and faults clear readiness;
faults clear the selected bin. Startup now reports an empty decision instead of
an uninitialized accept. The page closes its preview before inspection, disables
the button for invalid/busy/offline states, and distinguishes mock inference.

Baseline reestablished before edits: native suite, `tools\idf.cmd build size`
and `tools\verify-hardware.cmd` passed; default firmware was **892,368 bytes**.
After changes: all **11 native targets**, metadata/model-tool checks, **47 Python
tests**, incremental ESP-IDF build/size/component analysis and hardware-profile
compile pass. Actual control-loop tests use fake queues/motors in both compile
modes and cover accepted/rejected inspection, guarded commands, Stop, capture and
inference deadlines, errors, recovery, stale/duplicate completions and unchanged
normal sorting. A local JavaScript harness verified the page's command body,
token retention, preview closure, state gating and offline behavior. No browser
or fake-SDK test is described as physical inference.

New default firmware: **893,312 bytes** (+944), with **642,688 bytes / 41.84%**
application space free. IRAM **93,635**, static DRAM **51,043** bytes, unchanged.
No model sources, partition, root sdkconfig, motor settings or camera buffers
changed. Root sdkconfig SHA-256 remains
`c6ea3a17eefc9794ba4335b8ceebe572ba7f0559ab85196bc65626b69760692f`.

The Windows CIM serial query returned no device, but pyserial identified
**USB-SERIAL CH340 COM3, VID:PID 1a86:7523**. The default mock/simulated firmware
was flashed successfully with all esptool hashes verified, identifying
ESP32-D0WD-V3 rev 3.1. A single deliberate RTS reset and bounded 20-second serial
observation confirmed 8 MB PSRAM (4 MB mapped), SRAM test OK, OV3660 initialization
`ESP_OK`, mock inference, simulated motors, unhomed/unarmed/unreferenced startup,
and HTTP listeners on 80/81. Two startup NO-SOI warnings remain; no brownout,
watchdog or repeating boot was observed in that interval. Boot version metadata
reports parent `251bde9` because the image was built before this source commit.
Flashed application SHA-256:
`b7dda1480d93dcc61d0760efad947d674dcf625b92570c27969c129aa8003898`.
Logs are retained locally under ignored `build/inspection-*.log`.

Phone verification subsequently passed as recorded above; the agent did not send
an HTTP command or any motor command to the device. The
[inference-only check](BRING_UP.md#inference-only-check) remains a reference
procedure, not a request to repeat the test. The export-license conflict remains unresolved and
the 12-image pilot is still unsuitable for sorting; no additional legal search,
model training or generated-source installation is needed merely to test this
new firmware command.

## Free Developer plan clarified - 2026-12-03

The user confirms a free Edge Impulse account for personal, non-commercial use.
Current official pricing/FAQ permit free prototyping and device deployment.
The earlier conclusion that a paid plan was required was too broad: the actual
open issue is a conflict between those permissions and this export's generated
paid-subscription notice. [MODEL_PILOT.md](MODEL_PILOT.md) records sources and a
short vendor clarification question. No upgrade, vendor message, license-notice
removal, model execution or firmware change was made. Integration of this exact
export remains pending clarification; its poor validation remains a separate
blocker for sorting. Account tier is known and need not be asked again.

## Classification pilot trained and exported - 2026-12-02

Moved past framing checks at the user's request. Stopped the pending session02
collector without new images; preserved all 12 session01 originals and review
flags. Added a checksum-validating training-only packager and imported those
12 JPEGs plus `info.labels` into the existing private project 1168582. Labels
and counts were verified: three each background, paper, unknown cup and multiple
items. Originals and generated exports remain outside Git.

Impulse 1 now uses 96x96 grayscale, fit-shortest-axis preprocessing and
MobileNetV1 0.25 transfer-learning classification. Corrected one failed job's
empty explicit-validation setting, then completed training, int8 quantization
and TensorFlow Lite C++ export **deployment v1**. The 33% internal split contains
four correlated views and no paper examples: **25% accuracy**, all predictions
multiple_items. This demonstrates the workflow, not a deployable waste model.
Do not repeat framing checks or tune thresholds against these four views.

Standard TensorFlow Lite estimates: **350.3K flash, 101.8K RAM, 984 ms model**
plus about 15 ms Image processing at the configured 240 MHz target. The current
board remains at 160 MHz. Raw int8 model is 300,848 bytes; generated arena
estimate is 103,897 bytes. Full results/checksums are in
[MODEL_PILOT.md](MODEL_PILOT.md) and
[the evidence report](reports/model_pilot_1168582_v1.json).

**Current blocker:** generated model files explicitly require an active paid
Edge Impulse subscription; eligibility is not confirmed. No generated C++ was
installed, no pilot host forward inference or firmware model build was run,
and no board was flashed or actuated during this milestone. Clarify applicable
usage rights before host known-vector verification and inference-only builds.
Poor validation remains a separate blocker for actual sorting.

Verification: three focused packager tests, all 47 Python tests and the complete
native/metadata/model-tool regression pass. Firmware, root sdkconfig, partition,
capture manifest and simulation defaults remain unchanged. No ESP-IDF rebuild
is needed for host tooling/docs only; the last verified mock firmware remains
892,368 bytes with 643,632 bytes (41.9%) free. Older entries below are historical
checkpoints; their pending camera/import instructions are superseded here.

## Offline framing preview - 2026-12-02

Two subsequent setup snapshots passed HTTP/JPEG validation, but visual acceptance
remains pending. The latest local run `20261203T044942101999Z` saved a 5,635-byte
JPEG in 234 ms; camera ready, mock inference, simulated motors and disarmed state
were reported. Its cup fits inside the central view, but the folded paper still
extends beyond the right crop boundary. No image was promoted to training.

Added `tools\framing-preview.cmd` / `tools/data/framing_preview.py`, an offline
Tk/Pillow window showing original snapshots with a display-only yellow center-
crop guide. It starts without a hardware request; an optional reference is
explicitly labeled as saved. Each operator click invokes the existing guarded
status/JPEG diagnostic in a worker thread, with one request in flight and no
automatic retry. Failed captures label any retained image as stale. Finish/close
waits for a running bounded request; the existing collection lock excludes other
collectors while the window is open. Evidence stays in ignored build/ and the
12-image training manifest remains unchanged. No new package was installed.

Four offline GUI tests pass: no startup request and matching crop coordinates,
single in-flight request/close guard, stale-image labeling without retry, and
collection-lock release on normal window exit.
The real window was visually inspected against the saved frame: guide, captions
and controls are visible. No board request was made by the agent during UI
inspection. No firmware/build configuration change or
ESP-IDF rebuild is needed for this host preview.

Verification: all 44 Python tests and native/metadata/model-tool regression pass.
The capture CSV and root sdkconfig remain unchanged; model artifacts, original
images, generated dependencies and temporary screenshots are not part of Git.

## Camera pilot complete and reviewed - 2026-12-02

At the user's request, resumed without restarting Windows. Session01 now contains
all 12 JPEGs: three background, three paper, three unknown paper cup and three
multiple-item scenes. The collector has exited and released its lock. All images
decode at 320x240 and match manifest checksums. Exact/decoded duplicate groups
and dHash <=4 pairs are zero. This successful run does not establish that the
earlier intermittent host Wi-Fi problem is fixed.

All originals were visually inspected. The user confirmed holding/moving the
camera: viewpoint/framing changes, clipped objects, dim/soft detail and white
paper blending with the surface or hidden under the cup block training acceptance.
Only one paper item and one cup are represented, all in the training split;
validation/test coverage is absent. No model metric can be inferred from this
pilot. Review flags remain false and no data was uploaded, split or trained.

Added a reproducible capture-integrity auditor and a machine-readable 12-image
report. It uses the existing collection lock, validates image/manifest integrity,
reports decoded duplicates and dHash candidates, and prevents report output from
overwriting original captures. Focused tests cover duplicate pixels in distinct
JPEG files, lock release on corruption, and original-metadata protection.
See CAMERA_PILOT_REVIEW.md and docs/reports/camera_pilot_session01.json.

Next physical step: secure the camera above the surface, improve even lighting,
place paper and cup side by side fully in the central view, and review one
diagnostic snapshot. A new mounting arrangement starts session02; session01 stays
as workflow evidence. No firmware, model, network settings, sdkconfig or partition
changes are needed for this setup step. Motors remain simulated/disarmed.

Verification: all 40 Python tests and native/metadata/model-tool regression pass.
The 12-image audit ran against the original files; the capture manifest checksum
remained `7de3a342b3f152638f99f12566e141e895b1d3607e5cd4b68f468a882a869f96`.
Root sdkconfig is unchanged. No ESP-IDF rebuild or additional hardware request
was needed for this audit/documentation milestone.

## Pilot interrupted by host Wi-Fi disconnects - 2026-12-02

Five original 320x240 JPEGs are saved in ignored `captures/session01/`: three
background and two paper. All decode, match their manifest checksums, and remain
`reviewed=false` in the training split. No files were deleted or relabeled. The
third paper request stopped during TCP connect on port 80 with an `OSError`;
the old message did not retain its OS error number. No cup/multiple-item photo,
Edge Impulse upload or training has occurred. Seven pilot photos remain.

Windows evidence correlates with the interruption (America/Chicago times):

- 22:03:08: third background JPEG saved.
- 22:03:10: WLAN disconnect by driver; Intel Netwtw14 event 8000 reports
  miniport halt/driver disable, and Wcmsvc records adapter removal.
- 22:03:11-16: driver initialization/enable, adapter arrival and reconnection.
- 22:04:18: second paper JPEG saved.
- 22:04:20: WLAN disconnect reason 13, a temporary-disconnect request.

The user confirms no manual Wi-Fi/network/VPN change during that run. The adapter
is Intel AX201, driver 23.60.1.2; its ESP32 profile already disables AutoSwitch.
These records establish a host-adapter restart and later disconnection, but do
not identify the initiating software, driver defect, or radio-interoperability
cause. No simultaneous serial recording proves or excludes a board reset.
The prior I2C boot failure is a separate observed fault; do not conflate them.
Filtered local event evidence remains under `build/camera-diagnostics/`.

Collection is on hold rather than rerunning the same failing setup. Next operator
step is save work and use Windows Start > Power > Restart, then return to this
chat before another bounded collection attempt. This is an initial host recovery
step, not a promised fix; see [Microsoft's Wi-Fi troubleshooting guidance](https://support.microsoft.com/en-gb/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows).
No adapter setting, driver, network profile, firmware or partition was changed.

All five images were visually inspected: the tabletop/room framing changes
substantially, exposure is dim and details are soft. Paper is present in the
paper samples, but this is not yet an accepted fixed-camera training collection.
Stabilize framing/lighting before scaling up; keep existing originals as workflow
evidence. A changed camera setup should use a new session, not overwrite these.

The capture error and diagnostic JSON now preserve numeric `errno`/`winerror`
when available without exposing arbitrary OS exception text. A focused offline
test verifies a connect failure retains those codes and makes no retry. The
21-test baseline and expanded 22 capture tests pass. The numeric code of the
earlier real failure cannot be reconstructed and is not claimed known.
Full regression passes all 37 Python tests and the native/metadata/model-tool
suites. Root sdkconfig remains unchanged; no ESP-IDF rebuild or flash was needed
for this host-tool change.

## First saved host camera image - 2026-12-02

The post-power-cycle diagnostic passed: HTTP status returned 200 with
`camera_ready=true`, mock inference, simulated motors, unhomed/disarmed state,
and `command_count=0`. Capture followed the expected 307 redirect from port 80
to 81, returned HTTP 200, and saved a decoded 320x240 JPEG (3,201 bytes).
The full host snapshot operation took 250 ms; this is not model inference latency.
Free memory reported before capture was 132,315 internal bytes and 3,914,040
PSRAM bytes, not a peak-memory measurement.

Local ignored evidence is `build/camera-diagnostics/20261203T034158293169Z/`
(UTC filename; December 2 in America/Chicago). Image SHA-256:
`5f329253920a1900426a1755f51337378bf5cdcebbfc6bcc2767adebf33b6732`.
Visual inspection shows a tabletop, with dim/soft image quality. This diagnostic
image is not a labeled or accepted training sample. The 12-photo paper/paper-cup
pilot still has zero saved samples; improve lighting and keep the camera fixed.

Evidence before recovery: the first trace connected from 192.168.4.2 but received
no status headers before a peer-close at 94 ms, well before the five-second
deadline. A later serial-observed boot detected OV3660, then failed camera
register write `0x583a` with an I2C bus timeout. Paired Python/curl status checks
both subsequently returned HTTP 200 and `camera_ready=false`. Those results
establish the camera initialization failure on that boot, not the cause of the
earlier HTTP disconnect. Opening COM3 had coincided with a restart; the successful
check followed the user's full USB power cycle with no serial reader attached.
Do not claim the electrical cause or recurrence risk is resolved.

No firmware/model/config/partition change, flash, training or motion command was
needed for this recovery. USB/HTTP diagnostic logs and temporary paired-check
helpers remain ignored in build/. Next: collect and visually review the four-scene
pilot before any Edge Impulse upload. If I2C initialization fails again, stop
collection and investigate power/connection integrity rather than retrying it.

Verification for this documentation milestone: native/metadata/model-tool
regression and all 36 Python tests pass; JPEG and root-sdkconfig checksums were
rechecked. The root configuration hash is unchanged. No unchanged ESP-IDF build
or additional hardware request was needed.

## Camera transport diagnostic checkpoint - 2026-12-02

Pilot collection remains blocked: the first background photo timed out, then a
later attempt reported `RemoteDisconnected`. The user corrected that previews
were open during the first attempt, then confirmed all tabs were closed for the
later failure. No pilot JPEG or metadata row was saved. Do not treat this as a
confirmed network, sensor, or preview-contention diagnosis.

Inspection found that the downloader's own five-second socket-shutdown timer
could surface as `RemoteDisconnected`. Added explicit deadline/stage/port
reporting and an offline `tools\diagnose-camera.cmd` launcher. It performs one
read-only status check and at most one JPEG operation, retaining a bounded JSON
trace and optional validated diagnostic image under ignored build/. Status
fields are allowlisted; control-page HTML/tokens are never collected. It does
not change Wi-Fi, reset the board, retry, train, flash, or command motors.

Baseline: all 15 existing capture tests passed before modification. The expanded
21 capture tests pass, including HTTP/1.1 cross-port redirects, true peer close,
local watchdog expiry, status/size guards and diagnostic evidence without retry.
The full Python suite passes 36 tests and npm native/metadata/model-tool
regression passes. Tests used the previously documented isolated TEMP/TMP.
Firmware, sdkconfig and partitions are unchanged; no ESP-IDF rebuild was needed.
The next step is one operator-started AP diagnostic, then review its saved report
before another collection attempt. No on-device fix or successful capture is
claimed by this host-tool milestone.

## Pretrained model acquired and host-tested - 2026-12-02

With explicit approval, cloned public EI 337762 to private **1181130** solely for
export/testing; project 1168582 remains the main project. Restore completed, and
Studio tested the unchanged int8 model on 38 source images: 89.47% headline result.
Its ESP32 240 MHz EON estimate is 1,499 ms / 239.5K RAM / 78.2K flash. The latency
exceeds the target and the model covers only battery/cotton bud.

C++ v3 downloaded but not compiled: generated files have a separate subscription
notice. Downloaded the original public Apache-2.0 TFLite model (56,616 bytes) and
38 source test tensors instead. Independent LiteRT 2.4.1 reference CPU inference
passes all 38 vectors, with int8 tensor contracts and output checksum verified.
The reproducible tool/manifest and full evidence are in PRETRAINED_SMOKE.md.
This is a host execution check, not measured model accuracy or ESP32 inference.

No new training, firmware/model installation, flashing, CPU/config/partition
change, physical inference or motor action occurred. The existing camera firmware
and fail-safe gates remain intact. Source-vector/model downloads and the isolated
runtime environment remain ignored under build/, with original downloads outside
the repository. Actual plate images and a full application model remain pending.

Verification: native/metadata/model-tool regression passes, all six real-artifact
integration checks pass, and all 30 dataset/capture/pilot/model-tool tests pass
using an isolated external TEMP/TMP directory. One initial default-temp run failed
with Windows error 5 replacing a test CSV; the responsible process is unknown.
A build-directory temp experiment correctly failed the capture path guard.
Using `C:\Users\brian\.codex\tmp\sorter-regression-20261202` then passed the focused
pilot and full Python suite. No retry policy or capture guard was changed, and
the original OS-level cause is not claimed fixed. No unchanged ESP-IDF rebuild
was needed for this host-tool/documentation milestone.

## Camera pilot and training preparation - 2026-12-02

The user confirms fresh phone `/capture` images changing when paper is placed and
removed. This is user-observed camera success; no original JPEG is saved locally
yet. They described board warmth as not uncomfortable, not a measured temperature.
USB-only power and disconnected motors/VMOT remain the initial-test configuration.

Studio project 1168582 is signed in and empty. Explicit validation set was enabled
and its success notice observed; automatic splitting was cancelled. Image input,
processing and Save Impulse remain unavailable before data upload. No import,
training or model export occurred.

The phone uses the ESP32 AP while Windows uses normal Wi-Fi; Windows has no direct
AP route. Added `tools\capture-pilot.cmd` and `tools/data/pilot.py` for an offline,
operator-paced four-scene pilot: empty plate, paper, unknown eraser/pen, both items.
Three original JPEGs per scene remain unreviewed training samples. The wizard uses
the existing validated writer, resumes incomplete scenes, bounds requests and
duplicates, and never changes networks or issues motion commands. Six offline
orchestration tests pass, including interruption/resume and failure without retry;
the Windows launcher help path passes. No fixture is used as training data.

Renewed pretrained-model investigation found Apache-2.0 public EI 337762, a small
FOMO battery/cotton-bud detector. It is only a potential integration smoke test,
with a Cortex-M4F profile and no verified ESP32 export. Studio requires cloning
for export, conflicting with the user's single-project rule; no clone was made.
See MODEL_SELECTION.md. Firmware, root sdkconfig, partitions and physical gates
are unchanged. Pilot images and a full trained sorting model remain pending.

Milestone checks: `npm.cmd test` passes all nine native targets, metadata and
missing-artifact checks, and three model-tool tests. Python discovery passes all
30 dataset/capture/pilot/model-tool tests. No firmware source changed, so this
milestone does not repeat an ESP-IDF build or flash. Root sdkconfig SHA-256 remains
`c6ea3a17eefc9794ba4335b8ceebe572ba7f0559ab85196bc65626b69760692f`.

## Pretrained-model search checkpoint - 2026-12-02

The user reported that phone access works after the fixed-password firmware.
This is user-observed network/interface success; a fresh decoded `/capture`
image has not yet been explicitly confirmed. No new hardware test was performed.

Refreshed the existing three-model shortlist and the official pretrained catalog
(MODEL_SELECTION.md). No reviewed waste-model artifact meets all deployment
requirements. MobileNetV1 96x96 0.25 remains the recommended transfer-learning
baseline, with exact export licensing and ESP32 resource measurements pending.
WasteNet's pinned Git metadata confirms a 20,675,188-byte model; the public EI
candidate reports a Raspberry Pi profile, and the Roboflow candidate does not
establish downloadable MCU weights. No new dataset audit, weight download,
second EI project, import or training occurred. Original labeled plate images
and rejection examples remain the next required input; firmware stays on mock
inference and simulated motors. This checkpoint changes documentation only.
Native/metadata/model-tool regression, six dataset tests, 15 capture tests and
documentation link checks pass. No ESP-IDF rebuild or flashing was needed.

## Fixed development Wi-Fi password checkpoint - 2026-12-01

At the user's request, the AP `ESP32-CAM-MB` now uses the fixed development
password `sorter1234`, including after resets. This intentionally public bench
password replaces the per-boot password described in older checkpoints. WPA2,
RAM-only Wi-Fi configuration and random per-boot HTTP command tokens remain.
Forget any saved AP credentials before reconnecting a phone. Keep the computer's
internet connection unchanged; a phone must join the ESP32 AP rather than hotel
Wi-Fi to reach `http://192.168.4.1/`.

The incremental default build passed and flashed to the observed CH340 COM3;
all three written-region hashes verified. A subsequent 20-second serial boot
check confirmed the configured fixed password, OV3660 initialization `ESP_OK`,
PSRAM memory test OK, HTTP listeners on 80/81, mock inference and simulated motors,
with `state=unhomed armed=0 referenced=0`. No motion command was sent. No brownout,
watchdog or repeated reset appeared during this bounded check. The two initial
`NO-SOI` warnings persist; phone association and actual HTTP/JPEG success remain
unverified. Initial free internal memory was 128,407 bytes and free PSRAM
3,913,904 bytes. COM3 was released after observation.

Firmware is **892,368 bytes**, unchanged from the previous camera milestone;
**643,632 bytes / 42%** of the app partition remain. IRAM is 93,635 bytes and static
DRAM is 51,043 bytes (16 bytes less). Root sdkconfig and partition layout are
unchanged; all physical-motion/model-validation gates remain off. Artifact source
is `4a0ed79` plus this fixed-password change; the flashed app reports
`4a0ed79-dirty`. Binary SHA-256:
`8ed0b00883c9961141ec3b9fe54a2f7529809350cf7a3448fee87d907bcee8fe`;
ELF SHA-256:
`dc83512995fac6816b700d348ca5802a4375e2ed559a11efe4eacf9f3808bd0c`.
Regression checks passed: `npm test` (native/metadata/model-tool suites), all
15 capture tests and six dataset tests. The hardware-profile compile also passed
at 799,152 bytes with 48% app space free; this profile was not flashed.
No dataset/model changes or pilot captures occurred. USB-only wiring and the
remaining physical acceptance steps in BRING_UP.md still apply.

## USB camera bring-up checkpoint - 2026-11-20

Started from clean `main` and matching `origin/main` at
`1bb36480ff0a6b836aecd222221bbe11a00b3e2f`. Windows PnP identified
USB-SERIAL CH340 (COM3); exclusive serial open succeeded. This is the observed
port for this session only. The user reports ESP32-CAM seated in its MB programmer,
USB power only, and no drivers, motors, VMOT, buck, external supply, radio, rain
sensor or external GPIO wiring connected. No motion command was issued.

Tool-observed results:

- esptool 5.3.1 entered the bootloader automatically, identified ESP32-D0WD-V3
  revision 3.1, 40 MHz crystal, 4 MB flash (manufacturer 0x5e / device 0x4016).
  The baseline and subsequent logging-only diagnostic build flashed with all
  written-region hashes verified and automatic RTS reset. No erase-all was used;
  existing partition layout and root sdkconfig were preserved.
- Boot: ESP-IDF 6.0.2, DIO flash at 40 MHz, reset code 0x1 POWERON_RESET after
  intentional reset. Two bounded 25-second observations showed no brownout,
  watchdog or boot loop. This is a short boot check, not a soak test.
- PSRAM: 8 MB detected at 40 MHz, 4 MB mapped into the heap; memory test OK.
  The virtual-address warning explicitly reports the mapping limit. Runtime CPU
  is **160 MHz**, unlike the earlier EI target's 240 MHz profile; future model
  latency comparisons must account for this. No frequency setting was changed.
- Camera: PID 0x3660, detected OV3660 at SCCB 0x3c, camera init `ESP_OK`,
  15,360-byte PSRAM framebuffer allocated. Each observation logged two initial
  `NO-SOI - JPEG start marker missing` warnings. No sensor/pin change was made.
  QVGA JPEG is configured; actual JPEG dimensions/decoding await `/capture`.
- Latest diagnostics: `state=unhomed armed=0 referenced=0 motors=simulated`,
  `backend=mock model=simulation-no-model`. Motor GPIO configuration is compiled
  out in this build; electrical waveforms were not measured.
- AP/DHCP startup reported at 192.168.4.1; both HTTP servers reported ready on
  ports 80/81. Initial free internal memory **128,523 bytes**, free PSRAM
  **3,913,904 bytes**. These are observed boot snapshots, not peak-load margins.
- Client association, HTTP status, JPEG decoding and framing: **pending user
  verification**. No user-observed HTTP success has yet been reported.

Flashed diagnostic artifact provenance: based on `1bb3648` plus the `main/main.c`
and `main/web.c` boot-log additions in this milestone. The incremental build still
reports app version `1bb3648`; that string alone does not identify the changed
artifact. Binary SHA-256:
`d83b1e7f064a02e2840b1aab1f30ab4c94cba7c3e83dadfe009fe8fd26a25c59`;
ELF SHA-256:
`4739c82cc3fa106a26783e226300915a6028601480cdcb0454181f43f0337c96`.
Serial logs were redacted before writing to ignored `build/`; AP passwords and
device MACs are not included in committed evidence.

Capture workflow implemented in `tools/data/capture.py`: original JPEG validation,
same-host port-81 redirect, bounded requests, exact deduplication, no-overwrite
filenames, whole-object/session split checks, a collection lock and atomic CSV
replacement. A real Windows sharing violation exposed during testing led to a
maximum of three short rename attempts for Windows errors 32/33 only; persistent
locks preserve the old CSV and require inspection. Fifteen focused offline tests
pass, including a loopback HTTP server and interruption before/after replacement.

Milestone regressions: `npm test` and six dataset tests pass. Default incremental
build/size/component analysis: **892,368 bytes**, **643,632 bytes / 42% free**;
IRAM 93,635 and static DRAM 51,059 bytes. Hardware-profile compilation (never
flashed) passes at **799,152 bytes**, **736,848 bytes / 48% free**. No motor/model
authorization gate, GPIO assignment, partition or root sdkconfig change occurred.

Pilot: **0 images**, no captures directory at stage start. Proposed `session01`
training-only pilot and operator commands are in DATA_COLLECTION.md. First
external action is phone association and HTTP/JPEG verification using the locally
displayed per-boot password. The development computer's network is unchanged.
Original data collection and EI training remain gated on this pilot; no model
accuracy, on-device inference or physical motor behavior is claimed.

## Dataset audit checkpoint - 2026-11-19

Browser access and GitHub sign-in work. Existing private Edge Impulse project
1168582 is empty, with one label per item and no published model. Target settings
were independently verified: ESP-EYE/ESP32 240 MHz, custom AI-Thinker ESP32-CAM,
512 KB RAM, 512 KB ROM, 1000 ms. No second project, Keys access or API token was used.

Both selected CC-BY-4.0 COCO exports downloaded successfully. Every image decoded:
10,464 garbage images and 753 battery images. Full checks, hashes, raw class/split
counts and sampled visual findings are in DATASET_AUDIT.md and `docs/reports/`.
Garbage: 17 out-of-bounds boxes, 2,268 tiny boxes, 177 overlapping box pairs and
5,064 possible cross-split near pairs; no glass test images. Stock-watermarked
photos leave upstream rights unresolved. Battery: text-region annotations rather
than whole-object boxes, 40 tiny boxes, 1,067 possible cross-split near pairs and
no test split. Four inspected cross-split battery pairs repeat physical objects.
Near-pair counts are heuristics; garbage sampling also found false positives.
Neither source provides verified empty-plate/unknown rejection examples.

The converter now leaves zero/multiple-annotation labels unset; it cannot invent
background or multiple-item labels from box count. Preparation requires waste and
all three reject classes, each in training/validation/test. Six offline dataset
fixture tests pass. Deterministic review sheets and aggregate reports are
reproducible. Dataset acceptance correctly fails; no images were auto-approved.

**Current external blocker: accepted original data**, including upstream rights,
object/session-separated groups and plate/reject imagery. See DATA_COLLECTION.md
for the exact capture and metadata procedure. Both bounded audits are complete;
no raw upload, impulse creation, training or real model export is justified yet.
The existing classification/FOMO adapters and simulated motors remain unchanged.

Public EI candidate 676802 inspected directly: grayscale MobileNetV2 96x96 0.35,
10 classes, 13 epochs, learning rate 0.0005. Its int8 validation accuracy is 81.6%;
Raspberry Pi 5 EON RAM-optimized profile reports 214.6K RAM, 619.9K flash, 5 ms.
These are source-project results, not our measurements or an ESP32 profile. It
exceeds the flash budget and lacks verified source/reject coverage; not adopted.

Local artifacts retained intentionally: the two archives/extracted datasets and
full audit manifests under ignored `datasets/`, original downloads in Downloads,
contact sheets and regression logs under ignored `build/`, and the existing
Python environment/build outputs. No dataset image, archive or credential enters
Git. Root sdkconfig and partition table are unchanged. No physical tests occurred.

Audit-milestone verification: `npm test` passes all nine native targets, metadata
and absent-artifact checks, and three model-tool tests; six dataset-tool tests pass.
Incremental `tools\idf.cmd build size size-components` passes at 892,080 bytes,
643,920 bytes / 42% app space free, static DRAM 51,059 bytes. The hardware-profile
compile passes at 798,880 bytes, 737,120 bytes / 48% free. No model is installed;
these sizes match the preparation milestone. Full logs remain in `build/`.

## Model work checkpoint — 2026-11-19

Baseline reestablished on clean `main` at `f9546c1`: all six native targets pass;
`tools\idf.cmd build size` passes (890,992-byte binary, 645,008 bytes / 42% free,
IRAM 93,635 bytes, static DRAM 51,059 bytes). Hardware configuration also builds
(797,760 bytes); its only warnings concern temporary IDF activation cleanup.
Root `sdkconfig` SHA-256: `c6ea3a17eefc9794ba4335b8ceebe572ba7f0559ab85196bc65626b69760692f`.

At the earlier preparation milestone, browser policy blocked project and dataset
access. That access blocker is resolved by the newer checkpoint above. Public
research remains within five datasets/three models; two candidates were audited
without approving either for training. No trained application model exists.

Local implementation checkpoint: separate classification adapter; preserved and
strengthened FOMO metadata checks; central fine-grained/reject taxonomy; whole-
vector probability/margin rejection; physical model-validation gate off by default;
request-specific stale-result handling; metadata/missing-artifact tests; offline
COCO auditing/preparation and export checksum tools. Tests use synthetic fixtures
and fake SDKs, not trained weights. Acquisition is now complete. Studio import/training, real SDK component wiring
and vector tests await accepted data and an actual trained export; on-device
validation additionally requires a board.

Latest local milestone: `npm test` passes nine native targets, metadata negative
compile checks, absent-artifact CMake checks and three artifact-tool tests.
Four dataset-tool tests pass separately with Pillow 13.0.0. These tests are offline.
`tools\idf.cmd build size size-components` passes: **892,080 bytes**, an increase
of 1,088 bytes from this turn's baseline; **643,920 bytes (42%) remain**. Linked
image is 891,966 bytes; IRAM 93,635 and static DRAM 51,059 bytes are unchanged.
No weights are installed, so this is adapter infrastructure overhead, not a model
integration size. Preprocessing PSRAM allocations are 258,048 bytes at 96×96;
model arena, peak inference RAM and latency are unmeasured (AI_MODEL.md).
Root sdkconfig hash remains unchanged. No partition changes or physical tests.
The hardware/synthetic-camera regression also passes: **798,880 bytes** (`0xc30a0`),
737,120 bytes / 48% partition space free; physical arming gates remain closed.

Component-size analysis (bytes, default build, no generated model):

| Archive | Total | Static DRAM | Flash code | Flash data |
|---|---:|---:|---:|---:|
| main | 6,982 | 247 | 4,339 | 2,396 |
| vision | 4,072 | 3,105 | 935 | 32 |
| fsm | 2,737 | 0 | 2,513 | 224 |
| motor | 514 | 76 | 438 | 0 |

Full component output is retained in ignored `build/model-components.csv`.
Locally retained ignored artifacts: `.venv/` (Pillow tooling), native test
executables, IDF build outputs/logs/resource CSVs and prior audit backups under
`build/`, existing `node_modules/`, and original root `sdkconfig`. At that earlier milestone no dataset or
trained-model download was retained; the newer checkpoint lists current artifacts. Staged diff/credential/large-artifact checks
pass. The model work is a preparation milestone, not completed trained inference.

## Audit baseline — 2026-11-17

- Branch `main`, origin `https://github.com/brianteo929-ctrl/embedded-ai-cam-sorting-controller.git`, HEAD `db53f80`.
- Existing edits: `components/motor/{motor.c,CMakeLists.txt}` and `sdkconfig`. Originals retained locally under ignored `build/audit/`; the motor prototype is being extended. Local sdkconfig stays uncommitted.
- No repository AGENTS.md or firmware tests. `npm test` fails with “no test specified”; Node is an older upload/stream relay.
- IDF code: three-state periodic loop, one busy-wait motor on GPIO12/13/14, enabled on boot. No trigger, camera, inference, calibration, timeout, or fault handling.
- Arduino reference: OV3660-compatible AI-Thinker pin map, QVGA JPEG, AP `ESP32-CAM-MB`, MJPEG, and repetitive motor task. Not part of the IDF build.
- No Edge Impulse export, weights, dataset, or metrics. Website claims exceed implementation.
- Old `C:\Users\brian\esp-idf` is IDF 5.2; its export reported unavailable tools inside the sandbox. VS Code/build metadata select `C:\esp\v6.0.2\esp-idf` and its IDF 6.0 Python environment. The old and current toolchains must not share generated build files.
- Baseline: IDF 6.0.2 incremental build **PASS**, binary 144,800 bytes (`0x235a0`), 1 MiB app partition. Sandbox Windows DLL relocation error requires running outside this session's sandbox; installed tools work there. No reinstall/fullclean needed.
- No serial ports enumerated. Physical camera, motors, wiring, power, inference, and mechanics cannot be verified here.

## Implemented and locally verified

- Native IDF control/vision tasks, cycle-tagged queues, explicit UNHOMED/IDLE/CAPTURE/INFERENCE/ACTUATE/VERIFY_OPEN_LOOP/RESET/FAULT states, deadlines and latched recovery. No movement on boot, no assumed home, no automatic retry.
- Conservative three-bin policy rejects uncertainty and multiple objects. All nine deterministic mock scenarios feed the same production policy.
- Sequential two-axis RMT or simulation, bounded signed positions, symmetric period ramps, cancellation, and reference invalidation. Hardware output and its calibration/mock interlocks default off.
- AI-Thinker camera port with PSRAM, fresh-frame acquisition, bounded JPEG decoding and dimension checks, RGB crop/resize, mutex/frame ownership, snapshots and MJPEG on a separate image server.
- WPA2 AP at 192.168.4.1, fixed public development password, per-boot HTTP command token, bounded commands, status JSON, memory/stack/timing instrumentation. No embedded production credentials.
- External Edge Impulse interface/adapter and integration instructions; actual SDK/model unavailable. Adapter contract tested with a fake SDK only.
- GPIO/wiring, current-limit formulas, power qualification, mechanical bring-up, model workflow and learning strategy documented. Arduino/Node retained and marked historical.

## Previous milestone verification — 2026-11-17

| Check | Result |
|---|---|
| `npm test` / `python tools/test.py` | PASS: six native targets, warnings treated as errors |
| Core tests | category/threshold/ambiguity/invalid-result policy; FSM lifecycle, busy rejection, deadlines, rollover, stop/recovery; pulse limits/ramps; RGB crop/resize |
| Driver and camera contracts | PASS: real motor source with fake RMT, simulation backend, fresh-frame discard, mutex exclusion, allocation/get/decode failures, dimensions, independent JPEG copies |
| Model tests | PASS: nine deterministic mocks and fake-SDK adapter contract; **no real model validation** |
| `tools\idf.cmd build size` | PASS, ESP-IDF 6.0.2, ESP32, real camera + simulated motors |
| Default binary | 890992 bytes (`0xd9870`), 1500 KiB app partition, 42% free |
| Linker resource report | IRAM 93635 / 131072 bytes; static DRAM 51059 / 180736 bytes; total linked image 890870 bytes before bin padding |
| `tools\verify-hardware.cmd` | PASS: real RMT + synthetic camera, 797760 bytes (`0xc2c40`), 48% app space free; arming gates remain closed |
| `git diff --check` | PASS |
| Original root sdkconfig | SHA-256 compared with pre-edit backup: byte-identical |
| Physical / serial tests | NOT RUN: no COM ports enumerated; no repeat hardware attempts |

Logs and binaries are local under ignored `build/`. Resource figures are build/link evidence, not available runtime heap or proven stack margins. Runtime measurements are exposed in status for the bench operator.

Build repairs were evidence-based: selected the configured IDF 6.0.2 environment instead of inherited IDF 5.2; isolated the mixed old build cache; added explicit component dependencies; corrected IDF HTTP/IP APIs and its empty RMT configuration initializer. No tool reinstall or fullclean. Host test compilation caught and fixed a test-variable collision with the C library's `gets` symbol.

## Remaining blockers

| Area | Exact missing evidence / work |
|---|---|
| Software integration | Default and hardware-profile builds work locally. Actual exported EI SDK compatibility with IDF 6.0.2 cannot be checked until supplied; no firmware boot/network timing claims |
| Model/data | Browser access works. Both audited sources fail acceptance; original rights-cleared plate images, reject cases and object/session identity are needed (DATA_COLLECTION.md). Then train in existing project 1168582, export and verify exact metadata/checksum, held-out metrics and ESP32 profile |
| Hardware | USB/COM3 flashing, OV3660 initialization and PSRAM boot test now observed above. Client HTTP/JPEG verification pending. Driver IC/Rs, motor phase ratings, VREF, boot-pin levels, cooling and external supply remain unverified; no external motor wiring connected |
| Sensors | No validated object/home/limit sensors. Manual trigger/reference only; VERIFY is a timed settle, not feedback |
| Mechanical | Plate layout, gearing, microstep settings, reference marks, safe bin coordinates/path, release mechanism, load/holding behavior, repeatability and guarding |

The 12 V / 1 A adapter is not qualified for two unknown NEMA17 motors; both draw holding current after Arm even though stepping is sequential. NRF24L01 and rain sensor remain unused. Follow BRING_UP.md before enabling physical output.

## Git delivery

Implementation commit: `7227143` (`implement safe sorter pipeline`). Branch `main` and configured origin are retained as requested. The dependency-hygiene follow-up removes 709 previously tracked `node_modules` files and the generated root sdkconfig from the index only; their local copies remain intact. Original motor/config snapshots remain locally in `build/audit`. The final handoff records commit IDs and push verification; no force-push or history rewrite is used.
