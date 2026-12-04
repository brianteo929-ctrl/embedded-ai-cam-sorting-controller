"""Record supervised, disarmed camera inference over USB; sends no commands."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
import time

REPO = Path(__file__).resolve().parents[2]
BACKEND = "tflite_classification_pilot"
MODEL = "1168582/1/raw-tflite/45ae5ffcdab4"
SCENES = (
    ("background", "Empty the camera view of your paper, cup and pen."),
    ("paper", "Place only your flat piece of paper in view."),
    ("unknown", "Remove the paper. Place only your paper cup in view."),
    ("multiple_items", "Place the paper AND paper cup together in view."),
)
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
STATE = re.compile(r"SORTER: cycle=(\d+) state=(\w+) fault=(\w+)$")
RESULT = re.compile(r"SORTER: backend=(\w+) reason=(\w+) bin=(\w+) capture_ms=(\d+) inference_ms=(\d+)$")
REASONS = {"accept", "empty", "low_confidence", "unknown_label", "multiple_objects",
           "conflicting_categories", "invalid_result", "model_error", "ambiguous_scores"}
MEMORY_FIELDS = ("arena_used", "arena_reserved", "internal_free", "internal_largest",
                 "internal_min", "psram_free", "psram_min")


def observation(line):
    try:
        parts = line.split("TFLITE_OBS: ", 1)[1].split()
        fields = dict(part.split("=", 1) for part in parts)
        if len(fields) != len(parts):
            raise ValueError()
        if set(fields) != {"sample", "label", "confidence", "tied", "invoke_ms", *MEMORY_FIELDS}:
            raise ValueError()
        confidence, ms = float(fields["confidence"]), int(fields["invoke_ms"])
        memory = {name: int(fields[name]) for name in MEMORY_FIELDS}
        if (fields["sample"] not in {"known_vector", "camera"} or fields["label"] not in
                {"background", "multiple_items", "paper", "unknown"} or fields["tied"] not in {"0", "1"}
                or not math.isfinite(confidence) or not 0 <= confidence <= 1 or not 0 <= ms <= 120000
                or not all(0 <= value <= 16*1024*1024 for value in memory.values())
                or not 0 < memory["arena_used"] <= memory["arena_reserved"] <= 512*1024
                or memory["internal_largest"] > memory["internal_free"]
                or memory["internal_min"] > memory["internal_free"]
                or memory["psram_min"] > memory["psram_free"]):
            raise ValueError()
        return fields["sample"], dict(predicted_label=fields["label"], confidence=confidence,
                                     score_tied=fields["tied"] == "1", invoke_ms=ms, memory=memory)
    except (IndexError, KeyError, ValueError) as error:
        raise EvaluationError("Invalid prediction/memory telemetry; observation stopped.") from error


class EvaluationError(Exception):
    pass


def clean(line):
    line = ANSI.sub("", line).strip()
    if re.search(r"password|token|api.?key", line, re.I):
        return ""
    return line


class Observer:
    def __init__(self, require_telemetry=False):
        self.boot = {}
        self.ready = False
        self.phase = "idle"
        self.cycle = None
        self.pending = None
        self.last_cycle = None
        self.require_telemetry = require_telemetry
        self.telemetry = None

    def feed(self, raw):
        line = clean(raw)
        if not line:
            return None
        if re.search(r"Guru Meditation|Brownout|abort\(\)|panic'ed|watchdog|DOWNLOAD_BOOT", line, re.I):
            raise EvaluationError("Board boot/runtime failure; observation stopped.")
        if self.ready and ("rst:" in line or "MAIN: camera=" in line or "boot: ESP-IDF" in line):
            raise EvaluationError("Board restarted; scene association is no longer valid.")
        if "TFLITE_OBS:" in line:
            sample, values = observation(line)
            if sample == "known_vector" and not self.ready and "known_vector" not in self.boot:
                self.boot["known_vector"] = values
            elif sample == "camera" and self.phase == "inference" and self.telemetry is None:
                self.telemetry = values
            else:
                raise EvaluationError("Unmatched or duplicate prediction telemetry.")
        if "MAIN: camera=" in line:
            if f"camera=ESP_OK inference={BACKEND} position=unknown" not in line:
                raise EvaluationError("Camera or inference backend does not match the real pilot.")
            self.boot["camera_ready"] = True
        if "Known-vector self-test" in line:
            match = re.search(r"Known-vector self-test PASS .*inference_ms=(\d+)$", line)
            if not match:
                raise EvaluationError("Known-vector self-test did not pass.")
            self.boot["self_test_ms"] = int(match[1])
        if "SORTER: backend=" in line and " model=" in line:
            if not line.endswith(f"backend={BACKEND} model={MODEL}"):
                raise EvaluationError("Unexpected model identity; update the evaluation contract first.")
            self.boot.update(backend=BACKEND, model=MODEL)
        if "MAIN: state=" in line:
            if "state=unhomed armed=0 referenced=0 motors=simulated " not in line:
                raise EvaluationError("Board did not start disarmed with simulated motors.")
            self.boot.update(state="unhomed", armed=False, referenced=False, motors="simulated")
            heap = re.search(r"internal_free=(\d+) psram_free=(\d+)$", line)
            if heap:
                self.boot["after_startup_memory"] = dict(internal_free=int(heap[1]), psram_free=int(heap[2]))
            if not {"camera_ready", "self_test_ms", "model"} <= self.boot.keys():
                raise EvaluationError("Incomplete boot evidence; no scene can be recorded.")
            if self.require_telemetry and "known_vector" not in self.boot:
                raise EvaluationError("Prediction telemetry firmware is required; no scene recorded.")
            self.ready = True
        state = STATE.search(line)
        if state:
            cycle, name, fault = int(state[1]), state[2], state[3]
            if not self.ready or fault != "none":
                raise EvaluationError("Unexpected state or firmware fault; observation stopped.")
            if self.phase == "waiting" and name == "inspect_capture":
                self.cycle = (cycle + 1) & 0xffffffff  # capture increments after transition log
                if self.last_cycle is not None and cycle != self.last_cycle:
                    raise EvaluationError("Cycle gap detected; no scene association recorded.")
                self.phase = "capture"
            elif self.phase == "capture" and name == "inspect_inference" and cycle == self.cycle:
                self.phase = "inference"
            elif self.phase == "result" and name == "unhomed" and cycle == self.cycle:
                result, self.pending = self.pending, None
                self.phase = "idle"
                self.last_cycle = cycle
                return result
            else:
                raise EvaluationError("Unexpected, cancelled or out-of-order inference cycle.")
        result = RESULT.search(line)
        if result:
            backend, reason, bin_name, capture_ms, inference_ms = result.groups()
            if self.phase != "inference" or backend != BACKEND or reason not in REASONS:
                raise EvaluationError("Unmatched or unsupported inference result.")
            if reason in {"model_error", "invalid_result"}:
                raise EvaluationError("Firmware reported failed or invalid inference.")
            if bin_name not in {"none", "recyclable", "organic", "hazardous"}:
                raise EvaluationError("Unsupported bin in inference result.")
            if (reason == "accept") != (bin_name != "none"):
                raise EvaluationError("Inconsistent decision and bin.")
            if self.require_telemetry and self.telemetry is None:
                raise EvaluationError("Missing prediction telemetry for this inference cycle.")
            self.pending = dict(cycle=self.cycle, decision=reason, bin=bin_name,
                                capture_ms=int(capture_ms), inference_ms=int(inference_ms),
                                confidence=None, predicted_label=None,
                                source="USB firmware log", completion_state="unhomed")
            if self.telemetry is not None:
                self.pending.update(self.telemetry)
                self.telemetry = None
            self.phase = "result"
        return None

    def begin(self):
        if not self.ready or self.phase != "idle":
            raise EvaluationError("Board is not ready for a new observation.")
        self.phase = "waiting"


class Lines:
    def __init__(self, port):
        self.port = port
        self.buffer = b""

    def read(self):
        chunk = self.port.read_until(b"\n", 2048)
        self.buffer += chunk
        if len(self.buffer) > 8192:
            raise EvaluationError("Oversized serial line; no raw output saved.")
        if not self.buffer.endswith(b"\n"):
            return ""
        line, self.buffer = self.buffer.decode("utf-8", errors="replace"), b""
        return line


def save(path, report):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def wait_for(reader, observer, predicate, seconds, clock=time.monotonic):
    deadline = clock() + seconds
    while clock() < deadline:
        result = observer.feed(reader.read())
        if predicate(result):
            return result
    raise EvaluationError("Timed out waiting for board evidence; no automatic retry.")


def run(port_name, boot_only=False, scene=None):
    import serial
    from esptool.reset import HardReset

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = REPO / "build/device-evaluation" / stamp
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "report.json"
    report = dict(started_at_utc=datetime.now(timezone.utc).isoformat(), port=port_name,
                  status="starting", observations=[], accuracy_claim=None,
                  limitation="Known-input test and optional operator-labelled pilot scenes; no accuracy estimate. "
                             "Memory is measured after Invoke; minimum free counters cover lifetime since boot, not an isolated inference peak.")
    observer = Observer(require_telemetry=True)
    save(path, report)
    print("ON-DEVICE KNOWN-INPUT CHECK" if boot_only else
          "LIVE AI CHECKS: USB records results; your phone requests classification.", flush=True)
    print("Keep motors/VMOT disconnected. Laptop stays on normal internet Wi-Fi.")
    print("The board will restart once. No serial commands or motion commands are sent.")
    print(f"Results: {path}", flush=True)
    try:
        port = serial.Serial(port=None, baudrate=115200, timeout=0.15)
        port.dtr = False
        port.rts = False
        port.port = port_name
        with port:
            port.reset_input_buffer()
            HardReset(port)()
            reader = Lines(port)
            wait_for(reader, observer, lambda _: observer.ready, 30)
            report.update(boot=observer.boot, status="waiting_for_scene")
            save(path, report)
            print(f"READY: real pilot, self-test {observer.boot['self_test_ms']} ms, disarmed, simulated motors.")
            print("ON-DEVICE KNOWN INPUT: " + json.dumps(observer.boot["known_vector"]))
            if boot_only:
                report.update(status="known_vector_complete")
                return 0
            print("On PHONE: join ESP32-CAM-MB and reopen http://192.168.4.1/ after this restart.")
            print("Close camera preview. Do not press Arm or Capture and sort.")
            print("Follow each scene below; pen is not needed. Ctrl+C stops without retry.")
            scenes = SCENES if scene is None else tuple(item for item in SCENES if item[0] == scene)
            for label, instruction in scenes:
                print(f"\n{label.upper()}: {instruction}")
                answer = input("When placed, press Enter HERE (q to stop). Do not tap phone yet: ").strip()
                if answer:
                    raise KeyboardInterrupt
                while port.in_waiting:
                    observer.feed(reader.read())
                if reader.buffer:
                    raise EvaluationError("Incomplete serial event before scene; stopped to avoid stale results.")
                observer.begin()
                report.update(status="waiting_for_phone", current_scene=label)
                save(path, report)
                print("NOW tap 'Classify only - no motion' ON YOUR PHONE once. Waiting up to 5 minutes...", flush=True)
                wait_for(reader, observer, lambda _: observer.phase != "waiting", 300)
                result = wait_for(reader, observer, lambda result: result is not None, 45)
                result.update(expected_scene=label, observed_at_utc=datetime.now(timezone.utc).isoformat())
                result["decision_matches_scene_policy"] = (
                    result["decision"] == "accept" and result["bin"] == "recyclable"
                    if label == "paper" else result["decision"] != "accept" and result["bin"] == "none")
                report["observations"].append(result)
                report.update(status="waiting_for_scene")
                save(path, report)
                print(f"SAVED: decision={result['decision']}, bin={result['bin']}, "
                      f"label={result['predicted_label']}, confidence={result['confidence']:.6f}, "
                      f"capture={result['capture_ms']} ms, inference={result['inference_ms']} ms, "
                      f"invoke={result['invoke_ms']} ms; memory={result['memory']}.")
            report.update(status="complete", current_scene=None)
            print(f"{len(scenes)} observations saved. Tell Codex 'done'; no photos or values need copying.")
    except (KeyboardInterrupt, EOFError):
        report.update(status="cancelled", error="Operator ended evaluation; completed observations retained.")
        print(report["error"])
    except (EvaluationError, OSError, serial.SerialException) as error:
        message = str(error) if isinstance(error, EvaluationError) else "USB port unavailable or disconnected."
        report.update(status="stopped", error=message)
        print(f"STOPPED: {message} Close any other serial monitor before starting a new run.")
    finally:
        save(path, report)
    return 0 if report["status"] == "complete" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="COM3")
    parser.add_argument("--boot-only", action="store_true", help="Record the automatic known-input test and exit")
    parser.add_argument("--scene", choices=[item[0] for item in SCENES], help="Record just one live scene")
    args = parser.parse_args()
    try:
        return run(args.port, args.boot_only, args.scene)
    except ImportError:
        print("Use tools\\evaluate-device.cmd with the existing ESP-IDF Python environment.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
