#!/usr/bin/env python3
"""Reversible tamper tests for independent_manifest_audit.py (review QA; offline; never touches the repo).

Each test copies the four proposal folders, the QA folder and the two repaired sets into WORK/<test>, applies one
tamper (T6-T9 also rehash the manifest and results.json so the books stay consistent) and runs the auditor on the
copy. Expected: T0 PASS, T1-T9 FAIL. Needs Pillow + numpy only for re-encoding edited PNGs in T8/T9 (the auditor
itself stays stdlib-only). Usage: python3 audit_tamper_tests.py <repo> <auditor.py> <scratch_dir>"""
import json,hashlib,os,shutil,subprocess,sys
SRC=os.path.abspath(sys.argv[1]); AUD=os.path.abspath(sys.argv[2]); WORK=sys.argv[3]
P='art/review/proposals/baby_trex_happy_expression'; RJ='art/review/qa/dinoTrexHappyExpression/results.json'
h=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
def fresh(name):
    d=os.path.join(WORK, name.split()[0]); shutil.rmtree(d,ignore_errors=True)
    for sub in ('art/review/proposals/baby_trex_happy_expression','art/review/qa/dinoTrexHappyExpression','art/review/flagships/dinoNursery','art/review/proposals/baby_trex_happy_fit'):
        shutil.copytree(f'{SRC}/{sub}',f'{d}/{sub}')
    return d
def rehash(d,folder,f):                       # make manifest + results.json consistent with a changed file
    mp=f'{d}/{P}/{folder}/manifest.json'; m=json.load(open(mp)); nh=h(f'{d}/{P}/{folder}/{f}')
    for e in m['files']:
        if e['file']==f:
            e['sha256']=nh
            if 'base_sha256' in e and f.endswith('_00.png'): e['base_sha256']=nh
    json.dump(m,open(mp,'w'),indent=1)
    r=json.load(open(f'{d}/{RJ}')); s=folder.replace('_layers','')
    key='layers' if folder.endswith('_layers') else 'frames'; kk=f'layers/{f}' if key=='layers' else f
    r['sets'][s][key][kk]=nh; json.dump(r,open(f'{d}/{RJ}','w'),indent=1)
def flip(p,off=-40):
    b=bytearray(open(p,'rb').read()); b[off]^=0x01; open(p,'wb').write(b)
def repng(p,fn):                               # decode, edit pixels, re-encode (valid PNG)
    from PIL import Image; import numpy as n
    a=n.asarray(Image.open(p).convert('RGBA')).copy(); fn(a); Image.fromarray(a,'RGBA').save(p)
def audit(d):
    r=subprocess.run([sys.executable,'-I',f'{SRC if "orig" in AUD else os.path.dirname(AUD)}/{os.path.basename(AUD)}' if False else AUD, d],capture_output=True,text=True,cwd=SRC)
    return r.returncode,(r.stdout.strip().splitlines() or [''])[-1][:110], [l for l in r.stdout.splitlines() if l.startswith('FAIL')][:2]
tests=[]
def T(name,expect,fn):
    d=fresh(name); fn(d); rc,last,fl=audit(d); tests.append((name,expect,rc,last,fl))
T('T0 untouched copy','PASS',lambda d: None)
T('T1 flip a byte in spec frame 04','FAIL',lambda d: flip(f'{d}/{P}/spec/baby_trex_happy_04.png'))
T('T2 flip a byte in fit layer 03','FAIL',lambda d: flip(f'{d}/{P}/fit_layers/expr_03.png'))
T('T3 change one results.json contact value','FAIL',lambda d: (lambda r:(r['sets']['spec'].__setitem__('contact',[873,310,361,23]),json.dump(r,open(f'{d}/{RJ}','w'))))(json.load(open(f'{d}/{RJ}'))))
T('T4 edit generator (one comment byte)','FAIL',lambda d: open(f'{d}/art/review/qa/dinoTrexHappyExpression/make_trex_expression.py','a').write('#\n'))
T('T5 mark one results.json check as failed','FAIL',lambda d: (lambda r:(next(iter(r['checks'].values())).__setitem__('pass',False),json.dump(r,open(f'{d}/{RJ}','w'))))(json.load(open(f'{d}/{RJ}'))))
T('T6 stray extra PNG in the spec frame folder','FAIL',lambda d: shutil.copy(f'{d}/{P}/spec/baby_trex_happy_01.png',f'{d}/{P}/spec/baby_trex_happy_08.png'))
T('T7 repaired base frame 00 changed (proposal copy no longer equals it)','FAIL',lambda d: flip(f'{d}/art/review/flagships/dinoNursery/baby_trex_happy_00.png'))
def t8(d):
    repng(f'{d}/{P}/spec/baby_trex_happy_00.png',lambda a: a.__setitem__((slice(400,401),slice(380,381),0),(int(a[400,380,0])+1)%256)); rehash(d,'spec','baby_trex_happy_00.png')
T('T8 frame 00 edited + manifest(sha256, base_sha256) + results rehashed','FAIL',t8)
def t9(d):
    def feet(a): a[873,300:310,:]=a[873,310,:]                           # widen the contact row by 10 px
    repng(f'{d}/{P}/fit/baby_trex_happy_05.png' if False else f'{d}/{P}/spec/baby_trex_happy_05.png',feet); rehash(d,'spec','baby_trex_happy_05.png')
T('T9 spec frame 05 feet widened + manifest/results rehashed (contact drift)','FAIL',t9)
for name,expect,rc,last,fl in tests:
    got='PASS' if rc==0 else 'FAIL'; print(f"{'ok  ' if got==expect else 'MISS'} {name}: expected {expect}, got {got} (rc {rc}) | {fl[0][:100] if fl else last}")
