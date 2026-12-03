"""Validate a separately downloaded raw pilot and prepare an ignored TFLM component."""
import argparse
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LABELS = ["background", "multiple_items", "paper", "unknown"]
OPS = {"CONV_2D": 3, "DEPTHWISE_CONV_2D": 3, "MEAN": 2, "FULLY_CONNECTED": 4, "SOFTMAX": 2}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate_manifest(m):
    require(m["purpose"] == "inference-only-classification-pilot" and m["deployment_accepted"] is False,
            "Only a non-actuating pilot is supported")
    require(m["project_id"] == 1168582 and isinstance(m["deployment_version"], int)
            and m["deployment_version"] > 0, "Wrong model identity")
    require(m["labels"] == LABELS and m["input_shape"] == [1, 96, 96, 1]
            and m["output_shape"] == [1, 4], "Unsupported labels/shape/output")
    require(m["resize_mode"] == "fit-shortest-axis" and m["grayscale"] == "BT.601 luma normalized to 0..1",
            "Unsupported preprocessing")
    require(m["runtime"] == "espressif/esp-tflite-micro" and m["runtime_version"] == "1.4.2",
            "Unreviewed runtime version")
    require(m["model_license"] and m["license_basis"] == "https://www.edgeimpulse.com/legal/terms-of-service"
            and m["artifact_origin"] == "Dashboard raw int8 TensorFlow Lite download; not extracted from C++ SDK",
            "Missing reviewed provenance/license basis")
    require(0 < m["model_bytes"] <= 512 * 1024 and 0 < m["arena_bytes"] <= 512 * 1024
            and m["arena_bytes"] % 16 == 0, "Resource budget exceeded")
    for key in ("input_quantization", "output_quantization"):
        scale, zero = m[key]
        require(math.isfinite(scale) and 1e-6 <= scale <= 1 and isinstance(zero, int)
                and -128 <= zero <= 127, "Invalid quantization")
    require(len(m["model_sha256"]) == 64 and all(c in "0123456789abcdef" for c in m["model_sha256"]),
            "Invalid model checksum")
    require(set(m["vectors"]) == {"X_training.npy", "y_training.npy"}, "Unexpected vector files")


def verify_files(artifacts, m):
    validate_manifest(m)
    data = (artifacts / "model.tflite").read_bytes()
    require(len(data) == m["model_bytes"] and hashlib.sha256(data).hexdigest() == m["model_sha256"],
            "Model size/checksum mismatch")
    require(data[4:8] == b"TFL3", "Not a TensorFlow Lite flatbuffer")
    for name, digest in m["vectors"].items():
        require(hashlib.sha256((artifacts / name).read_bytes()).hexdigest() == digest,
                f"Vector checksum mismatch: {name}")
    return data


