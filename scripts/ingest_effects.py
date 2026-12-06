#!/usr/bin/env python3
"""Ingests game-specific sound effects (SampleFX, art/handoff/effects_batch_30.csv) into PoopMachine/Audio/OopsyEffects,
offline. For each file named oopsy_fx_<name>.(mp3|wav|m4a|aac|flac) that the plan lists:
  - trims leading/trailing silence, refuses anything over 3 s, silent, or really clipped (flat-topped);
  - 8 ms fades, mono 44.1 kHz 16-bit WAV, peak-normalised to -8 dBFS (gentle, just under the synthesised sounds);
  - records provenance (source file, sha256 before/after, licence evidence, date) in release/effects_provenance.json.
An effect already installed is kept unless --replace. Never calls any network service.
Usage: python3 scripts/ingest_effects.py <dir> --licence "<service, plan/licence, prompt source, date, who>" [--replace] [--dry-run]"""
import os, re, sys, json, csv, subprocess, hashlib, datetime, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
args = sys.argv[1:]
if not args or '--licence' not in args: sys.exit(__doc__)
src, licence = args[0], args[args.index('--licence') + 1]; dry = '--dry-run' in args; replace = '--replace' in args
if len(licence) < 20: sys.exit('licence evidence too short')
if re.search(r'non.?commercial|\bNC\b|research only|personal use|unknown licen', licence, re.I): sys.exit('licence not usable in a paid app')
PLAN = {r['filename'].rsplit('.', 1)[0]: r for r in csv.DictReader(open(R('art/handoff/effects_batch_30.csv'), encoding='utf-8'))}
OUT = R('PoopMachine/Audio/OopsyEffects'); PROV = R('release/effects_provenance.json')
prov = json.load(open(PROV)) if os.path.exists(PROV) else {'_doc': 'Provenance of every bundled game effect in PoopMachine/Audio/OopsyEffects other than the CC0 Kenney clip (audio/review/oopsy-cc0-kenney/manifest.json).', 'files': {}}
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def stats(p):
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip() or 0)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'volumedetect,astats=measure_overall=Flat_factor:measure_perchannel=none', '-f', 'null', '-'], capture_output=True, text=True).stderr
    g = lambda pat: float((re.search(pat, e) or [None, '-99'])[1])
    return d, g(r'mean_volume: (-?[\d.]+)'), g(r'max_volume: (-?[\d.]+)'), g(r'Flat factor: ([\d.]+)')
done = rej = 0; notes = []
for f in sorted(os.listdir(src)):
    stem, ext = os.path.splitext(f)
    if stem.startswith('oopsy_sfx_'): stem = 'oopsy_fx_' + stem[len('oopsy_sfx_'):]   # producer's batch naming
    if ext.lower() not in ('.mp3', '.wav', '.m4a', '.aac', '.flac'): continue
    if stem not in PLAN: notes.append(f'{f}: not in the effects plan'); continue
    out = os.path.join(OUT, stem + '.wav')
    if os.path.exists(out) and not replace: notes.append(f'{f}: already installed, kept (--replace to swap)'); continue
    p = os.path.join(src, f)
    with tempfile.TemporaryDirectory() as t:
        tmp = os.path.join(t, 'x.wav')
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', p, '-ac', '1', '-ar', '44100', '-af',
                        'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse',
                        '-c:a', 'pcm_s16le', tmp], check=True)
        d, mean, peak, flat = stats(tmp); _, _, src_peak, src_flat = stats(p)
        errs = []
        if not 0.1 <= d <= 3: errs.append(f'duration {d:.2f}s outside 0.1-3 s')
        if mean < -50: errs.append('nearly silent')
        if src_peak >= -0.3 and src_flat > 0: errs.append(f'clipped source (flat factor {src_flat})')
        if errs: rej += 1; notes.append(f'{f}: REJECTED ' + '; '.join(errs)); continue
        gain = -8.0 - peak
        if not dry:
            os.makedirs(OUT, exist_ok=True)
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp, '-af',
                            f'volume={gain:.2f}dB,afade=t=in:d=0.008,areverse,afade=t=in:d=0.008,areverse', '-c:a', 'pcm_s16le', out], check=True)
            prov['files'][stem + '.wav'] = dict(source_file=f, source_sha256=sha(p), sha256=sha(out), seconds=round(d, 3),
                                               prompt=PLAN[stem]['elevenlabs_sound_effect_prompt'], events=PLAN[stem]['games_and_events'],
                                               licence=licence, ingested=str(datetime.date.today()))
        done += 1
if not dry: open(PROV, 'w').write(json.dumps(prov, indent=2, ensure_ascii=False) + '\n')
print(f'effects ingest: {done} installed, {rej} rejected' + (' (dry run)' if dry else ''))
for n in notes: print(' ', n)
