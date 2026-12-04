"""Private GD research subset: bounded download, explicit review, grouped splits."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import random
import shutil
import struct
import urllib.request
import zipfile
import zlib

from PIL import Image, ImageDraw, ImageOps

from dataset import digest, safe_file, write_json

REPO = Path(__file__).resolve().parents[2]
URL = 'https://data.mendeley.com/public-files/datasets/x863v66fv3/files/3eed91ee-c935-44ca-96be-f576bd429f8c/file_downloaded'
ARCHIVE_BYTES = 1224132688
SEED = 1168582
LABELS = {'recyclable', 'organic', 'hazardous', 'unknown'}


def private_root(root):
    root = root.resolve()
    if not root.is_relative_to(REPO / 'datasets'):
        raise ValueError('Keep downloaded/derived images in ignored datasets/')
    root.mkdir(parents=True, exist_ok=True)
    return root


def byte_range(start, end):
    request = urllib.request.Request(URL + f'?review_range={start}', headers={
        'Range': f'bytes={start}-{end}', 'User-Agent': 'waste-sorter-private-research/1.0'})
    with urllib.request.urlopen(request, timeout=45) as response:
        if response.status != 206 or response.headers.get('Content-Range') != f'bytes {start}-{end}/{ARCHIVE_BYTES}':
            raise ValueError('Server did not honor bounded range')
        data = response.read(end-start+2)
    if len(data) != end-start+1:
        raise ValueError('Unexpected range length')
    return data


def archive_index(root, cached):
    if cached and cached.exists():
        rows = json.loads(cached.read_text())
    else:
        tail = byte_range(ARCHIVE_BYTES-65558, ARCHIVE_BYTES-1)
        pos = tail.rfind(b'PK\x05\x06')
        if pos < 0:
            raise ValueError('ZIP end record missing')
        end = struct.unpack_from('<4s4H2LH', tail, pos)
        size, offset = end[5], end[6]
        central = byte_range(offset, offset+size-1)
        with zipfile.ZipFile(io.BytesIO(central+tail[pos:])) as archive:
            rows = [{'name': x.filename, 'size': x.file_size, 'compressed_size': x.compress_size,
                     'offset': x.header_offset+offset, 'method': x.compress_type, 'crc': x.CRC}
                    for x in archive.infolist()]
    if len(rows) != 35168 or sum(x['size'] < 0 for x in rows):
        raise ValueError('Unexpected archive index')
    write_json(root / 'archive-index.json', rows)
    return rows


def extract_entry(entry, data):
    if data[:4] != b'PK\x03\x04':
        raise ValueError('Invalid local ZIP header')
    name_len, extra_len = struct.unpack_from('<HH', data, 26)
    offset = 30+name_len+extra_len
    if data[30:30+name_len].decode('utf-8') != entry['name']:
        raise ValueError('ZIP filename mismatch')
    compressed = data[offset:offset+entry['compressed_size']]
    if entry['method'] not in (0, 8):
        raise ValueError('Unsupported compression')
    payload = zlib.decompress(compressed, -15) if entry['method'] == 8 else compressed
    if len(payload) != entry['size'] or zlib.crc32(payload) & 0xffffffff != entry['crc']:
        raise ValueError('ZIP sample integrity failed')
    return payload


def fetch(root, cached):
    if (root / 'candidates.json').exists():
        raise ValueError('Do not overwrite a reviewed candidate pool; use replay for the locked selection')
    entries = archive_index(root, cached)
    rng, chosen = random.Random(SEED), []
    quotas = {'battery': 180, 'organic': 180, 'cardboard': 36, 'paper': 36,
              'plastic': 36, 'glass': 36, 'metal': 36, 'textile': 90}
    for label, count in quotas.items():
        candidates = [x for x in entries if x['name'].split('/')[1] == label
                      and Path(x['name']).name.startswith('gd_')]
        chosen.extend(rng.sample(sorted(candidates, key=lambda x: x['name']), count))
    def download(pair):
        i, entry = pair
        path = f"originals/{Path(entry['name']).name}"
        target = safe_file(root, path)
        if not target.exists():
            data = byte_range(entry['offset'], entry['offset']+entry['compressed_size']+2047)
            payload = extract_entry(entry, data)
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(payload)
        payload = target.read_bytes()
        if len(payload) != entry['size'] or zlib.crc32(payload) & 0xffffffff != entry['crc']:
            raise ValueError('Cached image integrity failed')
        with Image.open(target) as image:
            image.load()
            dimensions = list(image.size)
        raw = entry['name'].split('/')[1]
        proposed = {'battery': 'hazardous', 'organic': 'organic', 'textile': 'unknown'}.get(raw, 'recyclable')
        return {'id': i, 'path': path, 'archive_path': entry['name'], 'sha256': digest(target),
                'dimensions': dimensions, 'raw_label': raw, 'proposed_label': proposed,
                'label': None, 'group': None, 'reviewed': False, 'exclude_reason': None}
    rows = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for row in pool.map(download, enumerate(chosen)):
            rows.append(row)
            if len(rows) % 90 == 0:
                print(f'Checked {len(rows)}/{len(chosen)} samples', flush=True)
    write_json(root / 'candidates.json', {'seed': SEED, 'records': rows})
    sheets(root, rows)
    return {'downloaded': len(rows), 'raw_classes': dict(Counter(x['raw_label'] for x in rows))}


def sheets(root, rows, stem='review'):
    folder = root / stem
    folder.mkdir(exist_ok=True)
    for start in range(0, len(rows), 30):
        canvas = Image.new('RGB', (1200, 1020), 'white')
        draw = ImageDraw.Draw(canvas)
        for n, row in enumerate(rows[start:start+30]):
            with Image.open(safe_file(root, row['path'])) as source:
                thumb = ImageOps.exif_transpose(source).convert('RGB')
                thumb.thumbnail((195, 175))
                x, y = (n % 6)*200, (n//6)*204
                canvas.paste(thumb, (x, y))
                draw.text((x+2,y+177), f"{row['id']} {row['raw_label']}", fill='black')
        canvas.save(folder / f'sheet-{start//30+1:02}.jpg', quality=90)


def group_similar(root, rows):
    parents = list(range(len(rows)))
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    def union(a,b):
        parents[find(b)] = find(a)
    signatures = []
    pairs = []
    for i, row in enumerate(rows):
        with Image.open(safe_file(root,row['path'])) as image:
            gray = ImageOps.exif_transpose(image).convert('L').resize((9,8))
            px = list(gray.get_flattened_data())
        dh = sum((px[y*9+x] > px[y*9+x+1]) << (y*8+x) for y in range(8) for x in range(8))
        for j, other in enumerate(rows[:i]):
            distance = (dh ^ signatures[j]).bit_count()
            if row['sha256'] == other['sha256'] or distance <= 6 or row['group'] == other['group']:
                union(i,j)
                if distance <= 6:
                    pairs.append([row['id'],other['id'],distance])
        signatures.append(dh)
    for i,row in enumerate(rows):
        row['split_group'] = 'visual-'+str(rows[find(i)]['id'])
    return pairs


def assign_splits(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row['split_group']].append(row)
    rng = random.Random(SEED)
    keys = sorted(groups)
    rng.shuffle(keys)
    totals = Counter(x['label'] for x in rows)
    used = {s:Counter() for s in ['training','validation','test']}
    ratios = {'training':.6,'validation':.2,'test':.2}
    for key in sorted(keys,key=lambda k:-len(groups[k])):
        count = Counter(x['label'] for x in groups[key])
        # Assign entire connected groups; never balance by moving individual images.
        split = 'training' if any(x.get('training_only') for x in groups[key]) else min(
            ratios, key=lambda s: sum((used[s][c]+count[c])/(totals[c]*ratios[s]) for c in count))
        for row in groups[key]: row['split'] = split
        used[split].update(count)
    return {s:dict(c) for s,c in used.items()}


def balance(rows):
    rng = random.Random(SEED)
    selected = []
    for label in ['hazardous', 'organic', 'recyclable']:
        pool = [x for x in rows if x['label'] == label]
        selected.extend(rng.sample(pool, min(60, len(pool))))
    # Balance reject types as well as waste classes; retain original empty-camera
    # examples together in training rather than invent independent holdouts.
    pools = defaultdict(list)
    for row in rows:
        if row['label'] == 'unknown':
            kind = row['raw_label'] if row['raw_label'] in {'battery','organic','textile','background'} else 'other'
            pools[kind].append(row)
    for kind, pool in sorted(pools.items()):
        selected.extend(pool if kind == 'background' else rng.sample(pool, min(15, len(pool))))
    return sorted(selected, key=lambda x:x['id'])


def prepare(root):
    review = json.loads((root/'reviewed.json').read_text())
    candidates = json.loads((root/'candidates.json').read_text())['records']
    rows = []
    for row in candidates:
        note = review.get(str(row['id']))
        if not note or not note.get('reviewed'):
            raise ValueError(f"Unreviewed sample {row['id']}")
        if note.get('exclude_reason'):
            continue
        if note.get('label') not in LABELS or not note.get('group'):
            raise ValueError('Accepted sample needs explicit label/group')
        if digest(safe_file(root,row['path'])) != row['sha256']:
            raise ValueError('Reviewed image changed')
        rows.append({**row,**note})
    hashes, unique = set(), []
    for row in rows:
        if row['sha256'] not in hashes:
            hashes.add(row['sha256'])
            unique.append(row)
    exact_removed = len(rows)-len(unique)
    unique = balance(unique)
    pairs = group_similar(root,unique)
    counts = assign_splits(unique)
    for split in counts:
        if any(counts[split].get(label,0)<10 for label in ['recyclable','organic','hazardous','unknown']):
            raise ValueError('Insufficient held-out support for a core research class')
    write_prepared(root, unique, counts)
    report={'schema':1,'seed':SEED,'purpose':'private_noncommercial_research','deployment_accepted':False,
            'source':'GD declared MIT, curated from MWCD v1 declared CC BY 4.0',
            'class_split_counts':counts,'exact_duplicates_removed':exact_removed,
            'near_pairs_grouped':pairs,'records':unique,
            'limitations':['Visual and dHash grouping reduce leakage but cannot prove physical identity in web photographs.',
                           'Background/domain coverage is limited; no hardware actuation approval.']}
    write_json(root/'prepared-manifest.json',report)
    return {k:v for k,v in report.items() if k not in ['records','near_pairs_grouped']}


def write_prepared(root, rows, counts):
    output = root/'prepared'
    if output.exists(): raise ValueError('Do not overwrite a prepared dataset')
    for split in counts:
        folder = output/split
        folder.mkdir(parents=True)
        records=[]
        for row in (r for r in rows if r['split']==split):
            filename = f"{row['label']}.{row['sha256']}.jpg"
            with Image.open(safe_file(root,row['path'])) as source:
                image = ImageOps.exif_transpose(source).convert('RGB')
                image.save(folder/filename,quality=95)
            if row.get('prepared_sha256') and digest(folder/filename) != row['prepared_sha256']:
                raise ValueError('Prepared JPEG changed; check the pinned Pillow version')
            records.append({'path':filename,'name':filename,'category': 'testing' if split=='test' else split,
                'label':{'type':'label','label':row['label']},
                'metadata':{'source':row.get('source','GD via MWCD v1'),'source_sha256':row['sha256'],
                            'group':row['split_group'],'purpose':'private_noncommercial_research'}})
        write_json(folder/'info.labels',{'version':1,'files':records})


def validate_lock(rows):
    hashes, groups = set(), {}
    counts = {split: Counter() for split in ['training', 'validation', 'test']}
    for row in rows:
        if row['label'] not in LABELS or row['split'] not in counts:
            raise ValueError('Unsupported label/split')
        if row['sha256'] in hashes or groups.setdefault(row['split_group'], row['split']) != row['split']:
            raise ValueError('Duplicate image or group crosses splits')
        if row.get('training_only') and row['split'] != 'training':
            raise ValueError('Camera background must remain training-only')
        hashes.add(row['sha256'])
        counts[row['split']][row['label']] += 1
    return {split: dict(count) for split, count in counts.items()}


def replay(root, lock_path, cached, source_cache=None):
    if (root/'prepared').exists():
        raise ValueError('Do not overwrite a prepared dataset')
    source_cache = (source_cache or REPO/'datasets/private-gd-research').resolve()
    if not source_cache.is_relative_to(REPO/'datasets'):
        raise ValueError('Source cache must remain in ignored datasets/')
    lock = json.loads(lock_path.read_text())
    rows = lock['records']
    counts = validate_lock(rows)
    if counts != lock['class_split_counts']:
        raise ValueError('Locked split counts changed')
    entries = {x['name']: x for x in archive_index(root, cached)}
    for row in rows:
        target = safe_file(root, row['path'])
        if not target.exists():
            target.parent.mkdir(exist_ok=True)
            existing = safe_file(source_cache, row['path'])
            if existing.exists():
                if digest(existing) != row['sha256']:
                    raise ValueError('Cached source checksum mismatch')
                shutil.copyfile(existing, target)
            elif row['archive_path']:
                entry = entries[row['archive_path']]
                if not Path(entry['name']).name.startswith('gd_'):
                    raise ValueError('Only the reviewed GD source is allowed')
                data = byte_range(entry['offset'], entry['offset']+entry['compressed_size']+2047)
                target.write_bytes(extract_entry(entry, data))
            else:
                source = REPO/'captures/session01'/f"background.{row['sha256']}.jpg"
                if not source.exists():
                    raise ValueError('Private original camera background is missing: '+str(source))
                shutil.copyfile(source, target)
        if digest(target) != row['sha256']:
            raise ValueError('Locked source checksum mismatch')
    write_prepared(root, rows, counts)
    write_json(root/'prepared-manifest.json', lock)
    return {'replayed_images': len(rows), 'class_split_counts': counts}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['fetch','prepare','replay'])
    parser.add_argument('--root',type=Path,default=REPO/'datasets/private-gd-research')
    parser.add_argument('--cached-index',type=Path)
    parser.add_argument('--lock',type=Path,default=REPO/'config/private_research_selection.json')
    parser.add_argument('--source-cache',type=Path,default=REPO/'datasets/private-gd-research')
    args=parser.parse_args()
    root=private_root(args.root)
    if args.command == 'fetch':
        result = fetch(root,args.cached_index)
    elif args.command == 'replay':
        result = replay(root,args.lock,args.cached_index,args.source_cache)
    else:
        result = prepare(root)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
