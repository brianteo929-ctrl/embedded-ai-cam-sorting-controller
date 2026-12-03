"""Benchmark pinned public classification artifacts locally, without sorter decisions."""
import argparse
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import time

REPO = Path(__file__).resolve().parents[2]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def summarize(matrix, labels):
    n = len(labels)
    require(n > 1 and len(set(labels)) == n and len(matrix) == n
            and all(len(row) == n for row in matrix), "Invalid labels/confusion matrix")
    require(all(type(x) is int and x >= 0 for row in matrix for x in row), "Invalid counts")
    total = sum(map(sum, matrix))
    require(total > 0, "Empty evaluation")
    classes = []
    for i, label in enumerate(labels):
        support, predicted, tp = sum(matrix[i]), sum(row[i] for row in matrix), matrix[i][i]
        precision = tp / predicted if predicted else 0.0
        recall = tp / support if support else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        classes.append(dict(label=label, precision=precision, recall=recall, f1=f1, support=support))
    return dict(samples=total, accuracy=sum(matrix[i][i] for i in range(n))/total,
                weighted_f1=sum(c['f1']*c['support'] for c in classes)/total,
                per_class=classes, confusion_matrix=matrix)


def rank_scores(scores, threshold, tolerance):
    require(len(scores) >= 2 and math.isfinite(threshold) and 0 <= threshold <= 1
            and math.isfinite(tolerance) and 0 <= tolerance < 0.1, "Invalid score policy")
    require(all(math.isfinite(x) and 0 <= x <= 1 for x in scores)
            and abs(sum(scores)-1) <= tolerance, "Invalid probability vector")
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    top, runner = order[:2]
    tied = scores[top] == scores[runner]
    return top, tied, not tied and scores[top] >= threshold


def model_contract(manifest):
    require(manifest['purpose'] == 'host-classification-evaluation-only'
            and manifest['deployment_accepted'] is False, "Only non-actuating evaluation is supported")
    require(manifest['source_project_id'] == 676696 and manifest['clone_project_id'] == 1181541,
            "Wrong reviewed model identity")
    if manifest['impulse_id'] == 1 and manifest['learning_block_id'] == 9:
        shape, color = [1,96,96,1], 'BT.601 grayscale normalized to 0..1'
    elif (manifest['impulse_id'] == 3 and manifest['learning_block_id'] == 16
          and manifest.get('training_job_id') == 57023730):
        shape, color = [1,96,96,3], 'RGB normalized to 0..1'
    else:
        raise ValueError('Unreviewed experiment identity')
    require(manifest['input_shape'] == shape and manifest['color'] == color
            and manifest['resize_mode'] == 'fit-shortest-axis', 'Wrong preprocessing contract')
    require(manifest['license'] == 'BSD-3-Clause' and manifest['artifact_origin'] ==
            'Dashboard raw model downloads; no generated SDK source', "Unreviewed provenance")
    return shape


def verify_files(root, manifest):
    model_contract(manifest)
    require(set(manifest['files']) == {'model.tflite', 'model_float32.tflite', 'source_metrics.json',
                                      'test_metrics.json', 'X_testing.npy', 'y_testing.npy'},
            'Incomplete artifact manifest')
    for name, expected in manifest['files'].items():
        require(Path(name).name == name and name not in ('.', '..'), "Unsafe artifact filename")
        p = root / name
        require(p.stat().st_size == expected['bytes'], f'Size mismatch: {name}')
        with p.open('rb') as stream:
            require(hashlib.file_digest(stream, 'sha256').hexdigest() == expected['sha256'],
                    f'Checksum mismatch: {name}')


