"""Inspect the RGB candidate on existing private camera photos, locally only."""
import argparse
import ctypes
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess

from check_preprocessing import SAMPLES
from evaluate_classifier import REPO, model_contract, rank_scores, require, verify_files


def run(captures, artifacts, manifest):
    import numpy as np
    from PIL import Image
    from ai_edge_litert.interpreter import Interpreter, OpResolverType
    verify_files(artifacts, manifest)
    require(model_contract(manifest) == [1,96,96,3], 'Only the reviewed RGB experiment is supported')
    require(importlib.metadata.version('ai-edge-litert') == '2.4.1' and np.__version__ == '2.5.5',
            'Use pinned host dependencies')
    require(manifest['models']['int8']['reference_output_sha256'], 'Run and pin the source benchmark first')
    compiler = os.environ.get('CC') or shutil.which('gcc') or shutil.which('clang')
    require(compiler, 'Native C compiler required')
    libpath = REPO/'build/host'/('rgb_capture_crop.dll' if os.name == 'nt' else 'rgb_capture_crop.so')
    libpath.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([compiler, '-shared', '-O2', '-Icomponents/fsm', 'components/fsm/image.c',
                    '-o', str(libpath)], cwd=REPO, check=True)
    lib = ctypes.CDLL(str(libpath))
    lib.image_center_crop.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint,
                                     ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint]
    lib.image_center_crop.restype = ctypes.c_bool
    runner = Interpreter(model_path=str(artifacts/'model.tflite'), num_threads=1,
                         experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
    runner.allocate_tensors()
    ins, outs = runner.get_input_details(), runner.get_output_details()
    require(len(ins) == len(outs) == 1, 'Wrong tensor count')
    for kind, tensor, shape in (('input',ins[0],[1,96,96,3]),('output',outs[0],[1,30])):
        require(tensor['dtype'] == np.int8 and tensor['shape'].tolist() == shape
                and list(tensor['quantization']) == manifest['models']['int8'][kind+'_quantization'],
                'Tensor contract mismatch')
    records = []
    for prefix in SAMPLES.values():
        paths = list(captures.glob(prefix+'*.jpg'))
        require(len(paths) == 1, 'Expected one original per reviewed prefix')
        path = paths[0]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        require(path.name.split('.')[1] == digest, 'Original image checksum mismatch')
        with Image.open(path) as img:
            require(img.size == (320,240) and img.format == 'JPEG', 'Unexpected camera image')
            rgb = np.array(img.convert('RGB'),dtype=np.uint8)
        cropped = np.empty((96,96,3),dtype=np.uint8)
        require(lib.image_center_crop(rgb.ctypes.data,320,240,cropped.ctypes.data,96,96), 'Crop failed')
        scale, zero = ins[0]['quantization']
        values = np.clip(np.floor(cropped.astype(np.float32)/255/np.float32(scale)+.5)+zero,
                         -128,127).astype(np.int8)
        runner.set_tensor(ins[0]['index'],values.reshape(1,96,96,3)); runner.invoke()
        scale,zero = outs[0]['quantization']
        scores = (runner.get_tensor(outs[0]['index']).reshape(-1).astype(np.float32)-zero)*scale
        top,tied,confident = rank_scores(scores.tolist(),manifest['source_threshold'],30*scale/2+1e-6)
        record = dict(scene=prefix.split('.')[0],source_sha256=digest,
                      predicted_label=manifest['labels'][top],confidence=float(scores[top]),
                      tied=tied,above_source_threshold=confident,bin=None,
                      probabilities=scores.tolist())
        records.append(record)
        print(f'{record["scene"]}: {record["predicted_label"]} {record["confidence"]:.4f}; no bin')
    return dict(purpose='Private saved-image diagnostic; no actuation or upload',
                model_sha256=manifest['files']['model.tflite']['sha256'],samples=records,
                limitations='12 correlated handheld pilot photos. These images were not used in this public-model training. Pillow JPEG decoding plus actual firmware center-crop; no ESP32 decoder/kernel parity or real-world accuracy claim. No validated rejection threshold.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures',type=Path,default=REPO/'captures/session01')
    parser.add_argument('--artifacts',type=Path,default=REPO/'build/model-artifacts/ei1181541-impulse3')
    parser.add_argument('--manifest',type=Path,default=REPO/'config/classifier_1181541_rgb.json')
    parser.add_argument('--report',type=Path,default=REPO/'build/classifier-rgb-saved-captures.json')
    args=parser.parse_args()
    try:
        report=run(args.captures,args.artifacts,json.loads(args.manifest.read_text()))
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,indent=2)+'\n')
    except (ValueError,KeyError,TypeError,OSError,ImportError,subprocess.CalledProcessError) as error:
        parser.exit(1,str(error)+'\n')


if __name__ == '__main__':
    main()
