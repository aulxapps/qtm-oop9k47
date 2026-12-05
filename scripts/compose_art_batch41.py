#!/usr/bin/env python3
"""Artwork batch 41, CANDIDATE: next_egg for What Happens Next ("Before: an egg with a small crack"), drawn locally in
the approved palette. To keep the pairs matching, this script also writes two references for the owner's art
contributor (art/handoff/, not bundled): reference_shell.png, the same egg opened into two shell halves, for
next_chick ("a chick standing in the open shell"); and reference_twig.png, the twig for next_caterpillar and
next_butterfly ("a cocoon hanging on a twig" / "a butterfly on the twig beside the empty cocoon").
Usage: python3 scripts/compose_art_batch41.py"""
import os, sys, math
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, new_mask, toy, shape, ell, rr, poly
from compose_art_batch8 import layer, clipped, leaf
from compose_art_batch10 import cut, mint_canvas
OUT = os.path.join(B.ROOT, 'art/review/batch41'); NO = lambda *a, **k: None
SHELL = mix(PAL['cream'], PAL['peach'], 0.25); NEST = mix(PAL['golden'], PAL['wood'], 0.35); TWIG = mix(PAL['wood'], PAL['cream'], 0.1)
def egg_pts(cx, cy, w, h): return [(cx + w * math.sin(t), cy - h * math.cos(t) * (1.0 if math.cos(t) > 0 else 0.82)) for t in [i * math.pi / 60 for i in range(120)]]
def nest(L):
    shape(L, NEST, lambda d: d.pieslice(P(170, 560, 854, 940), 0, 180, fill=255), depth=34, shade=0.25, shade_colour=PAL['amber'])
    shape(L, mix(NEST, PAL['cream'], 0.3), lambda d: ell(d, 512, 750, 342, 40), depth=10, shade=0.2)
def egg_L():
    L = layer(); shape(L, SHELL, lambda d: poly(d, egg_pts(512, 470, 230, 330)), depth=50, light=0.5, shade=0.25, shade_colour=PAL['peach'])
    m, d = new_mask(1024, 1024); d.line([P(430, 330), P(470, 380), P(500, 340), P(540, 390), P(570, 350)], fill=255, width=12 * S, joint='curve')
    L.alpha_composite(toy(m, mix(SHELL, PAL['wood'], 0.5), depth=2, shade=0.0)); nest(L); return L   # a small crack, sitting in a straw nest
def shell_L():
    L = layer(); nest(L)
    # the cup (lower half of the same egg) the chick will stand in, jagged edge on top
    cup = [(470 + 210 * math.sin(t), 600 + 230 * math.cos(t) * 0.82) for t in [-math.pi / 2 + i * math.pi / 30 for i in range(31)]]
    cup += [(680 - i * 42, 600 - (34 if i % 2 else 0)) for i in range(11)]
    shape(L, SHELL, lambda d: poly(d, cup), depth=34, light=0.4, shade=0.25, shade_colour=PAL['peach'])
    # the little cap (top half) resting beside it, jagged edge down
    cap = [(790 + 110 * math.sin(t), 690 - 130 * math.cos(t)) for t in [-math.pi / 2 + i * math.pi / 30 for i in range(31)]]
    cap += [(900 - i * 22, 690 + (18 if i % 2 else 0)) for i in range(11)]
    shape(L, SHELL, lambda d: poly(d, cap), depth=24, light=0.4, shade=0.25, shade_colour=PAL['peach'])
    return L
def twig_L():
    """Compact, sturdy twig (revised 5 Dec 2026): short enough that a big hanging cocoon (or a butterfly perched on it)
    fills at least half of the picture's box, as the cut-out check requires."""
    L = layer(); m, d = new_mask(1024, 1024); d.line([P(250, 250), P(512, 220), P(774, 260)], fill=255, width=80 * S, joint='curve')
    ell(d, 250, 250, 40, 40); ell(d, 774, 260, 40, 40); L.alpha_composite(toy(m, TWIG, depth=18, shade=0.25))
    for x, a in ((300, -70), (430, 240), (640, 250), (740, -60)): leaf(L, x, 235, a, 150)
    return L
def mock_cocoon(L):
    """Only for checking the reference's guidance: a cream cocoon of the advised size (not delivered)."""
    shape(L, mix(PAL['cream'], PAL['peach'], 0.3), lambda d: (rr(d, 492, 240, 532, 320, 14), ell(d, 512, 580, 235, 300)), depth=30, shade=0.25, shade_colour=PAL['peach'])
FILES = {'next_egg': ('whatHappensNext', 'drawn entirely in the script (an egg with a small crack in a straw nest)')}
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; e, s_, t_ = egg_L(), shell_L(), twig_L(); mock = twig_L(); mock_cocoon(mock); B.shadow = real
    cut(e, 'next_egg')
    for n, L in (('reference_shell', s_), ('reference_twig', t_), ('reference_twig_with_cocoon_size', mock)):
        img = mint_canvas(); img.alpha_composite(L); img.convert('RGB').resize((1024, 1024), Image.LANCZOS).save(os.path.join(B.ROOT, 'art/handoff', n + '.png'), optimize=True); print('wrote reference', n)
