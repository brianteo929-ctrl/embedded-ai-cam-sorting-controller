"""Guide an offline, operator-paced camera pilot using the validated capture writer."""
import argparse
from collections import Counter
import csv
from pathlib import Path

import capture


SCENES = (
    ("background", "Empty the plate completely; keep the camera and plate fixed."),
    ("paper", "Place ONE flat piece of paper on the plate. Keep it inside the central square."),
    ("unknown", "Remove the flat paper. Place ONE paper cup on the plate."),
    ("multiple_items", "Place that SAME flat paper and paper cup on the plate together."),
)
PER_SCENE = 3


def run(root, session, paper_id, unknown_id, endpoint, prompt=None):
    prompt = input if prompt is None else prompt
    capture.endpoint_parts(endpoint)
    if paper_id == unknown_id:
        raise capture.CaptureError("Paper and unknown item must have different object IDs")
    assignments = {"background": [], "paper": [paper_id], "unknown": [unknown_id],
                   "multiple_items": sorted([paper_id, unknown_id])}
    for label, object_ids in assignments.items():
        capture.validate_assignment(label, object_ids, session, "training")

    print("CAMERA PILOT: 4 scenes, 3 photos each; training only, review pending.")
    print("Keep motors/VMOT disconnected. Do not use Arm or Capture and sort.")
    print("Fix the camera above the plate; keep objects in the central square.")
    print("Close phone camera preview/stream. This wizard only requests JPEG snapshots.")
    print("Connect THIS COMPUTER's Wi-Fi to ESP32-CAM-MB (password: sorter1234).")
    print("No internet is needed during collection. Network settings are never changed here.")
    print("Use this window: each Enter automatically downloads and saves one camera photo.")
    print("Press Enter only when each scene is ready; type q to stop safely.")

    with capture.collection_lock(root) as root:
        rows = capture.load_rows(root)
        for object_ids in assignments.values():
            capture.check_split(rows, object_ids, session, "training")
        existing = [row for row in rows if row["session_id"] == session]
        for row in existing:
            expected = assignments.get(row["label"])
            actual = row["object_ids"].split(";") if row["object_ids"] else []
            if expected is None or sorted(actual) != sorted(expected):
                raise capture.CaptureError("Existing session does not match this pilot's objects/labels; use its original settings")
        counts = Counter(row["label"] for row in existing)
        if any(count > PER_SCENE for count in counts.values()):
            raise capture.CaptureError("Existing session exceeds the pilot size; inspect it before continuing")
        print(f"Images and metadata will stay in: {root}")
        print(f"Session: {session}; flat paper ID: {paper_id}; paper cup ID: {unknown_id}")
        if existing:
            print("Resuming: use the SAME physical objects and camera setup as before.")
        for label, instruction in SCENES:
            remaining = PER_SCENE - counts[label]
            if not remaining:
                print(f"{label}: already has {PER_SCENE} photos; skipping.")
                continue
            print(f"\n{label.upper()}: {instruction}")
            for attempt in range(remaining):
                print("Let the scene settle. Between photos, slightly vary placement or normal lighting.")
                answer = prompt(f"{label}, attempt {attempt+1}/{remaining}: Enter to capture, q to stop: ").strip().lower()
                if answer:
                    print("Stopped without another request; saved photos remain. Reconnect normal Wi-Fi.")
                    return 130
                payload = capture.download(endpoint, timeout=5)
                row = capture.save_capture(root, rows, payload, label=label,
                    object_ids=assignments[label], session_id=session, split="training",
                    notes="Operator-guided camera pilot; unknown object: paper cup; visual review and source permission record pending")
                if row:
                    counts[label] += 1
                    print(f"Saved {row['path']} ({row['width']}x{row['height']}); review pending")
                else:
                    print("Exact duplicate skipped. No automatic retry; change the scene before rerunning.")
        complete = all(counts[label] == PER_SCENE for label, _ in SCENES)
        print("\nSaved scene totals: " + ", ".join(f"{label}={counts[label]}" for label, _ in SCENES))
        print(f"Metadata: {root / 'metadata.csv'}")
        print("Pilot complete; visual review is next." if complete else
              "Pilot incomplete after bounded attempts. Rerun with the same objects to fill missing photos.")
        print("Reconnect the computer to normal Wi-Fi and tell Codex the result.")
        return 0 if complete else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", default="http://192.168.4.1/capture")
    parser.add_argument("--session", default="session01")
    parser.add_argument("--paper-id", default="paper01")
    parser.add_argument("--unknown-id", default="unknown01")
    parser.add_argument("--output-dir", type=Path, default=capture.REPO / "captures")
    args = parser.parse_args(argv)
    try:
        return run(args.output_dir, args.session, args.paper_id, args.unknown_id, args.endpoint)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped by operator; committed photos remain. Reconnect normal Wi-Fi.")
        return 130
    except (capture.CaptureError, OSError, csv.Error) as error:
        print(f"Pilot stopped: {error}")
        print("No automatic retry. Reconnect normal Wi-Fi and report this message.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
