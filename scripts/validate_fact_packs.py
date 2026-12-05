#!/usr/bin/env python3
"""Validate original narration fact packs against the asset ledger; read-only."""
import argparse,csv,json,re
from pathlib import Path
ID=re.compile(r'^obj_[a-z0-9]+(?:_[a-z0-9]+)*$')
LANG={'en','en-AU','en-US','en-GB'}
def validate(ledger,packs):
    with Path(ledger).open(encoding='utf-8-sig',newline='') as f:known={r['file'].removesuffix('.png') for r in csv.DictReader(f)}
    entries={};errors=[];sources={}
    for pack in map(Path,packs):
        data=json.loads(pack.read_text(encoding='utf-8'))
        if data.get('schema')!=1:errors.append(f'{pack.name}: invalid schema')
        if data.get('language') not in LANG:errors.append(f'{pack.name}: unsupported language')
        for index,e in enumerate(data.get('entries',[])):
            key=e.get('id','');word=e.get('word','');fact=e.get('fact','')
            if not isinstance(key,str) or not ID.fullmatch(key) or key not in known:
                errors.append(f'{pack.name}:{index}: invalid or unknown id');continue
            if key in entries:
                errors.append(f'duplicate id {key}: {sources[key]} and {pack.name}')
                continue
            if not isinstance(word,str) or not word.strip() or len(word)>45 or any(ord(c)<32 for c in word):
                errors.append(f'{key}: invalid word')
            if not isinstance(fact,str) or not fact.strip() or len(fact)>150 or any(ord(c)<32 for c in fact):
                errors.append(f'{key}: invalid fact')
            entries[key]={'id':key,'word':word,'fact':fact};sources[key]=pack.name
    return {'scope':'Schema, ID, duplicate and length checks only; factual, pronunciation, privacy and educational review remain required.',
        'unique_entries':len(entries),'pack_count':len(packs),'error_count':len(errors),'errors':errors}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger');p.add_argument('packs',nargs='+');p.add_argument('--report',required=True);a=p.parse_args();r=validate(a.ledger,a.packs);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));return int(bool(r['errors']))
if __name__=='__main__':raise SystemExit(main())
