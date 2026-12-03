# Four-scene live inference check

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
operator-provided scene, cycle, decision, bin and capture/inference milliseconds.
Only allowlisted parsed fields are stored; raw serial logs, Wi-Fi passwords and
HTTP tokens are not retained. Confidence and predicted label are **null** because
the current firmware does not log them over USB. No claim is inferred from them.

`status=complete` means all four observations were recorded, not that the model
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
