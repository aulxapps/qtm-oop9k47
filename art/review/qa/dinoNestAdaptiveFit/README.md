# Dinosaur Nursery nest width: measured review proposal (no asset delivered)

Branch `claude/dino-nest-adaptive-fit-review` from the pinned `premium/wonderverse@49326ac`. Only this folder was added.
- **No nest image is delivered.** A spec-valid wider nest cannot fix the measured issue (below). As instructed, this is a measured proposal, not an invalid or partial asset.
- The existing nest `chatgpt/dino-nest-tier1@f576884`, the balanced eggs `46bd3ea`, the handoff `176f327`, approved Home, app source, asset list, CSV and checker are all unchanged.

## Inventory
- No equivalent solution exists or is in progress. The only nest anywhere is `f576884`'s `dino_nest.png` (sha256 `d42a234f…`).
- No branch since the handoff touches it.

## The issue, re-measured with the balanced eggs (46bd3ea)
- **How the nest would be drawn:** the scene draws its nest as an ellipse rect of **0.6W × 0.1H** centred at (−0.1W, −0.05H) (FunGames.swift:287). The integration proposed in handoff D4 aspect-fits the nest texture into that rect, never stretched.
- **How the eggs are drawn:** the eggs scale with `min(W,H) × 0.17`, and their row is centred at −0.3W + 1.1·size, not at the nest's centre.
- **Result today:** the current nest (content 1194×464, aspect 2.573) covers the egg row in **5 of 14** windows.

## Why a wider image cannot fix it (spec limits)
**Spec:** `dino_nest.png` is **1536×512** RGBA with a 24 px trimmed margin. The unchanged checker `8a38a65` passes the existing nest (1/1).

| Nest aspect (fitted in today's rect) | Windows where it covers the egg row |
|---|---|
| current 2.573 | **5/14** |
| whole 1536×512 canvas, 3.0 (a texture fitted as a whole) | 7/14 |
| full trimmed width at the current height, 3.21 (1488×464, the widest at the current proportions) | 7/14 |
| flatter 3.5 (an assumption: noticeably squashed) | 8/14 |
| flatter 4.0 (an assumption: reads as a strip) | 9/14 |

- **What windows need:** to cover the row inside today's rect, the nest must be **1.62–9.94 : 1** wide.
- **Impossible at the current proportions** (aspect over 3.21) in **7/14** windows: iPhone 17 Pro landscape, iPhone SE landscape, iPad 13" portrait, iPad 13" landscape, iPad Split View 1/2, Stage Manager short window, iPhone Duo inner.
- **Impossible even at 4.0 : 1** in **5/14** windows, which need **5.43–9.94 : 1**: iPhone 17 Pro landscape, iPhone SE landscape, iPad 13" landscape, Stage Manager short window, iPhone Duo inner. A nest that flat would be about 150 px tall on the 1536 px canvas, not a proportionally coherent nest.
- **The cause is geometry, not art:** the rect's height follows the window height (0.1H), while the eggs follow the shorter side. A short landscape window therefore gives a rect about 40 pt tall under an egg row of about 200 pt.

So the requested fix is **not achievable by art within the current spec and the shape-fit integration**. A wider, spec-valid image would move coverage from 5 to at most 7 windows (9 with a squashed nest) and leave 5–7 windows failing.

## Proposal (documentation only; a code change for the owner to approve)
**Size the nest from the egg row instead of the 0.6W × 0.1H rect, using the existing, unchanged nest image:**
- **Width:** nest content width = egg row width × 1.12. **Height:** from the nest's own aspect (never stretched).
- **Horizontal centre:** the egg row's centre. **Vertical centre:** as today (−0.05H). The drawn ellipse stays as the fallback when the texture is absent.

**Measured in all 14 adaptive windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo):**
- It covers the egg row in **14/14** windows, is on screen and inside the safe area in **14/14**, and overlaps nothing (back button, foods, ball, tub) in **14/14**.
- The eggs' bases rest inside the nest in **14/14**.
- Nest size ranges from 178×69 pt (Slide Over) to 576×224 pt (iPad 13").

**Effect:** no new art, no CSV or spec change. A small scene change instead: the same kind of integration-time sizing decision already listed as handoff D4.
- It needs owner approval, code review and native verification. None was done here; this is offline evidence only.
- **If a slightly wider look is still wanted:** the most a coherent spec-valid redraw could add is aspect 3.21 (the full trimmed width). Under the proposal sizing that only changes how far the nest extends past the outer eggs, not whether it covers them, so a redraw is not needed for coverage.

## Evidence (`measure_nest_fit.py`; reproducible: identical bytes on rerun)
- **`measure_output.txt` and `results.json`:** per-window row width, drawn-rect size, the aspect needed, coverage for each candidate aspect, and the proposal's size, coverage, safe-area and overlap results, plus hashes for the nest (`d42a234f…`) and the eggs.
- **`contact_before_after.jpg`:** iPhone 17 Pro portrait, iPhone 17 Pro landscape and iPad 13" landscape. Left of each pair is today's rect fit; right is the proposal sizing. Balanced eggs are on top; the thin outlines are the drawn ellipse, tub and back button.
- **`layouts_1.jpg` and `layouts_2.jpg`:** the same before | after pairs for all 14 windows.
- **Scope:** offline static/image evidence only. Nothing was built, run on a simulator or device, or tested natively.
