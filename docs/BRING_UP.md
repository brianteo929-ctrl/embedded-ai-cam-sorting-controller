# Hardware bring-up and acceptance

A new [three-category research baseline](PRIVATE_RESEARCH_MODEL.md) has completed
host/Studio evaluation and failed the acceptance check. It has not replaced the
installed pilot. No physical step is needed for this milestone; keep motors/VMOT disconnected. Historical
measurements below must not be attributed to the new model.

For guided live decisions and timing, use the [USB evaluation helper](DEVICE_EVALUATION.md).
It keeps the laptop online, reads the current real pilot over COM3 and guides
phone-triggered checks while arming remains prohibited.

Current stage: camera capture has been demonstrated and the 12 saved pilot photos
have completed a [classification workflow experiment](MODEL_PILOT.md) in Edge Impulse.
The pilot remains unsuitable for sorting. An independent
[raw TFLite integration](TFLITE_INTEGRATION.md) avoids the unused restricted SDK
and has a verified build with motor simulation and an unconditional arming block.
Further framing checks are not required for this stage. Check
[current status](PROJECT_STATUS.md) for the installed firmware and actual device
evidence; the later procedures are not a request to repeat completed checks.

## Real-model inference-only procedure

**Completed 2026-12-03:** the 1,310,800-byte raw-model image was flashed to COM3
with verified hashes; the startup known-vector test passed in 991 ms. The user
also confirmed one live paper-image inspection returned ready/no-fault/disarmed
on the phone. The subsequent [four-scene USB evaluation](DEVICE_EVALUATION.md#recorded-run)
completed with all scenes rejected to no bin, including paper. Live inference
took 938-945 ms and each cycle returned to unhomed without a recorded fault.
This verifies execution, not model suitability. Do not repeat flashing or
collection merely to reconfirm this milestone. The procedure below
documents how to bring up subsequent verified versions.

1. Keep USB as the board supply, with external motors/drivers/VMOT disconnected.
2. Prepare the pinned artifact and run `tools\idf-tflite.cmd build size` as
   described in the integration guide. Check all physical-motion gates are off.
3. Identify the CH340 port, then flash only `build/tflite` using
   `tools\idf-tflite.cmd -p COMx flash monitor`. Preserve the default mock image
   in `build/sorter` for rollback. Never flash the hardware-regression profile.
4. Before any camera inference, require the serial `Known-vector self-test PASS`
   message, model `1168582/1/raw-tflite/45ae5ffcdab4`, backend
   `tflite_classification_pilot`, camera initialization OK, simulated motors and
   disarmed/unhomed state. Self-test failure prevents controller startup.
5. On the phone connected to ESP32-CAM-MB, reopen `http://192.168.4.1/` to refresh
   the page/token. Close preview, then use **Classify only - no motion** once.
   Confirm `result_ready=true`, `vision_busy=false`, no fault, and both
   armed/referenced false. Record capture/inference time and memory fields.
   A rejected/incorrect pilot prediction is expected to remain non-actuating.
6. Check empty, paper, cup and paper-plus-cup without enabling Arm or sorting.
   Record actual results rather than assigning accuracy from a few observations.
   Stop/cancellation and stale-result behavior have native tests; device checks
   remain separate. A known-vector pass does not validate camera-domain accuracy.

## Inference-only check

The 2026-12-03 firmware adds **Classify only - no motion**. Default and hardware
regression builds pass. The default image was flashed to the identified CH340
on COM3 with hash verification; hardware-regression output was not flashed.
Keep motors, drivers, VMOT and external power disconnected for this stage.

**Completed on the phone on 2026-12-03:** cycle 1 returned a ready mock result in
the disarmed/unhomed state, with 308 ms capture/preprocessing and no fault.
See [the observation](reports/inspection_phone_20261203.json). No repeat of this
mock check is needed; the steps below document the workflow for future builds.

After a normal boot:

1. Join the board's AP and open `http://192.168.4.1/`. Check `inference=mock`,
   `motors=simulated`, `camera_ready=true`, `state=unhomed`, `armed=false` and
   `referenced=false`. Do not press Arm, Confirm zero or Capture and sort.
2. Close other preview clients. Click **Classify only - no motion** once.
   This button also closes its own preview. No object-placement or framing
   approval loop is needed to test this command.
3. The successful request returns to `unhomed` with `inference_only=true`,
   `result_ready=true`, `vision_busy=false`, both arm/reference flags false,
   and a new `cycle`. `capture_ms`, `inference_ms`, `decision`, `bin` and
   `confidence` describe that result. Even `decision=accept` does not move.
4. Mock mode uses the selected mock scenario, regardless of image contents.
   This verifies the command/capture workflow, not recognition or accuracy.
   A future licensed real-model build uses the same button and reports its
   actual backend/model identity; do not describe a mock result as real inference.
5. Stop, capture/inference timeout or model failure invalidates `result_ready`,
   clears the selected bin and enters fault. Late results cannot overwrite it.
   Clear fault is blocked until outstanding vision work returns. Diagnose a
   reported failure before retrying; do not arm to bypass a disabled button.

The command is `inspect` on the existing authenticated `/api/command` POST route;
the page supplies its per-boot token. Mock builds also accept `inspect-SCENARIO`.
`inference_only` describes the most recent request mode, and `result_ready`
identifies a completed current result, not deployment approval. The same camera
ownership, vision task, thresholds and cancellation guards serve both modes.
The inspection states cannot emit arm, reference, sort or return actions.

## Earlier board observations

USB-only bring-up was observed on 2026-11-20 using CH340 on COM3 (this session's
port, not a universal default). Flash writes verified automatically. The board
reported ESP32-D0WD-V3 revision 3.1, 4 MB flash, 8 MB PSRAM with 4 MB mapped,
PSRAM memory test OK, and OV3660 camera initialization `ESP_OK`. A bounded
25-second boot observation showed no brownout, watchdog or repeated reset.
Two startup `NO-SOI` JPEG-marker warnings remain recorded. The user confirmed
fresh `/capture` images, and a 2026-12-02 host check subsequently saved and decoded
one 320x240 JPEG. Its contents were inspected; lighting/sharpness need improvement
before accepting a training collection. See PROJECT_STATUS.md for the checksum.
Do not change pins or sensor settings solely
because of the earlier OV3640 probe mismatch before OV3660 detection.

Serial confirms mock inference, simulated motors, unhomed/disarmed/unreferenced
state, AP startup and HTTP listeners on 80/81. The user reports phone access and
images changing correctly when paper is placed and removed. All external wiring,
drivers, motors, VMOT, buck and 12 V supply
remain disconnected per the user.
Do not proceed to the motor steps below during this camera-only stage.

On 2026-12-02 a serial-observed boot detected OV3660 but failed a camera register
write after an I2C bus timeout; HTTP status correctly reported `camera_ready=false`.
A full USB power cycle without a serial reader then restored `camera_ready=true`
and a 250 ms host snapshot operation. This is one successful recovery, not an
identified electrical root cause or proof of sustained reliability. Opening a
serial port can reset this adapter/board; record that intervention when comparing
results. If initialization fails again, retain evidence and inspect the USB power
path and camera connection with power removed before proposing driver changes.

Next: connect a phone to `ESP32-CAM-MB` using the fixed development password
`sorter1234`. It survives resets. Serial monitoring remains available through
`tools\idf.cmd -p COM3 monitor` (115200 baud, exit with Ctrl+]). Retain the
connection despite its lack of internet, and inspect `/`, `/api/status`, then
`http://192.168.4.1/capture`. Report modes, state and whether a current image
appears; do not send page HTML containing its command token. Do not press Arm,
Confirm zero or Capture and sort. The snapshot endpoint needs no motion command. Optional preview
uses port 81; close it for collection. Keep the development computer's internet
connection until a separate, explicit network handoff for host capture.

