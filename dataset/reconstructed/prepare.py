#!/usr/bin/env python3
"""Reconstructed utilities, NOT the historical dataset-generation scripts.
All writes go to new output directories; no original image or label is deleted.
"""
import argparse
import csv
import itertools
import json
import math
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path

CLASSES = ['bottle', 'bowl', 'cup', 'fork', 'glass', 'knife', 'plate', 'scissors', 'spoon']
EXT = {'.jpg', '.jpeg', '.png', '.bmp', '.webp', '.tif', '.tiff'}
SPLITS = ('train', 'valid', 'test')


def pairs(images, labels):
    """Flat image/label folders, strict one-to-one pairing by stem."""
    images, labels = Path(images), Path(labels)
    if not images.is_dir() or not labels.is_dir():
        raise FileNotFoundError(f'{images} or {labels}')
    found = {}
    for p in sorted(images.iterdir()):
        if p.is_file() and p.suffix.lower() in EXT:
            if p.stem in found:
                raise ValueError(f'Duplicate stem: {p.stem}')
            found[p.stem] = p
    lab = {p.stem: p for p in labels.glob('*.txt') if p.is_file()}
    if found.keys() != lab.keys():
        raise ValueError(f'Unpaired stems: images={sorted(found.keys()-lab.keys())[:5]}, labels={sorted(lab.keys()-found.keys())[:5]}')
    return [(found[k], lab[k]) for k in sorted(found)]


def read_label(path, max_classes=None):
    rows = []
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():
            continue
        p = line.split()
        if len(p) != 5:
            raise ValueError(f'Expected detection annotation: {path}: {line}')
        c = int(p[0]); v = list(map(float, p[1:]))
        if c < 0 or (max_classes is not None and c >= max_classes) or not all(math.isfinite(x) and 0 <= x <= 1 for x in v) or min(v[2:]) <= 0:
            raise ValueError(f'Invalid annotation: {path}: {line}')
        rows.append((c, p[1:]))
    return rows


def newdir(path):
    path = Path(path); path.mkdir(parents=True, exist_ok=False); return path


