# Dinosaur Nursery premium cracked egg: review-only candidate (not bundled, not approved, not integrated)

Branch `claude/dino-egg-cracked-candidate`, based on `a225b62` (chatgpt/dino-eggs-tier1, the verified premium eggs).

## Assessment of the obj_egg / obj_egg_cracked pair
- **What exists.** On every remote branch, `obj_egg.png` and `obj_egg_cracked.png` have exactly one version each: the flat batch15 drawings from ce04651. They are bundled as candidates and are not premium soft-3D.
- **The premium whole state** is `dino_egg_spotty/stripy/dotty.png` at a225b62 (opaque balanced versions at 46bd3ea). The flagship sheet's egg row uses these instead of `obj_egg`.
- **`obj_egg` itself** is shared by six games and is not part of the flagship egg row, so it was left alone.
- **The premium cracked state was missing.** The sheet (2bc34b2) reuses `obj_egg_cracked.png (exists)` for all three eggs, and that file is the flat drawing. When the game swaps it in, it is squeezed by about 5% (639×854 drawn into a 639×810 egg node).

## Candidate
- `art/review/flagships/dinoNursery/obj_egg_cracked.png`, sha256 `bb9b8dd3840493d51dd6c91825a3ea82929ab007c97a9cc846652c000c1351a9`.
- It meets the sheet's row values: 640×820 sRGB RGBA, transparent, trimmed with a 24 px clear margin (24 at the bottom, like the counterpart), and a bottom-centre anchor.
- It is the same egg on the same base: from row 395 to the base, every row is byte-identical to the counterpart. The top is tipped open along a zigzag crack and shows a soft cream-to-peach interior, with short tapered hairline cracks.
- New pixels use only light cream, peach and lilac. There is no text and no imported or third-party art.
- `make_egg_cracked.py` rebuilds the file byte for byte (Pillow and numpy only). Its source is recorded in this folder's `manifest.json`.

## Evidence (reproduce: `python3 art/review/qa/dinoEggCracked/verify_egg_cracked.py . art/review/qa/dinoEggCracked`)
- `verify_output.txt` and `results.json` report 16/16 checks passing, covering inventory, spec, anchor, determinism, continuity, palette, clean edges, the checker and the 14 windows.
- In all 14 windows, the cracked state keeps the whole egg's base line and width in the same egg node. Its base rests on opaque nest pixels (100% of samples), it stays inside the safe area, and it is clear of the back button, foods, ball, tub and the other two eggs.
- `before_after_1.jpg` and `before_after_2.jpg` show, per window, the first egg slot before (today's flat cracked egg) and after (this candidate).
- `pair.jpg` shows the counterpart, the candidate, and today's flat file as the game squeezes it.

## Open prerequisites (owner decisions, not done here)
1. **Checker gap.** The unchanged checker 8a38a65 has no rule for this file, because the sheet marks it "(exists)". It reports it only as a note, "not in flagship_assets.csv", and gives 0 fails; the three eggs pass. To make the checker enforce this file, its row would need to list the cracked state as a required premium file.
2. **One cracked stage for three different eggs.** The sheet reuses one cracked stage for all three eggs. This candidate continues the spotty egg exactly, so the stripy and dotty eggs would still change pattern when they crack. Matching all three would need per-egg cracked files plus a spec and code change.
3. **Integration and approval.** Nothing has been integrated or approved. Integration would mean replacing `PoopMachine/Art/Objects/obj_egg_cracked.png`, which needs owner approval and a separate integration task.
