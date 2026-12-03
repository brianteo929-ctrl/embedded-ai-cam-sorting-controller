"""Audit original camera captures without accepting labels or exporting training data."""
import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import combinations
from pathlib import Path

from PIL import Image

import capture
from dataset import digest, write_json


def audit(root, session=None):
    with capture.collection_lock(root) as root:
        rows = capture.load_rows(root)
        selected = [row for row in rows if session is None or row["session_id"] == session]
        if not selected:
            raise capture.CaptureError("No saved images match this audit")
        files, hashes, pixels = [], defaultdict(list), defaultdict(list)
        for row in selected:
            if row["reviewed"] not in {"true", "false"}:
                raise capture.CaptureError("Invalid review flag")
            path = capture.safe_file(root, row["path"])
            payload = path.read_bytes()
            capture.validate_jpeg(payload, int(row["width"]), int(row["height"]))
            with Image.open(path) as image:
                rgb = image.convert("RGB")
                pixel_hash = hashlib.sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest()
                gray = rgb.convert("L").resize((9, 8), Image.Resampling.BILINEAR)
                values = list(gray.get_flattened_data())
                dhash = sum((values[y*9+x] > values[y*9+x+1]) << (y*8+x)
                            for y in range(8) for x in range(8))
            hashes[row["sha256"]].append(row["path"])
            pixels[pixel_hash].append(row["path"])
            files.append({"path": row["path"], "label": row["label"], "split": row["split"],
                          "session": row["session_id"], "object_ids": row["object_ids"].split(";") if row["object_ids"] else [],
                          "reviewed": row["reviewed"] == "true", "sha256": row["sha256"],
                          "pixel_sha256": pixel_hash, "dhash": f"{dhash:016x}",
                          "width": int(row["width"]), "height": int(row["height"]), "bytes": len(payload)})
        near = []
        for first, second in combinations(files, 2):
            distance = (int(first["dhash"], 16) ^ int(second["dhash"], 16)).bit_count()
            if distance <= 4:
                near.append({"paths": [first["path"], second["path"]], "hamming_distance": distance})
        return {
            "schema": 1, "scope": "capture_integrity_only", "session_filter": session,
            "metadata_sha256": digest(root / "metadata.csv"), "images": len(files),
            "class_counts": dict(Counter(row["label"] for row in files)),
            "split_counts": dict(Counter(row["split"] for row in files)),
            "session_counts": dict(Counter(row["session"] for row in files)),
            "size_counts": dict(Counter(f"{row['width']}x{row['height']}" for row in files)),
            "reviewed_images": sum(row["reviewed"] for row in files),
            "object_ids": sorted({value for row in files for value in row["object_ids"]}),
            "exact_duplicate_groups": [paths for paths in hashes.values() if len(paths) > 1],
            "decoded_duplicate_groups": [paths for paths in pixels.values() if len(paths) > 1],
            "near_duplicate_pairs": near, "files": files,
            "limitations": ["Labels and review flags are operator metadata, not inferred ground truth",
                            "dHash distance <=4 is a review heuristic, not proof of object identity",
                            "This audit does not grant training acceptance, create splits, assign a license or export images"],
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--session")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.output.resolve().is_relative_to(args.root.resolve()):
            raise ValueError("Write audit reports outside the original capture directory")
        report = audit(args.root, args.session)
        write_json(args.output, report)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Capture audit stopped: {error}\n")
    print(f"Verified {report['images']} JPEGs; {report['reviewed_images']} marked reviewed; no training export created")


if __name__ == "__main__":
    main()
