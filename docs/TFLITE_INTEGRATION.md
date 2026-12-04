# Raw TensorFlow Lite pilot

**Verified 2026-12-03:** host vectors, firmware build, flash, on-device known-vector
inference and user-confirmed live-camera inspection completion. See the
[device report](reports/tflite_device_20261203.json). Prediction accuracy remains
unvalidated and no physical motor actuation is enabled.

The telemetry update records an actual on-device saved paper input as
`multiple_items` at 0.410156 confidence, 992 ms Invoke, with 98,636 bytes of arena
used. See [the new measured report](reports/tflite_telemetry_20261203.json).
The model remains unchanged. The [2026-12-04 live camera check](reports/live_telemetry_20261204.json)
also completed: operator-labelled paper predicted `multiple_items` at 0.710938,
924 ms Invoke, no bin selected. Camera inference is verified; paper recognition
failed and actuation remains prohibited.

This backend runs the existing project 1168582 deployment-v1 classification model
with an independently obtained runtime. It is an inference demonstration, not
an approved sorter model. `can_arm()` always rejects this backend, including in
simulation; hardware-enabled or model-validated compilation is also rejected.
Use **Classify only - no motion**. Keep motors and VMOT disconnected.

## License and provenance decision

The saved standard-TensorFlow-Lite C++ export was downloaded from Studio Deployment.
Its `model_metadata.h`, `model_variables.h`, and generated model source still
state that the SDK variation requires an active paid subscription. Switching from
EON to standard TensorFlow Lite did not remove that notice. The archive remains
unchanged in Downloads; none of its generated sources or SDK is compiled here.
See the archive checksum in [the original experiment](MODEL_PILOT.md).

