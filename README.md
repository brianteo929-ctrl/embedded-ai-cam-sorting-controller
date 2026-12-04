# Autonomous Waste Sorter

ESP32-CAM controller for a manually triggered, two-axis waste-sorting plate. Native ESP-IDF 6.0.2 + FreeRTOS; camera/JPEG preview, conservative three-category decisions, explicit state machine, and asynchronous RMT step generation.

**Current status:** Camera capture and the disarmed inspection command are verified. A [raw TensorFlow Lite pilot](docs/TFLITE_INTEGRATION.md) now runs the separately downloaded model through Espressif's Apache-2.0 runtime, with arming prohibited. Its ESP32 build fits the existing partition. The restricted Edge Impulse C++ SDK remains unused. The [classification pilot](docs/MODEL_PILOT.md) trained on 12 original photos. The installed v1 has 25% correlated validation accuracy; a completed balanced-split continuation reached 50% on four views but missed paper and was not installed. Neither is suitable for sorting. Mock inference remains the default build. See [current evidence](docs/PROJECT_STATUS.md) for physical verification and remaining checks. This is a supervised open-loop prototype; the [portfolio concept](https://www.brianteo.dev/) describes the intended product.

## Build on this Windows machine

A [private three-category research baseline](docs/PRIVATE_RESEARCH_MODEL.md) now
uses a reviewed, licensed GD subset with grouped train/validation/test splits.
It reached 52.1% held-out int8 accuracy; battery recall and rejection failed
acceptance, so it has not replaced the board model. The installed pilot remains
unchanged. USB telemetry reports raw prediction, confidence, Invoke time and
memory. The [single-scene live check](docs/DEVICE_EVALUATION.md) is complete:
the operator's paper scene predicted `multiple_items` at 71.09%, with 924 ms
Invoke time and no bin selected. Real inference works; this model failed paper
recognition and remains unsuitable for sorting. No repeat run is required.
Keep motors and VMOT disconnected.

From Command Prompt in this repository:

```bat
tools\idf.cmd build
npm test
tools\idf.cmd menuconfig
tools\idf.cmd size
```

The helper activates **`C:\esp\v6.0.2\esp-idf\export.bat`**, including the IDF Python virtual environment. No separate `venv` activation is needed. Set `SORTER_IDF_PATH` to another **6.0.2** installation if necessary. The older `C:\Users\brian\esp-idf` installation is 5.2 and does not match the current configuration/tools. In PowerShell use `.\tools\idf.cmd build`.

The helper keeps the user's root `sdkconfig` intact and uses `build/sdkconfig.sorter`, `sdkconfig.defaults`, and the isolated incremental output folder `build/sorter`. First configuration downloads pinned official camera dependencies; subsequent builds are incremental. Do not routinely delete build folders or run fullclean. This Codex sandbox required out-of-sandbox toolchain execution because Windows returned DLL relocation errors; that was not a missing-tool installation.

Equivalent manual setup:

```bat
call C:\esp\v6.0.2\esp-idf\export.bat
cd /d C:\Users\brian\Documents\embedded-ai-cam-sorting-controller
idf.py -B build/sorter -D SDKCONFIG=build/sdkconfig.sorter build
```

With an identified board and validated power/wiring:

```bat
tools\idf.cmd -p COMx flash monitor
```

Replace COMx with the actual port. Do not flash the obsolete root build output. Defaults assume 4 MB flash and working PSRAM; verify those against the board first.

## Operation