def smoke(artifacts, m):
    data = verify_files(artifacts, m)
    import numpy as np
    from ai_edge_litert.interpreter import Interpreter, OpResolverType
    from ai_edge_litert import schema_py_generated as schema
    require(importlib.metadata.version("ai-edge-litert") == "2.4.1" and np.__version__ == "2.5.5",
            "Use pinned host LiteRT 2.4.1 / NumPy 2.5.5")
    model = schema.Model.GetRootAsModel(data, 0)
    require(model.Version() == 3 and model.SubgraphsLength() == 1, "Unsupported schema/subgraphs")
    names = {v: k for k, v in vars(schema.BuiltinOperator).items() if isinstance(v, int)}
    ops = {names.get(model.OperatorCodes(i).BuiltinCode(), "CUSTOM"): model.OperatorCodes(i).Version()
           for i in range(model.OperatorCodesLength())}
    require(ops == OPS, "Unsupported operations or operation versions")
    runner = Interpreter(model_content=data, num_threads=1,
                         experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
    runner.allocate_tensors()
    ins, outs = runner.get_input_details(), runner.get_output_details()
    require(len(ins) == len(outs) == 1, "Expected one input and output")
    for name, tensor in (("input", ins[0]), ("output", outs[0])):
        require(tensor["shape"].tolist() == m[name + "_shape"] and tensor["dtype"] == np.int8
                and list(tensor["quantization"]) == m[name + "_quantization"], f"Wrong {name} metadata")
    x = np.load(artifacts / "X_training.npy", allow_pickle=False)
    y = np.load(artifacts / "y_training.npy", allow_pickle=False)
    require(x.shape == (12, 9216) and x.dtype == np.float32 and y.shape == (12, 4), "Wrong vector shapes")
    require(np.isfinite(x).all() and x.min() >= 0 and x.max() <= 1, "Invalid grayscale features")
    require(all(1 <= row[0] <= 4 for row in y), "Invalid source labels")
    rows, digest = [], hashlib.sha256()
    selftest = None
    for index, features in enumerate(x):
        # Positive normalized inputs: floor(x + 0.5) matches C roundf, then add zero point.
        values = np.clip(np.floor(features / np.float32(m["input_quantization"][0]) + .5)
                         + m["input_quantization"][1], -128, 127).astype(np.int8)
        runner.set_tensor(ins[0]["index"], values.reshape(m["input_shape"]))
        runner.invoke()
        output = runner.get_tensor(outs[0]["index"])
        if index == 0:
            selftest = (values.tobytes(), output.tobytes())
        probs = (output.astype(np.float32) - m["output_quantization"][1]) * m["output_quantization"][0]
        require(np.isfinite(probs).all() and probs.min() >= 0 and probs.max() <= 1
                and abs(float(probs.sum()) - 1) <= .02, "Invalid classification probabilities")
        digest.update(output.tobytes())
        rows.append({"index": index, "sample_id": int(y[index, 1]), "label": LABELS[int(y[index, 0])-1],
                     "int8_output": output.reshape(-1).tolist(), "probabilities": probs.reshape(-1).tolist()})
    require(digest.hexdigest() == m["reference_output_sha256"], "Known-vector output regression")
    report = {"purpose": m["purpose"], "model_sha256": m["model_sha256"], "operators": ops,
              "runtime": "ai-edge-litert 2.4.1 reference kernels", "vectors_executed": len(rows),
              "output_sha256": digest.hexdigest(), "vectors": rows,
              "limitations": "Correlated source training tensors; not independent accuracy, JPEG preprocessing parity or ESP32 execution."}
    return data, report, selftest


def install(data, m, output, selftest=None):
    output = output.resolve()
    require(output.is_relative_to((REPO / "build").resolve()) and output.name == "sorter_model",
            "Component output must be under ignored build/ and named sorter_model")
    require(not output.exists(), "Output exists; use a new build directory, do not overwrite a model silently")
    require(selftest and len(selftest[0]) == 9216 and len(selftest[1]) == 4, "Missing known-vector self-test")
    output.mkdir(parents=True)
    header = "#pragma once\n#include <cstddef>\n#include <cstdint>\n"
    constants = {"WIDTH": 96, "HEIGHT": 96, "CHANNELS": 1, "LABEL_COUNT": 4,
                 "ARENA_BYTES": m["arena_bytes"], "INPUT_ZERO": m["input_quantization"][1],
                 "OUTPUT_ZERO": m["output_quantization"][1]}
    for key, value in constants.items():
        header += f"#define SORTER_MODEL_{key} {value}\n"
    for key in ("INPUT", "OUTPUT"):
        header += f"#define SORTER_MODEL_{key}_SCALE {m[key.lower()+'_quantization'][0]:.17g}f\n"
    header += '#define SORTER_MODEL_VERSION "1168582/' + str(m["deployment_version"]) + '/raw-tflite/' + m["model_sha256"][:12] + '"\n'
    header += 'extern const unsigned char sorter_model_data[];\nextern const size_t sorter_model_size;\n'
    header += 'extern const char *const sorter_model_labels[SORTER_MODEL_LABEL_COUNT];\n'
    header += 'extern const unsigned char sorter_model_test_input[9216];\nextern const unsigned char sorter_model_test_output[4];\n'
    (output / "sorter_model.h").write_text(header)
    source = '#include "sorter_model.h"\n// Raw model: see MODEL_PROVENANCE.json; no SDK source is included.\n'
    source += 'alignas(16) const unsigned char sorter_model_data[] = {\n'
    source += '\n'.join(','.join(f'0x{x:02x}' for x in data[i:i+16])+',' for i in range(0, len(data), 16))
    source += '\n};\nconst size_t sorter_model_size = sizeof(sorter_model_data);\n'
    source += 'const char *const sorter_model_labels[] = {' + ','.join(json.dumps(x) for x in m["labels"]) + '};\n'
    for name, values in zip(('input', 'output'), selftest):
        source += 'const unsigned char sorter_model_test_' + name + '[] = {\n'
        source += '\n'.join(','.join(f'0x{x:02x}' for x in values[i:i+16])+',' for i in range(0,len(values),16))
        source += '\n};\n'
    (output / "sorter_model.cpp").write_text(source)
    (output / "MODEL_PROVENANCE.json").write_text(json.dumps(m, indent=2) + '\n')
    (output / "CMakeLists.txt").write_text('idf_component_register(SRCS "sorter_model.cpp" INCLUDE_DIRS ".")\n')
    (output / "idf_component.yml").write_text('dependencies:\n  espressif/esp-tflite-micro: "1.4.2"\n  espressif/esp-nn: "1.6.0"\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifacts', type=Path, default=REPO / 'build/model-artifacts/ei1168582-pilot1')
    parser.add_argument('--manifest', type=Path, default=REPO / 'config/tflite_pilot_1168582_v1.json')
    parser.add_argument('--report', type=Path, default=REPO / 'build/tflite-host-report.json')
    parser.add_argument('--install', type=Path)
    args = parser.parse_args()
    try:
        m = json.loads(args.manifest.read_text())
        data, report, selftest = smoke(args.artifacts, m)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + '\n')
        if args.install:
            install(data, m, args.install, selftest)
        print(f"PASS: {report['vectors_executed']} raw classification vectors, metadata, checksums and probabilities")
        print('Output SHA256: ' + report['output_sha256'])
        print('Pilot only; arming prohibited. Model/third-party licenses remain separate.')
    except (ValueError, KeyError, TypeError, OSError, ImportError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
