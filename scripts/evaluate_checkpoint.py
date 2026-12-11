"""Optional local evaluation wrapper, newly written; not an original experiment cell.
Requires the pinned YOLOv12 environment and FlashAttention patch from the notebooks.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

NAMES = ['bottle','bowl','cup','fork','glass','knife','plate','scissors','spoon']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',choices=['nano','small','medium'],required=True)
    p.add_argument('--checkpoint',type=Path,required=True)
    p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--split',choices=['internal','external'],required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    checks=list(csv.DictReader((root/'weights/checksums.csv').open()))
    expected=next(row['sha256'] for row in checks if f'-{args.model}-' in row['filename'])
    if hashlib.sha256(args.checkpoint.read_bytes()).hexdigest()!=expected: raise ValueError('Checkpoint does not match archived best.pt')
    import yaml
    import ultralytics
    from ultralytics import YOLO
    if ultralytics.__version__!='8.3.63': raise RuntimeError('Use the pinned and patched YOLOv12 repository; version alone does not establish commit identity.')
    ds=args.dataset.resolve(); images=ds/'images/test'; labels=ds/'labels/test'
    im=[x for x in images.iterdir() if x.suffix.lower() in {'.jpg','.jpeg','.png','.bmp','.webp'}]; lab=list(labels.glob('*.txt'))
    instances=sum(len([line for line in x.read_text().splitlines() if line.strip()]) for x in lab)
    expected_counts=(1168,1279) if args.split=='internal' else (642,970)
    if (len(im),instances)!=expected_counts or {x.stem for x in im}!={x.stem for x in lab}: raise ValueError('Dataset count or pairing mismatch')
    source_yaml=yaml.safe_load((ds/'data.yaml').read_text()); names=source_yaml['names']; names=[names[i] if i in names else names[str(i)] for i in range(len(names))] if isinstance(names,dict) else names
    if list(names)!=NAMES: raise ValueError('Dataset class order mismatch')
    args.output.mkdir(parents=True,exist_ok=False)
    train,val=('images/train','images/valid') if args.split=='internal' else ('images/test','images/test')
    cfg=args.output/'data.yaml';cfg.write_text(yaml.safe_dump(dict(path=str(ds),train=train,val=val,test='images/test',nc=9,names=NAMES),sort_keys=False))
    model=YOLO(str(args.checkpoint)); metrics=model.val(data=str(cfg),split='test',imgsz=640,batch=8,device=0,workers=2,plots=True,save_json=True,project=str(args.output),name='evaluation',exist_ok=False)
    b=metrics.box; summary=dict(model=args.model,split=args.split,images=len(im),instances=instances,precision=float(b.mp),recall=float(b.mr),mAP50=float(b.map50),mAP75=float(b.map75),mAP50_95=float(b.map))
    (args.output/'metrics.json').write_text(json.dumps(summary,indent=2)); rows=[]
    for i,c in enumerate(b.ap_class_index):
        c=int(c);rows.append([c,NAMES[c],float(b.p[i]),float(b.r[i]),float(b.ap50[i]),float(b.ap[i])])
    with (args.output/'per_class.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['class_id','class_name','precision','recall','mAP50','mAP50_95']);w.writerows(rows)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