def run(root, manifest):
    verify_files(root, manifest)
    import numpy as np
    from ai_edge_litert.interpreter import Interpreter, OpResolverType
    from ai_edge_litert import schema_py_generated as schema
    require(importlib.metadata.version('ai-edge-litert') == '2.4.1' and np.__version__ == '2.5.5',
            'Use pinned LiteRT 2.4.1 / NumPy 2.5.5')
    labels = manifest['labels']
    input_shape = model_contract(manifest)
    features_count = math.prod(input_shape)
    require(len(labels) == 30 and len(set(labels)) == 30, 'Unexpected source taxonomy')
    x = np.load(root/'X_testing.npy', allow_pickle=False, mmap_mode='r')
    y = np.load(root/'y_testing.npy', allow_pickle=False)
    count = manifest['test_vectors']
    require(x.shape == (count, features_count) and x.dtype == np.float32 and y.shape == (count, 4)
            and y.dtype == np.int64, 'Wrong test-vector shape or dtype')
    require(np.isfinite(x).all() and x.min() >= 0 and x.max() <= 1, 'Invalid image features')
    require(y[:, 0].min() >= 1 and y[:, 0].max() <= len(labels)
            and len(set(y[:, 1])) == count, 'Invalid labels or duplicate source IDs')
    studio = json.loads((root/'test_metrics.json').read_text())
    names = {v:k for k,v in vars(schema.BuiltinOperator).items() if isinstance(v,int)}
    result = {'purpose': manifest['purpose'], 'runtime': 'LiteRT 2.4.1 reference CPU, one thread',
              'source_project_id': manifest['source_project_id'],
              'clone_project_id': manifest['clone_project_id'], 'impulse_id': manifest['impulse_id'],
              'training_job_id': manifest.get('training_job_id'), 'models': {},
              'limitations': 'Source test tensors only. Split independence, camera-domain accuracy, unknown/empty/multiple-item rejection and MCU resources are unvalidated. No routing or actuation.'}
    for variant, spec in manifest['models'].items():
        data = (root/spec['file']).read_bytes()
        require(data[4:8] == b'TFL3' and len(data) <= 4*1024*1024, 'Invalid/oversize host artifact')
        fb = schema.Model.GetRootAsModel(data, 0)
        require(fb.Version() == 3 and fb.SubgraphsLength() == 1, 'Unexpected model schema')
        ops = {names.get(fb.OperatorCodes(i).BuiltinCode(), 'CUSTOM'): fb.OperatorCodes(i).Version()
               for i in range(fb.OperatorCodesLength())}
        require(ops == spec['operators'], f'Unexpected {variant} operators')
        interpreter = Interpreter(model_content=data, num_threads=1,
                                  experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
        interpreter.allocate_tensors()
        ins, outs = interpreter.get_input_details(), interpreter.get_output_details()
        require(len(ins) == len(outs) == 1, 'Expected one input/output')
        dtype = np.int8 if variant == 'int8' else np.float32
        for kind, tensor, shape in (('input',ins[0],input_shape), ('output',outs[0],[1,30])):
            require(tensor['shape'].tolist() == shape and tensor['dtype'] == dtype
                    and list(tensor['quantization']) == spec[kind+'_quantization'],
                    f'Wrong {variant} {kind} metadata')
        source = studio['test'][variant]
        require(source['class_names'] == labels, 'Studio label-order mismatch')
        matrix = [[0]*len(labels) for _ in labels]
        digest = hashlib.sha256()
        tied = eligible = eligible_correct = 0
        vectors = []
        started = time.perf_counter()
        for i, features in enumerate(x):
            values = features
            if variant == 'int8':
                scale, zero = ins[0]['quantization']
                values = np.clip(np.floor(features/np.float32(scale)+.5)+zero,-128,127).astype(np.int8)
            interpreter.set_tensor(ins[0]['index'], values.reshape(input_shape))
            interpreter.invoke()
            output = interpreter.get_tensor(outs[0]['index']).reshape(-1)
            digest.update(output.tobytes())
            probs = output.astype(np.float32)
            if variant == 'int8':
                scale, zero = outs[0]['quantization']
                probs = (probs-zero)*scale
            tolerance = len(labels)*spec['output_quantization'][0]/2+1e-6 if variant == 'int8' else 1e-5
            top, tie, confident = rank_scores(probs.tolist(), manifest['source_threshold'], tolerance)
            truth = int(y[i,0])-1
            matrix[truth][top] += 1
            tied += tie
            eligible += confident
            eligible_correct += confident and top == truth
            vectors.append({'sample_id':int(y[i,1]), 'true_index':truth, 'predicted_index':top,
                            'confidence':float(probs[top]), 'tied':tie})
        report = summarize(matrix, labels)
        expected_digest = spec.get('reference_output_sha256')
        if expected_digest:
            require(digest.hexdigest() == expected_digest, f'{variant} output regression')
        report.update(model_sha256=hashlib.sha256(data).hexdigest(), model_bytes=len(data),
                      raw_weights_within_512kib=len(data) <= 512*1024, operators=ops,
                      output_sha256=digest.hexdigest(), host_total_seconds=time.perf_counter()-started,
                      tied_top_scores=tied, source_confidence_threshold=manifest['source_threshold'],
                      confident_count=eligible, confident_correct=eligible_correct,
                      confident_precision=eligible_correct/eligible if eligible else None,
                      correct_and_confident_fraction=eligible_correct/count,
                      studio_accuracy=source['classification_report']['accuracy'],
                      studio_confusion_matches=matrix == source['confusion_matrix'], vectors=vectors)
        result['models'][variant] = report
        print(f'{variant}: {count} vectors, top-1 {100*report["accuracy"]:.2f}%, '
              f'correct and confident {eligible_correct}/{count}; Studio confusion matches={report["studio_confusion_matches"]}', flush=True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--artifacts', type=Path, default=REPO/'build/model-artifacts/ei1181541-impulse1')
    p.add_argument('--manifest', type=Path, default=REPO/'config/pretrained_classifier_676696.json')
    p.add_argument('--report', type=Path, default=REPO/'build/classifier-676696-report.json')
    args = p.parse_args()
    try:
        result = run(args.artifacts, json.loads(args.manifest.read_text()))
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(result,indent=2)+'\n')
        print('No motor decisions; report: '+str(args.report))
    except (ValueError, KeyError, TypeError, OSError, ImportError) as error:
        p.exit(1, str(error)+'\n')


if __name__ == '__main__':
    main()
