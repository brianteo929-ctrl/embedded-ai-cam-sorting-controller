"""Run pinned public FOMO test tensors on a host; never imports sorter/motor code."""
import argparse
from collections import Counter
import hashlib
import importlib.metadata
import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(artifacts, manifest):
    require(manifest.get("purpose") == "host-inference-smoke-test-only", "Wrong manifest purpose")
    required = {"model.tflite", "X_testing.npy", "y_testing.json", "studio_metrics.json"}
    require(set(manifest["files"]) == required, "Unexpected artifact list")
    for name, expected in manifest["files"].items():
        path = artifacts / name
        require(path.stat().st_size == expected["bytes"], f"Size mismatch: {name}")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        require(digest == expected["sha256"], f"Checksum mismatch: {name}")

    import numpy as np
    from ai_edge_litert.interpreter import Interpreter, OpResolverType
    from ai_edge_litert import schema_py_generated as schema

    require(importlib.metadata.version("ai-edge-litert") == "2.4.1", "Use the pinned LiteRT runtime")
    require(np.__version__ == "2.5.5", "Use the pinned NumPy version")
    content = (artifacts / "model.tflite").read_bytes()
    model = schema.Model.GetRootAsModel(content, 0)
    builtin_names = {v: k for k, v in vars(schema.BuiltinOperator).items() if isinstance(v, int)}
    operators = [{"name": builtin_names.get(model.OperatorCodes(i).BuiltinCode(), "UNKNOWN"),
                  "version": model.OperatorCodes(i).Version()} for i in range(model.OperatorCodesLength())]
    require(all(op["name"] in {"CONV_2D", "DEPTHWISE_CONV_2D", "PAD", "ADD", "SOFTMAX"}
                for op in operators), "Unexpected/custom operation")
    interpreter = Interpreter(model_content=content, num_threads=1,
                              experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
    interpreter.allocate_tensors()
    inputs, outputs = interpreter.get_input_details(), interpreter.get_output_details()
    require(len(inputs) == len(outputs) == 1, "Expected one input and one output")
    for name, tensor in (("input", inputs[0]), ("output", outputs[0])):
        require(tensor["shape"].tolist() == manifest[name + "_shape"], f"Wrong {name} shape")
        require(tensor["dtype"] == np.int8, f"Wrong {name} dtype")
        require(list(tensor["quantization"]) == manifest[name + "_quantization"], f"Wrong {name} quantization")
    x = np.load(artifacts / "X_testing.npy", allow_pickle=False)
    require(x.shape == (manifest["test_vectors"], 96*96*3) and x.dtype == np.float32,
            "Wrong source test-vector shape/dtype")
    require(np.isfinite(x).all() and x.min() >= 0 and x.max() <= 1, "Invalid normalized RGB values")
    labels = json.loads((artifacts / "y_testing.json").read_text())
    require(labels["version"] == 1 and len(labels["samples"]) == len(x), "Annotation count mismatch")
    objects = Counter()
    for sample in labels["samples"]:
        for box in sample["boundingBoxes"]:
            require(box["label"] in (1, 2), "Unsupported source label")
            require(0 <= box["x"] < 96 and 0 <= box["y"] < 96 and box["w"] > 0 and box["h"] > 0
                    and box["x"] + box["w"] <= 96 and box["y"] + box["h"] <= 96, "Invalid source box")
            objects[manifest["channel_labels"][box["label"]]] += 1
    tensor_hash = hashlib.sha256()
    rows = []
    a, b = inputs[0], outputs[0]
    for index, features in enumerate(x):
        quantized = np.clip(np.rint(features.reshape(a["shape"]) / a["quantization"][0]
                                  + a["quantization"][1]), -128, 127).astype(np.int8)
        interpreter.set_tensor(a["index"], quantized)
        interpreter.invoke()
        grid = interpreter.get_tensor(b["index"])
        probabilities = (grid.astype(np.float32) - b["quantization"][1]) * b["quantization"][0]
        require(np.isfinite(probabilities).all() and probabilities.min() >= 0 and probabilities.max() <= 1,
                f"Invalid probabilities at vector {index}")
        require(abs(probabilities.sum(axis=-1) - 1).max() <= 0.02, f"Invalid softmax at vector {index}")
        tensor_hash.update(grid.tobytes())
        rows.append({"index": index, "channel_peaks": probabilities.max(axis=(0, 1, 2)).tolist()})
    require(tensor_hash.hexdigest() == manifest["reference_output_sha256"], "Reference output regression")
    return {"purpose": manifest["purpose"], "runtime": "ai-edge-litert 2.4.1, reference CPU kernels",
            "model_sha256": manifest["files"]["model.tflite"]["sha256"], "operators": operators,
            "vectors_executed": len(rows), "source_annotation_objects": dict(objects),
            "output_tensor_sha256": tensor_hash.hexdigest(), "vectors": rows,
            "limitations": "Preprocessed source tensors only; no camera/JPEG, FOMO object grouping, firmware, MCU timing, or accuracy validation."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", type=Path, default=REPO / "build/model-artifacts/ei1181130-v3")
    parser.add_argument("--manifest", type=Path, default=REPO / "config/pretrained_smoke_337762.json")
    parser.add_argument("--report", type=Path, default=REPO / "build/pretrained-smoke-report.json")
    args = parser.parse_args()
    try:
        result = run(args.artifacts, json.loads(args.manifest.read_text()))
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, indent=2) + "\n")
        print(f"PASS: {result['vectors_executed']} source tensors; model checksum/shape/int8 probabilities validated")
        print(f"Output tensor SHA-256: {result['output_tensor_sha256']}")
        print("Host smoke test only; not ESP32 execution or sorter accuracy. Report: " + str(args.report))
    except (ValueError, KeyError, TypeError, OSError, ImportError) as error:
        raise SystemExit(f"Smoke test failed: {error}")


if __name__ == "__main__":
    main()
