#!/usr/bin/env python3
"""Supporting-character and narration AUDITIONS for OOPSY (owner listening only; never bundled, never shipped).
Generated fully offline with the Apache-2.0 Kokoro-82M v1.0 weights through the MIT kokoro-onnx wrapper, from blends
of its stock adult style vectors (no cloning, no recording, no child voices, no imitation of any real person or
named character; every line is original). The commercial OUTPUT rights for this voice archive are still an open
upstream question (docs/voice-rights-review-2026-12-05, docs/VOICE_LICENCES.md), so these files stay in
audio/review/voice-cast-auditions/ until the owner chooses AND the rights review is closed.
Each role has two options (A/B) so the owner can pick by ear. Peaks are normalised to -3 dBFS with short fades.
Usage: python3 scripts/voice_auditions_cast.py /path/to/kokoro-v1.0.onnx /path/to/voices-v1.0.bin"""
import os, sys, json, hashlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'audio/review/voice-cast-auditions')
# role -> (where it would be used, lines, option A (voice1, voice2, weight, speed, lang), option B)
CAST = {
 'teacher_narrator': ('teach-then-ask narration in the Learning games (developer-gated LearningNarrator today)',
     ['This is a koala. Koalas sleep in gum trees.', 'Can you find the koala?', 'Nearly! This one is a wombat. Let\'s try again.', 'You found it! Well done!'],
     ('bf_alice', 'bf_lily', 0.6, 0.92, 'en-gb'), ('af_aoede', 'af_kore', 0.6, 0.92, 'en-us')),
 'doctor_helper': ('Little Animal Doctor, Animal Spa, Happy Healthy Habits, Potty Training Adventure',
     ['Hello, little patient! Let\'s listen to your tummy.', 'A cool cloth makes it feel better.', 'All better! Big gentle hug.'],
     ('bf_lily', 'af_nicole', 0.55, 0.9, 'en-gb'), ('am_michael', 'am_eric', 0.6, 0.9, 'en-us')),
 'captain_guide': ('Pirate Discovery Island, Miniature Airport, Magical Train Journey, Space Station',
     ['All aboard, explorers!', 'Look through the window. Can you see the moon?', 'Hooray! We made it!'],
     ('bm_lewis', 'bm_daniel', 0.6, 1.0, 'en-gb'), ('af_river', 'af_jessica', 0.6, 1.0, 'en-us')),
 'robot_friend': ('Build a Robot, Robot Workshop',
     ['Beep boop! Hello, builder!', 'Click! My arm is on. Now my wheels!', 'Whirr! I can roll! Thank you!'],
     ('am_echo', 'am_liam', 0.6, 1.12, 'en-us'), ('af_nova', 'af_sky', 0.55, 1.12, 'en-us')),
 'gentle_creature': ('My Little Dragon, Squishy Monster Land, Fantasy Castle (big, kind, never scary)',
     ['Oh! Hello. I am a little bit sleepy.', 'Yum! That apple was crunchy.', 'Hee hee. That tickles!'],
     ('bm_george', 'am_adam', 0.55, 0.88, 'en-gb'), ('af_alloy', 'af_kore', 0.5, 0.9, 'en-us')),
 'shop_baker': ('Little Supermarket, Little Bakery, Ice Cream Factory',
     ['Welcome to the shop! What shall we buy?', 'One, two, three apples in the basket.', 'Mmm, the cake is ready. Smells lovely!'],
     ('bf_emma', 'bf_alice', 0.35, 0.98, 'en-gb'), ('am_eric', 'am_liam', 0.5, 0.98, 'en-us')),
 'nature_guide': ('Australian Wildlife Discovery, Happy Little Farm, From Seed to Flower, Ocean Discovery Laboratory',
     ['Shh. Listen. Is that a kookaburra?', 'A tiny seed needs sun and water.', 'The turtle swims all the way home.'],
     ('bm_daniel', 'bm_george', 0.6, 0.94, 'en-gb'), ('af_jessica', 'af_river', 0.6, 0.94, 'en-us')),
 'storyteller': ('Living Storybooks, Puppet Theatre, Shadow Theatre',
     ['Once upon a time, a little caterpillar was very hungry.', 'Turn the page. What happens next?', 'And they all lived happily. The end!'],
     ('bf_isabella', 'bf_lily', 0.5, 0.9, 'en-gb'), ('bm_fable', 'bm_lewis', 0.6, 0.9, 'en-gb')),
}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
if __name__ == '__main__':
    model, voices = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    k = Kokoro(model, voices); man = dict(scope='AUDITION ONLY. Not bundled, not approved, not cleared for commercial output.', model=os.path.basename(model), model_sha256=sha(model),
                                          voices=os.path.basename(voices), voices_sha256=sha(voices), wrapper='kokoro-onnx (MIT)', weights_licence='Apache-2.0 (hexgrad/Kokoro-82M)', files=[])
    for role, (where, lines, *opts) in CAST.items():
        for label, (v1, v2, w, speed, lang) in zip('AB', opts):
            style = k.get_voice_style(v1) * w + k.get_voice_style(v2) * (1 - w); parts = []
            for line in lines:
                a, sr = k.create(line, voice=style, speed=speed, lang=lang); a = np.asarray(a, np.float32)
                n = min(240, len(a) // 4); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
                parts += [a, np.zeros(int(sr * 0.45), np.float32)]
            audio = np.concatenate(parts); audio *= (10 ** (-3 / 20)) / max(1e-6, float(np.abs(audio).max()))
            name = f'{role}_{label}.wav'; sf.write(os.path.join(OUT, name), audio, sr, subtype='PCM_16')
            man['files'].append(dict(file=name, role=role, used_for=where, option=label, recipe=dict(voice_a=v1, voice_b=v2, weight_a=w, speed=speed, lang=lang),
                                     lines=lines, seconds=round(len(audio) / sr, 2), sha256=sha(os.path.join(OUT, name))))
            print('wrote', name, flush=True)
    json.dump(man, open(os.path.join(OUT, 'provenance.json'), 'w'), indent=1, ensure_ascii=False)
