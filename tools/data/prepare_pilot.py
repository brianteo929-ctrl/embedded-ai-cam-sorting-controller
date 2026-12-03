"""Package a camera pilot for a training-workflow experiment, never model validation."""
import argparse
from collections import Counter
from pathlib import Path

import capture
from dataset import digest, write_json


def prepare(root, session, output):
    root, output = root.resolve(), output.resolve()
    if output.is_relative_to(root) or root.is_relative_to(output):
        raise capture.CaptureError("Pilot output must be separate from original captures")
    if output.is_relative_to(capture.REPO) and not output.is_relative_to(capture.REPO / "build"):
        raise capture.CaptureError("Keep repository pilot exports under ignored build/")
    if output.exists():
        raise capture.CaptureError("Output already exists; never overwrite a pilot export")
    with capture.collection_lock(root):
        rows = [row for row in capture.load_rows(root) if row["session_id"] == session]
        if not rows or any(row["split"] != "training" for row in rows):
            raise capture.CaptureError("Select a nonempty training-only pilot; never reassign held-out data")
        expected = {"background", "paper", "unknown", "multiple_items"}
        if set(row["label"] for row in rows) != expected:
            raise capture.CaptureError("Pilot must contain paper and all three rejection labels")
        payloads, entries = [], []
        for row in rows:
            source = capture.safe_file(root, row["path"])
            payload = source.read_bytes()
            capture.validate_jpeg(payload, int(row["width"]), int(row["height"]))
            name = f"{row['label']}.{row['sha256']}.jpg"
            payloads.append((name, payload))
            entries.append({"path": name, "name": name, "category": "training",
                            "label": {"type": "label", "label": row["label"]},
                            "metadata": {"purpose": "pipeline_pilot_only", "session_id": session,
                                         "object_ids": row["object_ids"], "sha256": row["sha256"],
                                         "source_reviewed": row["reviewed"],
                                         "deployment_accepted": "false"}})
        report = {"schema": 1, "project_id": 1168582, "purpose": "pipeline_pilot_only",
                  "source": "User-directed original ESP32-CAM captures",
                  "license": "Private originals; no public redistribution license assigned",
                  "source_metadata_sha256": digest(root / "metadata.csv"),
                  "session_id": session, "class_counts": dict(Counter(row["label"] for row in rows)),
                  "split_counts": {"training": len(rows), "validation": 0, "test": 0},
                  "deployment_accepted": False, "files": entries,
                  "limitations": ["Operator labels retained despite documented visual uncertainty",
                                  "Handheld views of one paper and one cup; no independent held-out set",
                                  "No organic or hazardous class coverage",
                                  "Do not use workflow metrics to select thresholds or enable motion"]}
        output.mkdir(parents=True)
        for name, payload in payloads:
            (output / name).write_bytes(payload)
        write_json(output / "info.labels", {"version": 1, "files": entries})
        write_json(output / "pilot-manifest.json", report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--session", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = prepare(args.root, args.session, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Pilot preparation stopped: {error}\n")
    print(f"Prepared {report['split_counts']['training']} original JPEGs plus info.labels; training-workflow pilot only")


if __name__ == "__main__":
    main()
