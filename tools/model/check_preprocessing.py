"""Compare actual firmware crop/quantization code with Studio's saved pilot features."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare_tflite import REPO, require, verify_files

# IDs are from the Studio acquisition rows and the downloaded y_training.npy.
SAMPLES = {
    3257600854: 'paper.a6bc4df2', 3257600853: 'unknown.44bfebd6',
    3257600840: 'unknown.bf8010e0', 3257600835: 'background.b33c3903',
    3257600832: 'background.7d47b4e8', 3257600831: 'multiple_items.8faa25be',
    3257600828: 'paper.f5801d4f', 3257600827: 'paper.61ec6cda',
    3257600826: 'multiple_items.fc660bc7', 3257600809: 'unknown.6a935bc7',
    3257600806: 'multiple_items.20f43916', 3257600805: 'background.a9e2a905',
}


def main():
    import numpy as np
    from PIL import Image
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', type=Path, default=REPO / 'captures/session01')
    parser.add_argument('--artifacts', type=Path, default=REPO / 'build/model-artifacts/ei1168582-pilot1')
    parser.add_argument('--manifest', type=Path, default=REPO / 'config/tflite_pilot_1168582_v1.json')
    parser.add_argument('--report', type=Path, default=REPO / 'build/tflite-preprocessing.json')
    args = parser.parse_args()
    m = json.loads(args.manifest.read_text()); verify_files(args.artifacts, m)
    compiler = os.environ.get('CC') or shutil.which('gcc') or shutil.which('clang')
    require(compiler, 'A native C compiler is required')
    libpath = REPO / 'build/host' / ('tflite_pixels.dll' if os.name == 'nt' else 'tflite_pixels.so')
    libpath.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([compiler, '-shared', '-O2', '-Icomponents/fsm', '-Icomponents/vision',
                    'components/fsm/image.c', 'components/vision/tflite_pixels.c', '-lm', '-o', str(libpath)],
                   cwd=REPO, check=True)
    lib = ctypes.CDLL(str(libpath))
    ptr = ctypes.c_void_p
    lib.image_center_crop.argtypes = [ptr, ctypes.c_uint, ctypes.c_uint, ptr, ctypes.c_uint, ctypes.c_uint]
    lib.image_center_crop.restype = ctypes.c_bool
    lib.tflite_quantize_rgb.argtypes = [ptr, ctypes.c_size_t, ptr, ctypes.c_size_t, ctypes.c_float, ctypes.c_int]
    lib.tflite_quantize_rgb.restype = ctypes.c_bool
    x = np.load(args.artifacts / 'X_training.npy', allow_pickle=False)
    y = np.load(args.artifacts / 'y_training.npy', allow_pickle=False)
    records = []
    for index, annotation in enumerate(y):
        sample_id = int(annotation[1]); prefix = SAMPLES[sample_id]
        paths = list(args.captures.glob(prefix + '*.jpg'))
        require(len(paths) == 1, 'Source sample missing or ambiguous')
        path = paths[0]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == path.name.split('.')[1], 'Source checksum mismatch')
        with Image.open(path) as img:
            require(img.size == (320, 240), 'Wrong source resolution')
            rgb = np.array(img.convert('RGB'), dtype=np.uint8)
        cropped = np.empty((96,96,3), dtype=np.uint8)
        require(lib.image_center_crop(rgb.ctypes.data, 320, 240, cropped.ctypes.data, 96, 96), 'Firmware crop failed')
        quantized = np.empty(9216, dtype=np.int8)
        require(lib.tflite_quantize_rgb(cropped.ctypes.data, 9216, quantized.ctypes.data, 9216,
                                       m['input_quantization'][0], m['input_quantization'][1]), 'Quantization failed')
        pixels = cropped.reshape(-1,3).astype(np.float32)
        gray = (pixels[:,0]*np.float32(.299) + pixels[:,1]*np.float32(.587) + pixels[:,2]*np.float32(.114))/np.float32(255)
        reference = np.clip(np.floor(gray / np.float32(m['input_quantization'][0])+.5)
                            + m['input_quantization'][1], -128, 127).astype(np.int8)
        require(np.array_equal(reference, quantized), 'C grayscale/quantization differs from independent reference')
        studio_q = np.clip(np.floor(x[index] / np.float32(m['input_quantization'][0])+.5)
                           + m['input_quantization'][1], -128, 127).astype(np.int8)
        delta = np.abs(gray - x[index])
        records.append({'sample_id':sample_id, 'source_sha256':path.name.split('.')[1],
                        'normalized_mean_absolute_error_vs_studio':float(delta.mean()),
                        'normalized_max_absolute_error_vs_studio':float(delta.max()),
                        'quantized_pixel_mismatch_fraction_vs_studio':float(np.mean(quantized != studio_q)),
                        'upper_saturation_fraction':float(np.mean(quantized == 127))})
    report = {'purpose':'preprocessing comparison, not accuracy validation', 'source_images':len(records),
              'c_grayscale_quantization_matches_reference':True, 'samples':records,
              'limitations':'Pillow decodes JPEG on host; firmware uses esp_jpeg. Existing bilinear center-crop is not claimed bit-identical to Studio resizing/decoding. Motion remains disabled.'}
    args.report.write_text(json.dumps(report, indent=2)+'\n')
    print('PASS: 12 originals decode/crop; actual C grayscale and quantization match independent reference.')
    print('Studio feature MAE range:', min(r['normalized_mean_absolute_error_vs_studio'] for r in records),
          max(r['normalized_mean_absolute_error_vs_studio'] for r in records))


if __name__ == '__main__':
    main()