For a failed host capture, run `tools\diagnose-camera.cmd` with Windows on the AP
and preview tabs closed. It checks status and one JPEG without motion or reset,
then saves evidence under `build/camera-diagnostics/`. Follow DATA_COLLECTION.md;
do not repeatedly restart collection or change camera settings without evidence.

The remaining acceptance steps are **pending unless recorded above or in
PROJECT_STATUS.md**. Use ordinary harmless test objects only.

1. Disconnect motors and VMOT. Inspect the possibly damaged ESP32-CAM and buck. Measure buck output at 5.0 V with correct polarity before connecting it. Check the board's flash/PSRAM capacity and actual sensor (history says OV3660; older README said OV2640).
2. Use the MB/USB interface alone for logic power. Run `tools\idf.cmd -p COMx flash monitor` with the observed port, GPIO0 low for upload and released for reset as the adapter requires. Firmware is in `build/sorter/`, not the old root build output. Never select a guessed COM port.
3. Confirm PSRAM/camera initialization and the `WEB` log. Join `ESP32-CAM-MB` using **`sorter1234`**. Open `http://192.168.4.1/`. Expect UNHOMED, simulated motors, mock inference, camera JPEG. Confirm `/capture` and the optional preview on port 81. Close preview while comparing inference images.
4. With motor wires still disconnected, Arm → Confirm zero → Capture and sort. Test each of the nine mock scenarios. The first three should complete the estimated move/settle/return cycle; empty/low/unknown/multiple/conflict should remain at zero; error should latch FAULT. Repeat trigger during motion: it must be rejected, not queued into a later cycle. Stop during capture/motion must invalidate reference; clear fault must return to UNHOMED. No physical position verification is claimed.
5. Test camera failure with power off before unplugging the ribbon; on next boot the UI should report camera unavailable and refuse arming. Verify watchdog/brownout logs and boot pin levels. Do not hot-plug a camera ribbon.
6. Follow WIRING.md: confirm IC and carrier orientation, coil pairs, sense resistors, phase ratings, external pull resistors, capacitor polarity and VREF. Start with one disabled driver and no motor, then power down and attach one unloaded motor. Use a common ground and isolated logic/USB power arrangement. Establish a readily accessible motor-power disconnect.
7. Configure the physical motor backend with extremely small, mechanically safe test coordinates and slow periods. The firmware additionally requires calibrated-motion and mock-motion bench acknowledgments. Begin with only one driver's VMOT powered; keep the other disconnected from VMOT. Check boot remains disabled and arming enables holding without unexpected rotation. Do not force an energized shaft.
8. Verify STEP/DIR/ENABLE polarity and pulse counts with a scope/logic analyzer if available. A multimeter cannot validate pulse timing. Confirm direction, cancellation and estimated return under no load; then test the second axis separately. Attach/change motors only with power removed and capacitors discharged. A4988/DRV8825 carrier swaps require rewiring review.
9. Measure adapter current/voltage and driver/motor temperatures with both enabled, then moving sequentially. Both hold current after Arm. Qualify or replace the 12 V / 1 A supply before coupled motion. Confirm no brownouts or missed steps under the real plate load.
10. Establish physical zero marks, steps/revolution, microstep settings and gear ratio. `pulses = angle / 360 × full_steps_per_rev × microstep_factor × gear_ratio`. NEMA17 is a frame size, not proof of 200 steps/rev. Set each bin's two coordinates and axis bounds. Verify the sequential path, return path, holding requirements and settling time. Default coordinates are examples. A physical release/ejection mechanism and its timing remain mechanical work.
11. Add the actual exported model using MODEL_INTEGRATION.md. Test held-out images and live harmless objects with simulated motors. Record accuracy/confusion, false accepts, capture/preprocess/inference latency, free internal RAM/largest block/PSRAM and stack margins. Only enable model-controlled physical output after those checks.
12. For unattended operation, add real home/limit/object sensors and electrical stop circuitry, then implement measured homing and verification. Until then, this is a manually triggered open-loop prototype requiring supervision and re-reference after every fault, slip, reset, or loss of torque.

