"""One read-only status check and one traced snapshot; no retries or motion API."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import capture

STATUS_FIELDS = {"state", "fault", "armed", "referenced", "healthy", "inference",
                 "model_version", "motors", "camera", "camera_ready", "vision_busy",
                 "cycle", "command_count", "capture_ms", "inference_ms",
                 "internal_free", "internal_largest", "psram_free"}
EXPECTED = {"state": "unhomed", "armed": False, "referenced": False,
            "motors": "simulated", "inference": "mock", "camera": "jpeg",
            "camera_ready": True, "vision_busy": False}


def run(output, base_url="http://192.168.4.1", timeout=5.0, emit=print):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    report = {"started_at_utc": datetime.now(timezone.utc).isoformat(),
              "timeout_seconds_per_operation": timeout, "events": [],
              "result": "failed", "operation": "status"}

    def trace(event):
        event = dict(operation=report["operation"], **event)
        report["events"].append(event)
        detail = f" {event['reason']}" if "reason" in event else ""
        emit(f"{event['operation']}: {event['event']} port {event.get('port', '?')} "
             f"at {event['elapsed_ms']} ms{detail}")

    try:
        body = capture.request_bytes(base_url+"/api/status", timeout, "application/json", 8192, trace)
        try:
            status = json.loads(body)
        except (ValueError, UnicodeError) as error:
            raise capture.CaptureError("Status response is not valid JSON") from error
        if not isinstance(status, dict):
            raise capture.CaptureError("Status response is not a JSON object")
        report["status"] = {key: status[key] for key in sorted(STATUS_FIELDS & status.keys())}
        mismatched = [key for key, value in EXPECTED.items()
                      if type(status.get(key)) is not type(value) or status[key] != value]
        if mismatched:
            raise capture.CaptureError("Snapshot skipped: unexpected status fields: "+", ".join(mismatched))
        report["operation"] = "snapshot"
        payload = capture.download(base_url+"/capture", timeout, trace)
        capture.validate_jpeg(payload, 320, 240)
        (output / "snapshot.jpg").write_bytes(payload)
        report.update(result="passed", jpeg_bytes=len(payload), jpeg_sha256=hashlib.sha256(payload).hexdigest())
        emit("Status and JPEG checks passed. This diagnostic image is not a training sample.")
    except (capture.CaptureError, OSError) as error:
        report["error"] = str(error)
        emit(f"Diagnostic stopped: {error}")
    except KeyboardInterrupt:
        report.update(result="cancelled", error="Operator cancelled")
        emit("Diagnostic cancelled.")
    finally:
        (output / "report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
        emit(f"Evidence saved: {output / 'report.json'}")
    return 0 if report["result"] == "passed" else 1


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    print("CAMERA DIAGNOSTIC: one status check, then at most one JPEG request; no retries.")
    print("Keep motors/VMOT disconnected. Close all ESP32 preview tabs on laptop and phone.")
    print("Connect THIS COMPUTER's Wi-Fi to ESP32-CAM-MB. This tool never changes networks.")
    print("Do not restart the ESP32. Leave the plate unchanged; this is not training collection.")
    if (capture.REPO / "captures/.capture.lock").exists():
        print("A collector lock exists. Stop collection before running this diagnostic.")
        return 1
    try:
        answer = input("Press Enter when connected, or type q to stop: ").strip()
    except (EOFError, KeyboardInterrupt):
        return 130
    if answer:
        return 130
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return run(capture.REPO / "build/camera-diagnostics" / stamp)


if __name__ == "__main__":
    raise SystemExit(main())
