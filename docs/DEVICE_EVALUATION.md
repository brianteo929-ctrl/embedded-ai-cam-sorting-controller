# Disarmed on-device inference checks

## Live telemetry result - 2026-12-04

The requested paper scene completed on firmware `7a57e22`. The
[saved report](reports/live_telemetry_20261204.json) records:

| Measurement | Observed value |
|---|---:|
| Predicted label | multiple_items |
| Confidence | 0.710938 (71.09%); no tied top score |
| Decision / bin | unknown_label / none |
| Model Invoke | 924 ms |
| Adapter inference, including quantization and logging | 953 ms |
| Capture/resize | 248 ms |
| Capture + inference subtotal | 1,201 ms |
| Arena used / reserved | 98,636 / 196,608 bytes |
| Internal free / largest block / lifetime minimum free | 131,831 / 47,104 / 122,083 bytes |
| PSRAM free / lifetime minimum free | 3,717,292 / 3,717,292 bytes |

The controller returned to unhomed without a fault; arming remains prohibited
and motors simulated. Real camera inference is demonstrated, but the model
failed to recognize the operator-labelled paper scene. `multiple_items` is a
reject class, so `unknown_label` correctly selected no bin. This single example
does not estimate accuracy; no paired image was saved to independently audit the
scene. The integration milestone is complete; no unchanged repeat is requested.

## Prediction and memory telemetry

The current firmware reports raw predicted label, probability and tied-top flag
separately from the safe bin decision. USB also records Invoke-only milliseconds,
arena used/reserved bytes, internal free/largest/minimum-free and PSRAM
free/minimum-free counters. Counters are read after Invoke; minima cover the
application lifetime, not an isolated inference peak. Pipeline `inference_ms`
also includes quantization and telemetry logging.

The [2026-12-03 device report](reports/tflite_telemetry_20261203.json) measured a
saved paper input: `multiple_items`, probability 0.410156, 992 ms Invoke, arena
98,636 bytes used / 196,608 reserved. The board remained disarmed. This is an
on-device known-input test, not a fresh camera result or an accuracy claim.

Use `tools\evaluate-device.cmd --boot-only` to record only the automatic saved
input test. Use `tools\evaluate-device.cmd --scene paper` for one live paper
scene; omit `--scene` for all four scenes. No new photos or training are required.

## Recorded run

Completed 2026-12-03 on installed model `1168582/1/raw-tflite/45ae5ffcdab4`.
All four cycles returned to unhomed without a recorded fault; each chose no bin.

| Operator scene | Firmware decision | Capture/resize ms | Inference ms | Expected policy |
|---|---|---:|---:|---|
| Empty view | ambiguous_scores | 259 | 940 | Reject: matched |
| Paper | unknown_label | 238 | 945 | Accept to recyclable: missed |
| Paper cup | unknown_label | 241 | 940 | Reject: matched |
| Paper and cup | unknown_label | 264 | 938 | Reject: matched |

`unknown_label` also covers known reject classes (`background`, `unknown`,
`multiple_items`) mapped to no bin. It does not mean the model specifically
predicted the `unknown` class. The logged evidence does not identify the winner
or its probability. Three policy matches out of four are **not** a model-accuracy
claim: rejecting every image includes rejecting the one accepted-class example.
The operator supplied scene identities; no paired image audit was performed.

Capture plus inference was 1,181-1,202 ms. These are measured pipeline subtotals,
not phone response times or worst-case guarantees. The 938-945 ms inference values
include adapter processing and are distinct from the startup known-vector invoke.
See [observations and provenance](reports/live_inference_20261203.json).
The integration check is complete; keep arming blocked and improve the data/model.
The newer single-scene check adds previously unavailable raw prediction and
memory measurements; it does not repeat dataset collection or validate accuracy.

## Procedure

Run `tools\evaluate-device.cmd` on this Windows computer with the ESP32 connected
by USB (COM3 by default; override with `--port COM4`). The helper uses the existing
ESP-IDF Python environment, pyserial and esptool. It does not install dependencies.
For another installation, set `SORTER_SERIAL_PYTHON` to its Python executable.

Keep motors and VMOT disconnected. The current TFLite pilot firmware prohibits
arming, including simulated arming. This is an observation workflow, not sorting
approval or a new training-image collection session.

The helper deliberately restarts the board once, with DTR released so normal
flash boot is selected. It verifies camera initialization, the exact installed
model identity, known-vector self-test, unhomed/disarmed/unreferenced startup and
simulated motors. A wrong backend/model or incomplete startup stops the check.
Close any other serial monitor first. After this restart, reopen the phone page
to refresh its per-boot command token.

1. Leave the **laptop on its normal internet Wi-Fi**. Its USB connection reads
   results; it does not need to join the ESP32 network.
2. On the **phone**, join ESP32-CAM-MB and open `http://192.168.4.1/`. Close camera
   preview. Leave Arm and Capture and sort untouched.
3. Follow the terminal prompts: empty view, paper alone, paper cup alone, then
   paper and cup together. The pen is not needed. Keep the scene still during
   each inference; this check does not require repeating the earlier framing work.
4. For each scene, press Enter in the laptop terminal, then tap **Classify only -
   no motion** once on the phone when the terminal says NOW. The result saves
   automatically. The next prompt waits until you are ready.

Ctrl+C or `q` at a scene prompt ends the run and retains completed observations.
There is a five-minute wait for the phone request, then a 45-second bound for
capture/inference completion. There are no automatic retries. A reset, fault,
cancelled/out-of-order cycle, USB failure or unexpected activity stops recording.
Do not click classification between prompts or double-click it. Stopping this
host logger does not cancel a request already running on the board; the firmware
still completes its disarmed path or enforces its own timeout.

Results are atomically saved in ignored
`build/device-evaluation/<UTC timestamp>/report.json`, including startup evidence,
operator-provided scene, cycle, decision, bin, label, probability, tied-top flag,
capture/pipeline/Invoke milliseconds and memory counters.
Only allowlisted parsed fields are stored; raw serial logs, Wi-Fi passwords and
HTTP tokens are not retained. The logger refuses live recording if the new
telemetry is missing. Old archived reports retain their null prediction fields.

`status=complete` means the requested observations were recorded, not that the model
passed. `decision_matches_scene_policy` checks paper accepting to recyclable and
the three other scenes rejecting to no bin. It is a supervised observation, not
an independent accuracy estimate or evidence of general unknown rejection. A
low-confidence rejection can be safe yet unhelpful; inspect the individual result.
Four scenes cannot calibrate thresholds, evaluate hazardous recall or authorize
motion. Preserve the current 80%/10-point settings and arming prohibition.

The parser matches the existing controller's transition order: capture is logged
before its cycle counter increments, and results are recorded only after the
same cycle returns from inspect inference to unhomed. No UART commands, HTTP
commands, Wi-Fi changes, firmware changes or flashing are performed by this tool.
