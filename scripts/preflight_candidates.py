#!/usr/bin/env python3
"""Read-only Oopsy intake preflight (supplied by Codex, 5 Dec 2026; reviewed and extended with the
floating-parts estimate and the repo's near-black measure, lightness < 45 over 6%). Exact repo acceptance checks remain authoritative.

Usage: python preflight_candidates.py missing_only.csv a.zip b.zip --report out.json
Requires Pillow and NumPy; never extracts archives, mutates art, or approves assets.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, re, sys, zipfile
from pathlib import Path, PurePosixPath
from collections import Counter
import numpy as np
from PIL import Image
MAX_FILE=16*1024*1024
MAX_TOTAL=256*1024*1024
SIZE_RE=re.compile(r'^(\d+)\s*[×x]\s*(\d+)')
def read_ledger(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    result={}
    for row in rows:
        if row.get('status') not in ('missing',None,''):continue
        name=row.get('file','')
        if name in result:raise ValueError(f'duplicate ledger filename: {name}')
        if name:result[name]=row
    return result
def files(paths):
    total=0
    for path in map(Path,paths):
        if path.is_dir():
            for f in sorted(path.glob('*.png')):
                if f.is_symlink():raise ValueError(f'symlink not allowed: {f.name}')
                if f.stat().st_size>MAX_FILE:raise ValueError(f'file too large: {f.name}')
                total+=f.stat().st_size
                if total>MAX_TOTAL:raise ValueError('total file limit exceeded')
                yield f.name,f.read_bytes()
        elif path.suffix.lower()=='.zip':
            with zipfile.ZipFile(path) as z:
                for info in z.infolist():
                    if info.is_dir():continue
                    pn=PurePosixPath(info.filename)
                    if pn.is_absolute() or '..' in pn.parts or '\\' in info.filename:raise ValueError(f'unsafe ZIP member: {info.filename}')
                    if pn.suffix.lower()!='.png':continue
                    if info.file_size>MAX_FILE:raise ValueError(f'file too large: {pn.name}')
                    total+=info.file_size
                    if total>MAX_TOTAL:raise ValueError('total file limit exceeded')
                    yield pn.name,z.read(info)
        elif path.suffix.lower()=='.png':
            if path.stat().st_size>MAX_FILE:raise ValueError(f'file too large: {path.name}')
            total+=path.stat().st_size
            if total>MAX_TOTAL:raise ValueError('total file limit exceeded')
            yield path.name,path.read_bytes()
        else:raise ValueError(f'unsupported input type: {path.name}')
def dropped_parts(fg):
    # Share of the foreground in separate parts under 2% of the largest part: art/tools/process_incoming.py
    # drops exactly those, so floating confetti or speed lines then fail the repo's 95% outline-overlap gate.
    seen=np.zeros_like(fg);sizes=[];h,w=fg.shape
    for sy,sx in zip(*np.where(fg)):
        if seen[sy,sx]:continue
        seen[sy,sx]=True;stack=[(sy,sx)];n=0
        while stack:
            y,x=stack.pop();n+=1
            for ny,nx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                if 0<=ny<h and 0<=nx<w and fg[ny,nx] and not seen[ny,nx]:seen[ny,nx]=True;stack.append((ny,nx))
        sizes.append(n)
    if not sizes:return 0.0
    big=max(sizes);return sum(n for n in sizes if n<.02*big)/sum(sizes)
def estimate(im,kind):
    # Heuristic only: edge median background, Euclidean RGB distance, bounding-box fill,
    # near-black estimate. Never modifies assets or substitutes for repository thresholds.
    a=np.asarray(im.convert('RGB').resize((256,256))).astype(np.float32)
    if kind=='cover':
        n=36;left=a[:,:n];right=a[:,-n:]
        return {'side_strip_std_max':round(float(max(left.std(axis=(0,1)).max(),right.std(axis=(0,1)).max())),2),'mean_luma':round(float((a@[.2126,.7152,.0722]).mean()),2)}
    if kind=='background':
        return {'mean_luma':round(float((a@[.2126,.7152,.0722]).mean()),2),'center_std_max':round(float(a[80:165,45:211].std(axis=(0,1)).max()),2)}
    edge=np.concatenate([a[:5].reshape(-1,3),a[-5:].reshape(-1,3),a[:,:5].reshape(-1,3),a[:,-5:].reshape(-1,3)])
    bg=np.median(edge,axis=0);dist=np.linalg.norm(a-bg,axis=-1);fg=dist>35
    y,x=np.where(fg)
    if not len(x):return {'background_rgb':bg.round().astype(int).tolist(),'foreground_fraction':0,'box_fill':0}
    fill=fg.sum()/((x.max()-x.min()+1)*(y.max()-y.min()+1))
    return {'background_rgb':bg.round().astype(int).tolist(),'foreground_fraction':round(float(fg.mean()),4),'box_fill':round(float(fill),4),'near_black_fraction':round(float((((a@[.2126,.7152,.0722])<45)&fg).sum()/fg.sum()),4),'dropped_parts':round(float(dropped_parts(fg)),4),'touches_edge':bool(x.min()<2 or y.min()<2 or x.max()>253 or y.max()>253)}
def inspect(name,data,row):
    out={'file':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'errors':[],'advisories':[]}
    if row is None:out['errors'].append('not listed missing: do not overwrite existing art')
    try:
        with Image.open(io.BytesIO(data)) as im:
            if im.format!='PNG':out['errors'].append('not PNG')
            if im.width*im.height>4_000_000:raise ValueError('pixel limit exceeded')
            im.verify()
        with Image.open(io.BytesIO(data)) as im:
            out['dimensions']=[im.width,im.height];out['mode']=im.mode
            if row:
                size=SIZE_RE.match(row.get('size',''))
                if not size:out['errors'].append('unrecognized expected size')
                elif tuple(map(int,size.groups()))!=im.size:out['errors'].append('dimensions differ from ledger')
                if im.mode!='RGB':out['errors'].append('source mode must be RGB')
                kind=row.get('kind','sprite');m=estimate(im,kind);out['estimate']=m
                if kind=='sprite':
                    if m.get('box_fill',0)<.52:out['advisories'].append('low estimated bounding-box fill')
                    if m.get('foreground_fraction',0)<.16:out['advisories'].append('small estimated foreground')
                    if m.get('dropped_parts',0)>.02:out['advisories'].append('parts float apart from the subject (repo overlap gate needs 95%)')
                    if m.get('near_black_fraction',0)>.06:out['advisories'].append('near-black estimate may be too high')
                    if m.get('touches_edge'):out['advisories'].append('subject may touch image boundary')
                if kind=='cover' and m['side_strip_std_max']>25:out['advisories'].append('cover side strips may be busy')
    except Exception as e:out['errors'].append(f'invalid image: {e}')
    return out
def report(ledger,inputs):
    rows=read_ledger(ledger);results=[]
    for name,data in files(inputs):results.append(inspect(name,data,rows.get(name)))
    names=Counter(x['file'] for x in results);hashes=Counter(x['sha256'] for x in results)
    for x in results:
        if names[x['file']]>1:x['errors'].append('duplicate filename in submitted packages')
        if hashes[x['sha256']]>1:x['advisories'].append('exact same source hash appears more than once')
    return {'scope':'Preflight only. No native build or repository acceptance/approval implied. Heuristic estimates are advisory.', 'ledger_count':len(rows),'submitted_count':len(results),'hard_error_count':sum(bool(x['errors']) for x in results),'advisory_count':sum(bool(x['advisories']) for x in results),'results':results}
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger');p.add_argument('inputs',nargs='+');p.add_argument('--report',required=True);a=p.parse_args(argv)
    try:r=report(a.ledger,a.inputs)
    except (ValueError,OSError,zipfile.BadZipFile) as e:print(str(e),file=sys.stderr);return 2
    Path(a.report).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in r.items() if k!='results'},indent=2))
    return int(r['hard_error_count']>0)
if __name__=='__main__':raise SystemExit(main())
