#!/usr/bin/env python3
"""Ingests delivered launch recordings into the app, offline, with automatic quality checks (the owner delegated audio
selection on 6 Dec 2026 15:21, so passing these checks replaces a separate listening approval).
For each file in <dir> whose stem matches a LAUNCH entry's planned filename (any of .wav .mp3 .m4a .aac .flac):
  - checks with ffprobe/ffmpeg: duration 0.25–8 s, not silent, no clipping (peak below -0.3 dBFS), sensible level;
  - converts to AAC .m4a, mono 44.1 kHz, loudness-normalised (EBU R128, -18 LUFS, true peak -1.5 dB) into
    PoopMachine/Audio/VoiceLibrary/<planned_file>;
  - marks the entry approved with the licence evidence you pass (service, plan, commercial terms, voice ID, date).
Files that fail a check are listed and NOT installed. Never calls any network service.
Usage: python3 scripts/ingest_voice_recordings.py <dir> [--map files.csv] --licence "<source + exact licence (e.g. CC0 1.0 / own recording with written consent), URL or account, speaker/voice, date, who>" [--voice mascot|teacher] [--report name] [--replace] [--dry-run]"""
import os, re, sys, json, subprocess, hashlib, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = lambda p: os.path.join(ROOT, p)
MAN = R('PoopMachine/Audio/VoiceLibrary/voice_manifest.json')
args = sys.argv[1:]
if not args or '--licence' not in args: sys.exit(__doc__)
src_dir = args[0]; licence = args[args.index('--licence') + 1]; dry = '--dry-run' in args; replace = '--replace' in args
voice = args[args.index('--voice') + 1] if '--voice' in args else None
if len(licence) < 20: sys.exit('licence evidence too short: say source, exact licence, voice/speaker and date')
if re.search(r'non.?commercial|\bNC\b|research only|personal use|unknown licen', licence, re.I): sys.exit('licence is not usable in a paid app: fall back to device speech')
man = json.load(open(MAN)); by_stem = {os.path.splitext(e['planned_file'])[0]: e for e in man if e.get('launch')}
by_key = {e['key']: e for e in man if e.get('launch')}
# A file named for a key that shares its exact words with a launch line (e.g. teach.word.orange = teach.colour.orange,
# both "Orange", teacher) installs as that launch line: one file per (voice, words), every game's lookup finds it.
by_voice_text = {(e['launch_voice'], e['text']): e for e in man if e.get('launch')}
for e in man:
    stem = os.path.splitext(e['planned_file'])[0]
    if stem not in by_stem and (e.get('launch_voice'), e['text']) in by_voice_text: by_stem[stem] = by_voice_text[(e['launch_voice'], e['text'])]
# Optional --map CSV (columns file,key) for source files that keep other names (e.g. a producer's own manifest).
if '--map' in args:
    import csv
    for row in csv.DictReader(open(args[args.index('--map') + 1], encoding='utf-8')):
        e = by_key.get(row['key'].strip())
        if not e and row['key'].strip() in {x['key'] for x in man}:
            x = next(x for x in man if x['key'] == row['key'].strip()); e = by_voice_text.get((x.get('launch_voice'), x['text']))
        if e: by_stem[os.path.splitext(row['file'].strip())[0]] = e
        else: print('  map: key not in the launch set:', row['key'])

def probe(path):
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip() or 0)
    vol = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mean = float((re.search(r'mean_volume: (-?[\d.]+) dB', vol) or re.search(r'(x)?', '')).group(1) or -99)
    peak = float((re.search(r'max_volume: (-?[\d.]+) dB', vol) or re.search(r'(x)?', '')).group(1) or -99)
    flat = 0.0
    if peak >= -0.3:   # near full scale: only real clipping (flat-topped runs) is a fault, a clean 0 dBFS peak is normalised below
        st = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'astats=measure_overall=Flat_factor:measure_perchannel=none', '-f', 'null', '-'], capture_output=True, text=True).stderr
        m = re.search(r'Flat factor: ([\d.]+)', st); flat = float(m.group(1)) if m else 0.0
    return d, mean, peak, flat

def check(d, mean, peak, flat=0.0):
    errs = []
    if not 0.25 <= d <= 8: errs.append(f'duration {d:.2f}s outside 0.25–8 s')
    if mean < -45: errs.append(f'nearly silent (mean {mean} dB)')
    if peak >= -0.3 and flat > 0: errs.append(f'clipping (peak {peak} dBFS, flat factor {flat})')
    if mean > -8: errs.append(f'too loud/compressed (mean {mean} dB)')
    return errs

report, installed, rejected, unknown = [], 0, 0, []
for f in sorted(os.listdir(src_dir)):
    stem, ext = os.path.splitext(f)
    if ext.lower() not in ('.wav', '.mp3', '.m4a', '.aac', '.flac'): continue
    e = by_stem.get(stem)
    if not e: unknown.append(f); continue
    if voice and e['launch_voice'] != voice: unknown.append(f + ' (other voice)'); continue
    if e['status'] == 'approved' and not replace:   # one file per (voice, words): keep the recording already installed
        unknown.append(f + f" (already recorded as {e['key']}; kept — pass --replace to swap)"); continue
    path = os.path.join(src_dir, f); d, mean, peak, flat = probe(path); errs = check(d, mean, peak, flat)
    row = dict(file=f, key=e['key'], text=e['text'], duration=round(d, 2), mean_db=mean, peak_db=peak, problems=errs)
    if errs: rejected += 1; report.append(row); continue
    out = R('PoopMachine/Audio/VoiceLibrary/' + e['planned_file'])
    if not dry:
        r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', path, '-ac', '1', '-ar', '44100',
                            '-af', 'loudnorm=I=-18:TP=-1.5:LRA=7', '-c:a', 'aac', '-b:a', '96k', out], capture_output=True, text=True)
        if r.returncode != 0: row['problems'] = ['conversion failed: ' + r.stderr[-200:]]; rejected += 1; report.append(row); continue
        e.update(file=e['planned_file'], status='approved',
                 licence=f"{licence} | ingested {datetime.date.today()} under the owner's delegated audio selection (6 Dec 2026 15:21/15:26); source sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]}")
    installed += 1; report.append(row)
if not dry: json.dump(man, open(MAN, 'w'), indent=1, ensure_ascii=False)
os.makedirs(R('art/review/voice_ingest'), exist_ok=True)
REPORT = R('art/review/voice_ingest/' + (args[args.index('--report') + 1] if '--report' in args else 'last_report') + '.json')
json.dump(dict(source=os.path.abspath(src_dir), installed=installed, rejected=rejected, unknown=unknown, items=report),
          open(REPORT, 'w'), indent=1)
print(f'voice ingest: {installed} installed, {rejected} rejected, {len(unknown)} skipped' + (' (dry run)' if dry else ''))
for u in unknown: print('  skipped', u)
for r in report:
    if r['problems']: print('  REJECTED', r['file'], '—', '; '.join(r['problems']))