For inference bring-up, use **Classify only - no motion** while unhomed/disarmed.
It captures and evaluates one frame without arming or issuing a motor move.
The current default backend still returns **mock** results. See
[inference-only bring-up](docs/BRING_UP.md#inference-only-check).

1. Read [wiring](docs/WIRING.md) and [bring-up](docs/BRING_UP.md). Keep VMOT disconnected for initial camera/UI checks.
2. Join `ESP32-CAM-MB` with the fixed development password **`sorter1234`**. It remains the same after resets. Open `http://192.168.4.1/`. This shared bench password is public in the source; HTTP command tokens are still generated per boot.
3. The initial state is UNHOMED. Arm, then Confirm zero only when both physical axes are at their reference marks (simulation requires the same workflow).
4. Select a deterministic mock scenario and Capture and sort. Single accepted objects follow move → open-loop settle → estimated return to zero. Ambiguous results do not move.
5. Stop disables torque and invalidates position. Clear fault returns to UNHOMED; arm and reference again. No sensor-driven homing is implemented.

The page displays the inference, motor and camera modes. Physical motion requires `SORTER_MOTOR_HARDWARE` and `SORTER_MOTION_CALIBRATED`; mock-driven physical bench tests additionally require `SORTER_ALLOW_MOCK_MOTION`, and real-model control requires `SORTER_MODEL_VALIDATED`. None is enabled by default. Example bin positions are not a validated mechanism design.

| Endpoint | Purpose |
|---|---|
| `GET /` | Controls and status |
| `GET /api/status` | JSON state, mode, fault, decision, estimated position, heap/stack/timing |
| `POST /api/command` | Plain command: arm, home, trigger, stop, recover; requires page token |
| `GET /capture` | Independent JPEG snapshot |
| `GET /stream` | Redirect to separate MJPEG server at port 81 |

Mock trigger suffixes: `trigger-recyclable`, `trigger-organic`, `trigger-hazardous`, `trigger-empty`, `trigger-low`, `trigger-unknown`, `trigger-multiple`, `trigger-conflict`, `trigger-error`. A 202 response means queued: inspect status for the actual result. The software Stop is not a hardware emergency stop.

## Verification and layout

```bat
python tools\test.py
python tools\test.py motor camera
tools\verify-hardware.cmd
```

Native tests compile the actual C/C++ modules with GCC/G++ (or CC/CXX overrides). They cover classification, FSM/deadlines/rollover/recovery, motion planning, hardware-driver contracts through fake RMT, simulated motion, all mock scenarios, camera ownership/failure paths and the EI adapter contract through a **fake SDK**. These are not physical tests or validation of a real trained model. The alternate IDF build compiles real RMT plus a synthetic camera, with physical arming gates still closed; it does not flash anything.

| Directory | Role |
|---|---|
| `main/` | Control/vision tasks, HTTP/AP, Kconfig |
| `components/fsm/` | Portable FSM, classification, motion planning, preprocessing |
| `components/motor/` | Sequential non-blocking RMT or simulated driver |
| `components/vision/` | Camera ownership, mock, separate EI adapters and raw TFLite pilot |
| `tests/`, `tools/` | Native regression and Windows IDF helpers |
| `PlatformIOfolder/`, `server/` | Historical Arduino and Node references; not production dependencies |

Image classification is selected for one centered item; FOMO remains a separate supported adapter. Raw pilot weights are locally installed under ignored `build/`; no model binary or SDK is committed. Browser access to the existing Edge Impulse project works. Two Roboflow candidates were audited; neither passed training acceptance. Battery boxes describe chemistry text, repeated objects cross splits, and the garbage source includes stock-watermarked images with unresolved upstream rights. Representative independent data is still needed. See the [audit](docs/DATASET_AUDIT.md), [capture procedure](docs/DATA_COLLECTION.md) and [raw-model build instructions](docs/TFLITE_INTEGRATION.md).

Collect full-frame JPEGs with `.venv\Scripts\python tools\data\capture.py`; it validates images, rejects duplicates and protects object/session splits and CSV writes. Run its offline tests with `.venv\Scripts\python tests\test_capture.py`. Read the collection procedure before choosing labels, IDs or splits; the capture computer must have a route to the board's AP.

For the first four-scene pilot, `tools\capture-pilot.cmd` guides each photo and
resumes incomplete scenes. It works offline while Windows joins the ESP32 AP;
reconnect normal Wi-Fi afterward. See [the collection guide](docs/DATA_COLLECTION.md) before starting. All
pilot images remain unreviewed training samples; this is not a full dataset.
The first pilot is complete: 12 saved images, three per scene. All pass integrity
checks, but handheld framing, clipping and low contrast prevent training
acceptance. See [the pilot review](docs/CAMERA_PILOT_REVIEW.md). A fixed camera
setup and one framing-check snapshot are next; originals are preserved.
Use `tools\framing-preview.cmd` for an offline snapshot window with a yellow
model-crop guide. Each **Take snapshot** click makes one guarded diagnostic;
**Finish** closes it before collection. No stream or motion controls are exposed.
If capture fails, use `tools\diagnose-camera.cmd` once to save a bounded status and
snapshot trace under ignored `build/camera-diagnostics/`. See the collection guide
before retrying; a closed connection alone does not identify the camera fault.

A [pretrained FOMO smoke test](docs/PRETRAINED_SMOKE.md) executes 38 source tensors
locally using licensed battery/cotton-bud TFLite weights. It is separate from the
firmware and does not demonstrate the three-category sorter or ESP32 inference.

Real label routing is centralized in `components/fsm/waste_labels.def`; reject classes and ambiguous probabilities never default to a bin. Thresholds remain provisional and real-model physical motion is gated off.

See [current evidence and blockers](docs/PROJECT_STATUS.md), [AI model/export workflow](docs/AI_MODEL.md), [bounded dataset selection](docs/DATASET_SELECTION.md), [dataset audit tools](docs/DATASET_AUDIT.md), and [architecture](docs/ARCHITECTURE.md). Real inference performance, calibrated positions, supply capacity, camera timing, motor behavior and successful waste delivery remain to be measured on the bench.
