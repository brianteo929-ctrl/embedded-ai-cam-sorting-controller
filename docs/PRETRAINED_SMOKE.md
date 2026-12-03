# Pretrained inference smoke test

## Result and scope

2026-12-02: acquired and executed an existing **FOMO MobileNetV2 0.35** model.
The original [GARBAGE project 337762](https://studio.edgeimpulse.com/public/337762/live)
declares **Apache-2.0**, 96x96 RGB, fit-shortest-axis resize, and two labels:
`battery` and `cotton bud`. The user explicitly approved an exception to the
single-project rule solely for cloning/export/testing. Private clone
[1181130](https://studio.edgeimpulse.com/studio/1181130),
`waste-inference-smoke-337762`, is separate from main project **1168582**.

No retraining was performed. Clone restore job 57006388 completed successfully.
Impulse 1 / learning block 5 supplies the original quantized TFLite weights.
The C++ export is deployment v3, generated with Studio 1.98.5.

All **38 preprocessed source test vectors** execute locally with Google's
Apache-2.0 [LiteRT](https://pypi.org/project/ai-edge-litert/) 2.4.1 reference CPU
kernels. Input/output shapes, signed-int8 quantization, finite probabilities and
softmax sums pass. The output tensor hash is pinned for reproducible host checks.
This checks the original model's execution; it does not test JPEG decoding,
camera preprocessing, centroid grouping, the firmware adapter, ESP32 execution,
motor routing, or real-world model accuracy. The reference checksum was generated
by this host runtime, not supplied as an independent Edge Impulse golden output.

This candidate cannot perform the three-category sorter task: recyclable and
organic classes are absent, cotton bud is unmapped, and unknown/empty/multiple-item
rejection is unvalidated. Existing project, label and FOMO metadata checks remain
unchanged. No model was installed into the firmware and no physical actuation was
enabled. Classification remains the full-application baseline.

The source export declares a 0.5 detection threshold; that is not a validated
sorter threshold. The host tool makes no bin decision. Firmware's provisional
80% confidence, classification margin and disabled model-validation gate remain
unchanged; unknown/unmapped labels never gain a fallback bin.

## Actual artifact and compatibility

The raw TFLite file is **56,616 bytes**. SHA-256:
`f11e84419c62c6887666201923e233f1f78f61b990ea9b4be6b60ba4e394352c`.
Artifact lengths, checksums and tensor contracts are in
[`config/pretrained_smoke_337762.json`](../config/pretrained_smoke_337762.json).
That smoke-test manifest is deliberately not an application release manifest.

| Property | Observed value |
|---|---|
| Input | int8 `[1,96,96,3]`; normalized RGB / 0.003921568859368563 - 128 |
| Output | int8 `[1,12,12,3]`; scale 1/256, zero point -128 |
| Output channel order | `_background`, `battery`, `cotton bud` |
| Builtin operators | CONV_2D v3, DEPTHWISE_CONV_2D v3, PAD v2, ADD v2, SOFTMAX v2 |
| Host runtime | ai-edge-litert 2.4.1, NumPy 2.5.5, reference CPU kernels, one thread |
| Source test inputs | 38 x 27,648 float32 RGB features in [0,1] |
| Source test annotations | 17 battery objects, 21 cotton-bud objects; boxes within 96x96 bounds |

Successful desktop execution does not establish TensorFlow Lite Micro operator
compatibility, arena placement or ESP-IDF 6 compatibility. Those need a separate
runtime integration/build and known-vector comparison.

## Studio evaluation and resources

Ran **Deployment -> Run model testing** on the clone's existing source test set.
No samples were moved or added. Studio reports **89.47%** for int8 and float32.
Its downloadable int8 metrics contain the following spatial-grid class report:

| Class | Precision | Recall | F1 | Grid support |
|---|---:|---:|---:|---:|
| battery | 1.0000 | 0.8947 | 0.9444 | 19 |
| cotton bud | 0.9583 | 0.9583 | 0.9583 | 24 |

Non-background aggregate F1 is 0.9524. The confusion matrix is
`[[5428,0,1],[2,17,0],[1,0,23]]`, ordered background/battery/cotton bud.
Support sums to 5,472 spatial cells (38 x 12 x 12); it is **not** 5,472 independent
images or 43 physical objects. The reported headline percentage and grid metrics
are different measures. Do not reinterpret the grid misses as a measured count
of hazardous objects missed by the sorter. Original train/test object identity,
near duplicates and split leakage have not been audited; there are no verified
ESP32-CAM, unfamiliar-item, empty-plate or conflicting-item evaluation sets.

The clone target is ESP-EYE / ESP32 240 MHz, custom name AI-Thinker ESP32-CAM
smoke test, 0.5 MB RAM/ROM budgets and 1000 ms. The unchanged int8 EON profile is:

- 15 ms image processing + 1,484 ms inference = **1,499 ms**, above the target.
- 239.5K peak RAM and 78.2K flash, as displayed by Studio.
- Generated EON source declares a 235,200-byte generic tensor arena; its metadata
  separately declares a 289,580-byte largest TFLite arena. Neither is a measured
  peak for this firmware, nor a validated arena for a separate TFLite Micro build.

These are EON estimates, not measurements from our raw-model LiteRT test or board.
The actual board configuration remains **160 MHz**. No CPU, sdkconfig or partition
change was made. Firmware remains the prior 892,368-byte build with 643,632 bytes
free. Installed model flash contribution remains zero; final runtime/flash/PSRAM
and physical latency are unknown. No model optimization or new training experiment
was justified for this incomplete two-label demo.

## License boundary

The public project's Apache-2.0 declaration covers its original third-party model
and test data. Edge Impulse's [terms, section 3.14](https://www.edgeimpulse.com/legal/terms-of-service)
state that public projects are licensed by their creators. Their SDK-assets
definition separately excludes models from third-party public projects.

The newly generated `model-parameters/model_metadata.h` and
`tflite-model/tflite_learn_1181130_5_compiled.cpp` instead carry an explicit active
paid-subscription notice. The SDK's general Clear BSD file does not override
file-specific notices. Subscription eligibility for those generated files has
not been established, so **the C++ export was not extracted, compiled, installed
or redistributed**. No notices were stripped. The local test uses the separately
downloaded original TFLite weights and Google's runtime, with no generated EI SDK
source. Clarify the generated-file license with Edge Impulse before using that
export; no purchase is needed for the host test already completed.

The inspected C++ archive is 6,104,398 bytes, SHA-256
`4df4b96c0b115059d1c0a9cc77ff25d6b02f957dec6bc212e6599d0ed0affb80`.
Its generated compiled-model source has SHA-256
`c77600a4effdb916180c0e319ef3659c0ef87998a0fcb1a71d3b135113dc02eb`.
Retain downloaded originals locally for review; do not commit archives, weights,
test data, generated sources, private download URLs or authentication material.

## Reproduce locally

In clone 1181130's Dashboard, use **Download block output** for:

1. Object detection model -> TensorFlow Lite (int8 quantized): `model.tflite`.
2. Image testing data -> NPY: `X_testing.npy`.
3. Image testing labels -> JSON: `y_testing.json`.
4. Object detection model -> Model evaluation metrics: `studio_metrics.json`.

Place those files in ignored `build/model-artifacts/ei1181130-v3/`. The checksums
must match the manifest; a newly evaluated or retrained artifact needs explicit
review and a new version. No API key is required in the local commands:

```bat
py -3.14 -m venv build\model-smoke-venv
build\model-smoke-venv\Scripts\python -m pip install --only-binary=:all: -r tools\model\requirements-smoke.txt
build\model-smoke-venv\Scripts\python tools\model\smoke_tflite.py
build\model-smoke-venv\Scripts\python tools\model\test_smoke.py
```

Environment setup needs internet once; the actual test is offline. It validates
artifact sizes/hashes before loading the NPY file with pickle disabled. Reports
go to ignored `build/pretrained-smoke-report.json`. It never contacts the camera,
serial port, HTTP controls or motors. The generated-fixture native tests continue
to run without model artifacts, this environment, internet or private credentials.

The six optional integration checks cover actual inference, missing artifacts,
wrong model checksum, wrong tensor metadata, changed reference outputs and
rejection of an application-purpose manifest.

Next useful application work: collect/review actual plate images using
[the camera pilot](DATA_COLLECTION.md), then fine-tune the selected compact
classification backbone in project 1168582. The pretrained detector's two labels
and latency limit remain even after host execution succeeds.