def csv_write(path, header, rows):
    with Path(path).open('x', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def copy_pair(pair, out, split=None, prefix='', mapped=None):
    im, lab = pair; name = prefix + im.stem
    dest_i = out / 'images'; dest_l = out / 'labels'
    if split:
        dest_i /= split; dest_l /= split
    dest_i.mkdir(parents=True, exist_ok=True); dest_l.mkdir(parents=True, exist_ok=True)
    i, l = dest_i / (name + im.suffix.lower()), dest_l / (name + '.txt')
    if i.exists() or l.exists(): raise FileExistsError(name)
    shutil.copy2(im, i)
    if mapped is None: shutil.copy2(lab, l)
    else: l.write_text(''.join(f'{c} {" ".join(v)}\n' for c,v in mapped), encoding='utf-8')
    return i.relative_to(out).as_posix()


def write_yaml(out, external=False):
    import yaml
    paths = dict(train='images/test', val='images/test', test='images/test') if external else dict(train='images/train', val='images/valid', test='images/test')
    (out/'data.yaml').write_text(yaml.safe_dump(dict(path=str(out.resolve()), **paths, nc=9, names=CLASSES), sort_keys=False), encoding='utf-8')


def sample(args):
    data = pairs(args.images,args.labels)
    if not 0 <= args.count <= len(data): raise ValueError('Invalid sample count')
    chosen = random.Random(args.seed).sample(data,args.count)
    out = newdir(args.output)
    rows = [(im.name,copy_pair((im,lab),out)) for im,lab in chosen]
    csv_write(out/'sampling_manifest.csv',['source_image','output_image'],rows)
    (out/'sampling_config.json').write_text(json.dumps({'count':args.count,'seed':args.seed},indent=2))


def merge(args):
    """JSON manifest lists flat paired folders and explicit ID mappings; optional prefix and sample count."""
    config = json.loads(args.manifest.read_text()); base = args.manifest.parent
    plans=[]; prefixes=set()
    for source in config['sources']:
        prefix=source['prefix']
        if not prefix or not all(c.isalnum() or c in '-_' for c in prefix) or prefix in prefixes: raise ValueError('Unique safe source prefix required')
        prefixes.add(prefix)
        mapping={int(k):v for k,v in source['mapping'].items()}
        if any(v is not None and (not isinstance(v,int) or not 0<=v<9) for v in mapping.values()): raise ValueError('Invalid target ID')
        data=pairs(base/source['images'],base/source['labels'])
        if 'count' in source: data=random.Random(source.get('seed',args.seed)).sample(data,source['count'])
        for pair in data:
            old=read_label(pair[1]); mapped=[]
            for c,v in old:
                if c not in mapping: raise ValueError(f'Unmapped class {c} in {pair[1]}')
                if mapping[c] is not None: mapped.append((mapping[c],v))
            if old and not mapped and not source.get('keep_removed_only_as_negative',False): continue
            plans.append((pair,prefix+'_',mapped))
    out=newdir(args.output); rows=[]
    for pair,prefix,mapped in plans: rows.append((prefix,pair[0].name,copy_pair(pair,out,prefix=prefix,mapped=mapped)))
    csv_write(out/'merge_manifest.csv',['source_prefix','source_image','output_image'],rows)
    shutil.copy2(args.manifest,out/'source_manifest.json')


def remap(args):
    """Preserve existing split membership while remapping IDs; optionally resize images."""
    mapping={int(k):v for k,v in json.loads(args.mapping.read_text()).items()}
    if any(v is not None and (not isinstance(v,int) or not 0<=v<9) for v in mapping.values()): raise ValueError('Invalid target ID')
    splits=['test'] if args.external else SPLITS
    data=split_pairs(args.input,splits); plan=[]
    for split_name,pair in data:
        old=read_label(pair[1]); mapped=[]
        for c,v in old:
            if c not in mapping: raise ValueError(f'Unmapped class {c} in {pair[1]}')
            if mapping[c] is not None: mapped.append((mapping[c],v))
        if old and not mapped: continue
        if args.max_instances is not None and len(mapped)>args.max_instances: continue
        plan.append((split_name,pair,mapped))
    out=newdir(args.output); rows=[]
    for split_name in splits:
        (out/'images'/split_name).mkdir(parents=True);(out/'labels'/split_name).mkdir(parents=True)
    for split_name,pair,mapped in plan:
        rel=copy_pair(pair,out,split_name,mapped=mapped)
        if args.resize:
            from PIL import Image
            dest=out/rel
            with Image.open(dest) as im: resized=im.convert('RGB').resize((args.resize,args.resize),Image.Resampling.BILINEAR)
            resized.save(dest)
        rows.append((pair[0].relative_to(args.input).as_posix(),rel))
    csv_write(out/'remap_manifest.csv',['source_image','output_image'],rows);write_yaml(out,args.external)


def stratify_indices(labels, seed, ratios=(.8,.1,.1)):
    """Reconstructed greedy iterative multi-label stratifier with exact split capacities.
    Rare remaining labels first; empty labels form a separate stratum. No instance balancing claim.
    """
    rng=random.Random(seed); n=len(labels)
    raw=[n*r for r in ratios]; caps=[int(x) for x in raw]
    for j in sorted(range(3),key=lambda j:raw[j]-caps[j],reverse=True)[:n-sum(caps)]: caps[j]+=1
    by=defaultdict(set)
    for i,ls in enumerate(labels):
        for c in ls or {-1}: by[c].add(i)
    demand={c:[len(ids)*r for r in ratios] for c,ids in by.items()}
    assignment=[None]*n; remaining=caps.copy()
    while any(by.values()):
        c=min((c for c in by if by[c]),key=lambda c:(len(by[c]),c))
        ids=sorted(by[c]);rng.shuffle(ids)
        for i in ids:
            if assignment[i] is not None: continue
            candidates=[j for j in range(3) if remaining[j]>0];rng.shuffle(candidates)
            j=max(candidates,key=lambda j:(demand[c][j],remaining[j]))
            assignment[i]=j;remaining[j]-=1
            for k in labels[i] or {-1}:
                by[k].discard(i);demand[k][j]-=1
    assert remaining==[0,0,0]
    return assignment


def split(args):
    data=pairs(args.input/'images',args.input/'labels'); labels=[{c for c,_ in read_label(l,9)} for _,l in data]
    assignments=stratify_indices(labels,args.seed); out=newdir(args.output); rows=[]
    for s in SPLITS:
        (out/'images'/s).mkdir(parents=True);(out/'labels'/s).mkdir(parents=True)
    for pair,j in zip(data,assignments): rows.append((pair[0].name,SPLITS[j],copy_pair(pair,out,SPLITS[j])))
    csv_write(out/'split_manifest.csv',['source_image','split','output_image'],rows);write_yaml(out)
    print(dict(Counter(SPLITS[j] for j in assignments)))


def phash(path, hash_size=8):
    """DCT pHash using ImageHash-style resize, low-frequency block and median.
    8x8 is a reconstruction default, not a verified historical parameter.
    """
    from PIL import Image
    import numpy as np
    from scipy.fftpack import dct
    with Image.open(path) as im:
        a=np.asarray(im.convert('L').resize((hash_size*4,hash_size*4),Image.Resampling.LANCZOS))
    low=dct(dct(a,axis=0),axis=1)[:hash_size,:hash_size]
    bits=(low>np.median(low)).ravel()
    return int(''.join('1' if x else '0' for x in bits),2)


def split_pairs(root, splits):
    return [(s,pair) for s in splits for pair in pairs(root/'images'/s,root/'labels'/s)]


def hash_records(root, splits, size):
    return [(s,im.relative_to(root).as_posix(),phash(im,size)) for s,(im,_) in split_pairs(root,splits)]


def hash_matches(left,right,threshold,same=False):
    if same:
        candidates=((a,b) for a,b in itertools.combinations(left,2) if a[0]!=b[0])
    else: candidates=itertools.product(left,right)
    for a,b in candidates:
        d=(a[2]^b[2]).bit_count()
        if d<=threshold: yield (a[1],b[1],d)


def screen(args):
    left=hash_records(args.internal,SPLITS,args.hash_size)
    right=hash_records(args.external,['test'],args.hash_size) if args.external else left
    threshold=8 if args.external else 5
    # External is left in report so exclusions can be selected from that side only.
    rows=hash_matches(right,left,threshold) if args.external else hash_matches(left,left,threshold,same=True)
    out=newdir(args.output)
    csv_write(out/'candidate_pairs.csv',['image_a','image_b','hamming_distance'],rows)
    (out/'screen_config.json').write_text(json.dumps({'mode':'external-to-internal' if args.external else 'cross-split','max_distance_inclusive':threshold,'hash_size':args.hash_size},indent=2))
    print('Review candidate_pairs.csv; no files have been removed.')


def apply_exclusions(args):
    """Copy reviewed dataset excluding explicit image paths; no auto-deletion."""
    splits=['test'] if args.external else SPLITS
    data=split_pairs(args.input,splits); paths={im.relative_to(args.input).as_posix() for _,(im,_) in data}
    exclude={line.strip() for line in args.exclude.read_text().splitlines() if line.strip() and not line.startswith('#')}
    if not exclude<=paths: raise ValueError(f'Unknown exclusion paths: {sorted(exclude-paths)[:5]}')
    out=newdir(args.output)
    for s in splits:
        (out/'images'/s).mkdir(parents=True);(out/'labels'/s).mkdir(parents=True)
    for s,pair in data:
        if pair[0].relative_to(args.input).as_posix() not in exclude: copy_pair(pair,out,s)
    (out/'excluded_images.txt').write_text('\n'.join(sorted(exclude))+'\n');write_yaml(out,args.external)


def stats(args):
    rows=[]
    for s in (['test'] if args.external else SPLITS):
        data=pairs(args.input/'images'/s,args.input/'labels'/s); counts=Counter(); negative=multi_class=multi_instance=0
        for _,lab in data:
            labels=read_label(lab,9); cs={c for c,_ in labels};counts.update(c for c,_ in labels);negative+=not labels;multi_class+=len(cs)>1;multi_instance+=len(labels)>1
        rows.append(dict(split=s,images=len(data),instances=sum(counts.values()),negative_images=negative,multi_class_images=multi_class,multi_instance_images=multi_instance,classes={name:counts[i] for i,name in enumerate(CLASSES)}))
    print(json.dumps(rows,indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    def command(name,func,paths=()):
        a=sub.add_parser(name);a.set_defaults(func=func)
        for path in paths:a.add_argument('--'+path,type=Path,required=True)
        return a
    a=command('sample',sample,['images','labels','output']);a.add_argument('--count',type=int,required=True);a.add_argument('--seed',type=int,default=42)
    a=command('merge',merge,['manifest','output']);a.add_argument('--seed',type=int,default=42)
    a=command('remap',remap,['input','mapping','output']);a.add_argument('--external',action='store_true');a.add_argument('--resize',type=int,choices=range(1,4097));a.add_argument('--max-instances',type=int,choices=range(1,1001))
    a=command('split',split,['input','output']);a.add_argument('--seed',type=int,default=42)
    a=command('screen',screen,['internal','output']);a.add_argument('--external',type=Path);a.add_argument('--hash-size',type=int,default=8,choices=range(2,33))
    a=command('apply-exclusions',apply_exclusions,['input','exclude','output']);a.add_argument('--external',action='store_true')
    a=command('stats',stats,['input']);a.add_argument('--external',action='store_true')
    args=p.parse_args();args.func(args)

if __name__=='__main__': main()
