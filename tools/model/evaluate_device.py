"""Record supervised, disarmed camera inference over USB; sends no commands."""
import argparse
from datetime import datetime, timezone
import json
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


class EvaluationError(Exception):
    pass


def clean(line):
    line = ANSI.sub("", line).strip()
    if re.search(r"password|token|api.?key", line, re.I):
        return ""
    return line


class Observer:
    def __init__(self):
        self.boot = {}
        self.ready = False
        self.phase = "idle"
        self.cycle = None
        self.pending = None
        self.last_cycle = None

    def feed(self, raw):
        line = clean(raw)
        if not line:
            return None
        if re.search(r"Guru Meditation|Brownout|abort\(\)|panic'ed|watchdog|DOWNLOAD_BOOT", line, re.I):
            raise EvaluationError("Board boot/runtime failure; observation stopped.")
        if self.ready and ("rst:" in line or "MAIN: camera=" in line or "boot: ESP-IDF" in line):
            raise EvaluationError("Board restarted; scene association is no longer valid.")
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
            if not {"camera_ready", "self_test_ms", "model"} <= self.boot.keys():
                raise EvaluationError("Incomplete boot evidence; no scene can be recorded.")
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
            self.pending = dict(cycle=self.cycle, decision=reason, bin=bin_name,
                                capture_ms=int(capture_ms), inference_ms=int(inference_ms),
                                confidence=None, predicted_label=None,
                                source="USB firmware log", completion_state="unhomed")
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


def run(port_name):
    import serial
    from esptool.reset import HardReset

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = REPO / "build/device-evaluation" / stamp
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "report.json"
    report = dict(started_at_utc=datetime.now(timezone.utc).isoformat(), port=port_name,
                  status="starting", observations=[], accuracy_claim=None,
                  limitation="Four operator-labelled pilot scenes; no independent accuracy estimate. "
                             "Firmware serial logs do not expose confidence or predicted label.")
    observer = Observer()
    save(path, report)
    print("LIVE AI CHECKS: USB records results; your phone requests classification.", flush=True)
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
            print("On PHONE: join ESP32-CAM-MB and reopen http://192.168.4.1/ after this restart.")
            print("Close camera preview. Do not press Arm or Capture and sort.")
            print("Follow each scene below; pen is not needed. Ctrl+C stops without retry.")
            for label, instruction in SCENES:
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
                      f"capture={result['capture_ms']} ms, inference={result['inference_ms']} ms.")
            report.update(status="complete", current_scene=None)
            print("Four observations saved. Tell Codex 'done'; no photos or values need copying.")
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
    args = parser.parse_args()
    try:
        return run(args.port)
    except ImportError:
        print("Use tools\\evaluate-device.cmd with the existing ESP-IDF Python environment.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