## Inference-only session after a verified export is installed

Before training, follow [DATA_COLLECTION.md](DATA_COLLECTION.md) for owned images
of the actual plate, including rejection cases. Browser access is available; the
current blocker is accepted training data, not a serial device or login. Camera
collection can use the existing mock-inference build with VMOT disconnected.

1. Keep **VMOT disconnected**, `SORTER_MOTOR_HARDWARE=n` and
   `SORTER_MODEL_VALIDATED=n`. Follow AI_MODEL.md to install/select the adapter.
   `tools\idf.cmd build size` must pass before flashing.
2. Identify the serial port; use `tools\idf.cmd -p COMx flash monitor`. Record the
   logged backend/project/deployment version, PSRAM and camera status.
3. Join the AP with `sorter1234`; open `http://192.168.4.1/`. Confirm simulated
   motors. Compare a color chart and crop grid from `/capture` with Studio's input.
   Close the port-81 stream for repeatable capture/inference timing.
4. Collect snapshots into ignored `captures/SESSION/` with object/session metadata.
   Reserve whole objects/sessions for test. Include empty plate, unfamiliar harmless
   objects, pairs, orientations and lighting changes, and safe special-waste
   replicas. Do not stage damaged batteries, pressurized cans or broken lamps.
5. Arm → Confirm zero → Capture and sort with simulated motors. Record decisions,
   capture/inference times, heap/largest block, PSRAM and stack margins. Compare
   probabilities in known-vector tests. Confirm negatives reject and errors fault.
   Evaluate held-out camera sessions without tuning thresholds on them.
6. Stop during capture/inference; confirm late results cannot change the fault.
   Recover only after vision returns, then re-arm/reference. Reset must return
   UNHOMED with no automatic trigger. Keep physical output disabled until model,
   power and mechanical acceptance pass; classification does not prove item count.

## Acceptance record to fill on the bench

The installed raw pilot remains disarmed-only. Its four-scene evaluation is
already recorded in [DEVICE_EVALUATION.md](DEVICE_EVALUATION.md). The separately
[benchmarked public classifier](PRETRAINED_CLASSIFIER.md) is not installed;
do not flash its raw file or loosen adapter guards. No additional physical
action is required: its completed host evaluation exposed inadequate recognition.
Keep VMOT disconnected and use only **Classify only - no motion** for any
subsequent approved inference diagnostic; leave Arm and sorting controls untouched.

| Evidence | Actual value |
|---|---|
| Board/sensor/flash/PSRAM and firmware commit | pending |
| Driver IC, carrier Rs, motor phase rating, chosen VREF | pending per axis |
| Supply at idle / both holding / moving; temperatures | pending |
| Measured STEP counts/timing and direction | pending |
| Bin/zero coordinates and repeated-cycle error | pending |
| Model version/checksum and held-out metrics | pending |
| Heap/largest block/PSRAM/stack and timing | pending |
| Stop/fault/recovery/brownout tests | pending |
