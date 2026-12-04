"""Evaluate the private three-category baseline; never installs or actuates."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path

from evaluate_classifier import require, rank_scores, summarize

REPO = Path(__file__).resolve().parents[2]
LABELS = ['hazardous', 'organic', 'recyclable', 'unknown']


def thresholds_from_validation(vectors, quantum):
    thresholds = {}
    for label in LABELS[:3]:
        predicted = [v for v in vectors if v['prediction'] == label and not v['tied']]
        wrong = [v['confidence'] for v in predicted if v['truth'] != label]
        correct = [v['confidence'] for v in predicted if v['truth'] == label]
        boundary = max(wrong) + quantum if wrong else min(correct, default=1.0)
        thresholds[label] = boundary if any(x >= boundary for x in correct) else None
    return thresholds


def rejection_summary(vectors, thresholds):
    accepted = [v for v in vectors if not v['tied'] and v['prediction'] != 'unknown'
                and thresholds[v['prediction']] is not None
                and v['confidence'] >= thresholds[v['prediction']]]
    return dict(accepted=len(accepted), rejected=len(vectors)-len(accepted),
                accepted_correct=sum(v['truth'] == v['prediction'] for v in accepted),
                accepted_wrong=sum(v['truth'] != v['prediction'] for v in accepted),
                unknown_false_accepts=sum(v['truth'] == 'unknown' for v in accepted),
                hazardous_wrong_bin=sum(v['truth'] == 'hazardous' and v['prediction'] != 'hazardous' for v in accepted),
                hazardous_correct_accepts=sum(v['truth'] == v['prediction'] == 'hazardous' for v in accepted))


def run(root, manifest, split, frozen):
    import numpy as np
    from ai_edge_litert.interpreter import Interpreter, OpResolverType
    from ai_edge_litert import schema_py_generated as schema
    require(manifest['project_id'] == 1168582 and manifest['impulse_id'] == 2
            and manifest['training_job_id'] == 57098066 and not manifest['deployment_accepted'],
            'Wrong experiment contract')
    require(manifest['labels'] == LABELS and manifest['input_shape'] == [1,96,96,3]
            and manifest['resize_mode'] == 'fit-shortest-axis', 'Wrong label/preprocessing contract')
    require(importlib.metadata.version('ai-edge-litert') == '2.4.1' and np.__version__ == '2.5.5',
            'Use existing pinned model-smoke-venv')
    suffix = 'testing' if split == 'test' else 'validation'
    names = ['model.tflite','model_float32.tflite','source_metrics.json',f'X_{suffix}.npy',f'y_{suffix}.npy']
    if split == 'test': names.append('test_metrics.json')
    for name in names:
        data = (root/name).read_bytes()
        require(len(data) == manifest['files'][name]['bytes'] and
                hashlib.sha256(data).hexdigest() == manifest['files'][name]['sha256'], 'Artifact changed: '+name)
    x = np.load(root/f'X_{suffix}.npy',allow_pickle=False)
    y = np.load(root/f'y_{suffix}.npy',allow_pickle=False)
    count = 49 if split == 'validation' else 48
    require(x.shape == (count,27648) and x.dtype == np.float32 and np.isfinite(x).all()
            and x.min() >= 0 and x.max() <= 1, 'Invalid RGB tensors')
    require(y.shape == (count,4) and y.dtype == np.int64 and y[:,0].min() >= 1
            and y[:,0].max() <= 4 and len(set(y[:,1])) == count, 'Invalid labels/sample IDs')
    source = json.loads((root/'source_metrics.json').read_text(encoding='utf-8'))['validation']
    test_source = json.loads((root/'test_metrics.json').read_text(encoding='utf-8'))['test'] if split == 'test' else {}
    operators = {v:k for k,v in vars(schema.BuiltinOperator).items() if isinstance(v,int)}
    result = dict(project_id=1168582,impulse_id=2,training_job_id=57098066,
                  split=split, deployment_accepted=False, runtime='LiteRT 2.4.1 reference CPU',models={})
    for variant, filename in [('int8','model.tflite'),('float32','model_float32.tflite')]:
        data = (root/filename).read_bytes()
        fb = schema.Model.GetRootAsModel(data,0)
        require(data[4:8] == b'TFL3' and fb.SubgraphsLength() == 1, 'Invalid TFLite graph')
        ops = {operators.get(fb.OperatorCodes(i).BuiltinCode(),'CUSTOM'):fb.OperatorCodes(i).Version()
               for i in range(fb.OperatorCodesLength())}
        require(set(ops) <= {'CONV_2D','DEPTHWISE_CONV_2D','PAD','MEAN','FULLY_CONNECTED','SOFTMAX','RESHAPE'},
                'Unexpected MCU operation')
        interpreter = Interpreter(model_content=data,num_threads=1,
                                  experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
        interpreter.allocate_tensors()
        ins,outs = interpreter.get_input_details(),interpreter.get_output_details()
        require(len(ins) == len(outs) == 1, 'Expected single input/output')
        a,b = ins[0],outs[0]
        dtype = np.int8 if variant == 'int8' else np.float32
        require(a['shape'].tolist() == [1,96,96,3] and b['shape'].tolist() == [1,4]
                and a['dtype'] == b['dtype'] == dtype, 'Model tensor contract mismatch')
        if variant == 'int8':
            require(list(a['quantization']) == manifest['input_quantization'] and
                    list(b['quantization']) == manifest['output_quantization'], 'Quantization mismatch')
        matrix, vectors, digest = [[0]*4 for _ in range(4)], [], hashlib.sha256()
        for index, features in enumerate(x):
            values = features
            if variant == 'int8':
                scale,zero = a['quantization']
                values = np.clip(np.floor(features/np.float32(scale)+.5)+zero,-128,127).astype(np.int8)
            interpreter.set_tensor(a['index'],values.reshape(a['shape']))
            interpreter.invoke()
            raw = interpreter.get_tensor(b['index']).reshape(-1)
            digest.update(raw.tobytes())
            scores = raw.astype(np.float32)
            if variant == 'int8': scores = (scores-b['quantization'][1])*b['quantization'][0]
            top,tie,_ = rank_scores(scores.tolist(),0,0.008 if variant=='int8' else 1e-5)
            truth = int(y[index,0])-1
            matrix[truth][top] += 1
            vectors.append(dict(sample_id=int(y[index,1]),truth=LABELS[truth],prediction=LABELS[top],
                                confidence=float(scores[top]),tied=tie,scores=scores.tolist()))
        report = summarize(matrix,LABELS)
        report.update(model_sha256=hashlib.sha256(data).hexdigest(),model_bytes=len(data),
                      operators=ops,output_sha256=digest.hexdigest(),vectors=vectors)
        if split == 'validation':
            require(source[variant]['class_names'] == LABELS, 'Studio label order mismatch')
            report['studio_confusion_matches'] = matrix == source[variant]['confusion_matrix']
        elif variant in test_source:
            require(test_source[variant]['class_names'] == LABELS, 'Studio test label order mismatch')
            report['studio_confusion_matches'] = matrix == test_source[variant]['confusion_matrix']
        result['models'][variant] = report
    if split == 'validation':
        thresholds = thresholds_from_validation(result['models']['int8']['vectors'],1/256)
    else:
        require(frozen is not None and frozen['split'] == 'validation' and
                frozen['models']['int8']['model_sha256'] == result['models']['int8']['model_sha256'],
                'Test requires frozen validation policy for this model')
        require(not (set(y[:,1]) & {v['sample_id'] for v in frozen['models']['int8']['vectors']}),
                'Validation/test sample overlap')
        thresholds = frozen['diagnostic_thresholds']
        require(thresholds == manifest['frozen_validation_thresholds'], 'Frozen policy changed')
    result['diagnostic_thresholds'] = thresholds
    result['rejection'] = rejection_summary(result['models']['int8']['vectors'],thresholds)
    result['limitations'] = 'Diagnostic thresholds only; no motor policy approval, no physical-object independence guarantee or ESP32 timing/memory measurement.'
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('split',choices=['validation','test'])
    p.add_argument('--artifacts',type=Path,default=REPO/'build/model-artifacts/ei1168582-impulse2')
    p.add_argument('--manifest',type=Path,default=REPO/'config/private_research_model.json')
    p.add_argument('--validation-report',type=Path,default=REPO/'build/private-research-validation.json')
    p.add_argument('--report',type=Path,required=True)
    args=p.parse_args()
    frozen=json.loads(args.validation_report.read_text(encoding='utf-8')) if args.split=='test' else None
    result=run(args.artifacts,json.loads(args.manifest.read_text(encoding='utf-8')),args.split,frozen)
    args.report.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='models'},indent=2))
    for variant,r in result['models'].items():
        print(variant, 'accuracy',r['accuracy'],'Studio matches',r.get('studio_confusion_matches'))


if __name__ == '__main__':
    main()