The alternative uses the **separate raw int8 `.tflite` model downloaded through
the Dashboard**, and repository-authored adapter/preprocessing code. The
[Developer Plan](https://www.edgeimpulse.com/pricing) permits development, testing,
training, demonstrations and prototyping. The current
[Developer terms](https://www.edgeimpulse.com/legal/terms-of-service), sections
3.2 and 3.8, provide the basis for the account holder's local personal-prototype
use of the offered raw model and output. This is a scoped integration decision,
not a claim that the model is Apache-licensed, transferable, or freely
redistributable. The raw model stays ignored and is used under the active plan.
No subscription limit, access control, notice, or paywall is bypassed.

Runtime: [Espressif esp-tflite-micro](https://github.com/espressif/esp-tflite-micro)
**1.4.2**, registry component hash
`dfc88325b37855744c8a2da15f34ee6fe084e7a39ccdbfaac99cf063cd9d65c3`, source commit
`6368cd2ddebb72e047509ccbc529afc321e804b9`, Apache-2.0. ESP-NN **1.6.0** is pinned,
Apache-2.0, component hash
`8fbf80c68542745b9fe5b83f50f10c724b319fbb1e06becb78be7810ef54952a`.
Bundled TensorFlow and FlatBuffers notices are retained; KissFFT retains its
BSD-style notice. Managed sources and all third-party notices stay intact.
Apache runtime rights do not change the model's separate terms.

The restricted generated SDK is unnecessary for this path. If it is needed later,
ask Edge Impulse to reconcile its paid-plan header with Developer Plan deployment
rights before using it. No vendor clarification or corrected license is claimed.

## Reproduce the preparation

Keep Dashboard's raw int8 model, `X_training.npy` and `y_training.npy` from v1 in
`build/model-artifacts/ei1168582-pilot1`. Do not substitute a model trained after
the recorded version. Restore archived v1 artifacts or create a new reviewed
manifest for a new export. Do not extract the model from the restricted SDK as
a substitute for the separately downloaded artifact.

The [pinned manifest](../config/tflite_pilot_1168582_v1.json) defines exact checksums,
shape, int8 scales/zero points, label order, preprocessing, resource limits and
license basis. The input is `[1,96,96,1]`; outputs are probabilities in order
`background, multiple_items, paper, unknown`. Only paper has a bin mapping;
the other classes reject. Existing confidence/margin values are provisional,
not thresholds calibrated from this tiny pilot.

```bat
build\model-smoke-venv\Scripts\python tools\model\prepare_tflite.py --install build\tflite-model\sorter_model
tools\idf-tflite.cmd build size size-components
```

The existing host environment uses `ai-edge-litert==2.4.1`, `numpy==2.5.5`.
For a new environment install `tools/model/requirements-smoke.txt`; the optional
JPEG comparison also uses `Pillow==13.0.0`. Preparation verifies all hashes,
actual tensor metadata and operator versions, executes 12 saved input vectors,
and checks the known output digest. It refuses to overwrite an installed model
or write generated components outside ignored `build/`. Generated C++ arrays
contain only the separately downloaded binary and a pinned known test vector;
they include `MODEL_PROVENANCE.json`, not restricted SDK source.

Model operators are int8 Conv2D v3, DepthwiseConv2D v3, Mean v2,
FullyConnected v4 and Softmax v2. The adapter registers only these five operations,
verifies the FlatBuffer/schema, single input/output, shape, type, quantization,
labels, rejection labels and memory bounds. Initialization must also pass the
embedded known-vector inference with at most one int8 output step difference
from the host reference. Failure prevents controller startup. No runtime fallback
to mock or a default bin occurs.

The real-model helper uses `build/tflite`, `build/sdkconfig.tflite`, a separate
dependency lock and an explicitly added local model component. The default
`tools/idf.cmd` continues to build mock inference without model artifacts. The
root `sdkconfig`, partition table and default backend are preserved. Do not run
different build profiles concurrently: ESP-IDF manages their common
`managed_components` cache. Reconfiguration restores a profile's pinned dependencies.

## Preprocessing and ownership

Existing camera ownership is unchanged: acquire JPEG with exclusion, decode into
230,400-byte RGB888 PSRAM storage, return the framebuffer, center-crop/resize into
a 27,648-byte RGB buffer, then run inference on the single vision worker.
Compressed JPEG never enters the model. The independent adapter converts RGB to
normalized BT.601 luma, rounds by the model's input scale, adds the zero point and
clamps to int8. This matches the formula in the
[Studio Image processing implementation](https://github.com/edgeimpulse/processing-blocks/blob/ba8108d8427ede9d8098808f283d95e0f7d610b8/image/dsp.py).
No Edge Impulse DSP source is compiled.

```bat
build\model-smoke-venv\Scripts\python tools\model\check_preprocessing.py
```

The comparison loads each original JPEG with Pillow and executes the actual C
crop and quantization code. All 12 match an independent grayscale/quantization
reference exactly. Mean absolute difference from saved Studio normalized features
ranges **0.0009443–0.0025898**. JPEG decoding/resizing is not bit-identical; the
report records maximum errors, quantized mismatches and saturation. This is not
an acceptance threshold or evidence of domain accuracy. Firmware uses esp_jpeg,
so camera-domain evaluation remains necessary.

The model's calibration range also clips sufficiently bright pixels: input
scale 0.0026060438 with zero point -128 covers only about 0–0.665. This reflects
the dim, tiny training batch. Clamping is deterministic and tested, but does not
fix insufficient representative data. A future properly lit dataset is required
before training a deployment candidate.

No model buffers are shared with HTTP preview. Cancellation/reset invalidates
cycle IDs; late completion is discarded. Inference cannot enable the motor
backend or bypass control timeouts. The interpreter/arena persist for the app
lifetime and only the vision task invokes the model after initialization.

## Training continuation and remaining boundary

The second run kept the same architecture and hyperparameters while correcting
the empty-paper validation coverage with a predeclared balanced 8/4/0 split.
Studio job **57015220** failed before any epochs with an internal worker
authentication error (exit 1). After successful feature regeneration, continuation
job **57017254** completed with the same settings. The int8 candidate reached
50% on four correlated validation samples but missed paper (recall 0/1), so it
was archived without installing or flashing it. Host inference on the four
downloaded validation vectors reproduces Studio's confusion matrix. Its weights
have SHA-256 `0010c37438d2376fa2bf51ad70140cbce263491d0a0120ecd1f76977c3528dd8`;
the installed artifact remains the separately pinned v1. This local experiment
2 has no new Studio deployment version. See [metrics and hashes](reports/model_pilot_1168582_balanced.json).
Do not retrain repeatedly against these 12 correlated images or invent a held-out
test set. Further model improvement needs representative, independently grouped data.

The v1 model still has only 25% internal validation accuracy and no organic or
hazardous training examples. Known-vector success verifies execution; it cannot
validate physical sorting, confidence thresholds, general unknown rejection or
hazardous recall. All actuation remains prohibited in this backend.

## Linked and measured resources

Firmware with prediction telemetry: **1,311,392 bytes**, versus the **893,312-byte**
mock baseline; **224,608 bytes (14.62%)** remain in the unchanged 1,536,000-byte
application partition. Telemetry adds 592 bytes to the prior raw-pilot binary.
IRAM **93,651**, static DRAM **51,443** bytes. Raw weights are **300,848** bytes;
the linked model component, including a known input vector and labels, is
**310,088** bytes. TFLM contributes **57,025** flash bytes and ESP-NN **17,758**.
These are linked component sizes, not Studio's estimate.

On the actual ESP32 at its unchanged **160 MHz**, one startup test-vector invoke
took **991 ms**; arena use was **98,636 bytes** within **196,608 reserved PSRAM
bytes**. Camera buffers add **258,048 bytes**, for **454,656 bytes reserved** by
these buffers plus arena. This subtotal excludes framebuffer, tasks, HTTP and
other runtime allocations. Boot free internal RAM **127,995**, free PSRAM
**3,717,292** are snapshots. Total peak inference RAM and end-to-end latency are
not established. The earlier Studio estimate was 984 ms model + 15 ms DSP at
240 MHz; it is not substituted for actual device timing.

The phone user confirmed a live paper-image request completed without a fault
and remained disarmed. They did not provide its label, confidence or timing;
do not infer correct paper recognition from successful pipeline completion.
