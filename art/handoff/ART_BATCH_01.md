# Art batch 01: 12 missing character files

Style reference: `art/handoff/approved_reference_sheet.png` (owner-approved files). Match their soft 3D toy look; do not copy them.
Full rules: `docs/ART_HANDOFF.md`.

These 12 complete Ocean Paradise, Bubble Universe, Animal Spa and Animal Orchestra, and two of the three Surprise Egg toys.

## Rules for every file

- **Canvas:** 1024×1024 PNG.
- **Background:** flat mint `#8ED5A8` with nothing else on it. No shadow, ground, glow or texture on the mint.
- **Margin:** at least 40 px of clear mint on every side.
- **One piece:** one connected subject that fills at least half the canvas, with no mint showing through gaps inside it.
- **Look:** soft 3D vinyl or clay toy. Light from the top left, gentle rim light, soft purple-tinted shading. Big friendly eyes, pink cheeks, small smile. Chunky shapes, no thin parts.
- **Colour:** no greens close to the mint backdrop. Keep blues and greens deeper or bluer than it.
- **Content:** no text, logos, numerals or known characters.

## Files

| # | File | Game | Description |
|---|---|---|---|
| 1 | `obj_fish.png` | oceanParadise, bubbleUniverse | Tiny round toy fish, side view. Warm orange body with two soft cream bands and a cream tummy. One big friendly eye and a small smile. Short rounded tail fin, one small side fin touching the body, low rounded top fin. Plump, almost as tall as it is long. |
| 2 | `obj_dolphin.png` | oceanParadise | Chubby dolphin, side view, body gently curved like a smile. Soft lavender-blue back and cream tummy. Short rounded smiling beak, one big eye, rounded back fin. One flipper against the body; tail flukes turned up and kept close to the body. |
| 3 | `obj_octopus.png` | oceanParadise | Octopus sitting and facing the viewer. Coral-pink round head with pink cheeks, two big eyes and a small smile. Eight short, thick arms curl outward at the tips and all touch at the base, with no gaps. Paler pink undersides. |
| 4 | `obj_crab.png` | oceanParadise | Crab facing the viewer. Wide rounded coral shell, two eyes on short thick stalks, small smile. Two chunky rounded claws held up close to the shell; six short stubby legs tucked under the shell edge. |
| 5 | `spa_puppy.png` | animalSpa | Happy puppy sitting in a low round tub, front view. Cream with one coral ear, front paws on the rim, small open smile. **Shared tub (files 5–7):** lavender with a pale rim, seen from the front, filling the lower 40 % of the picture, a little foam on the rim. |
| 6 | `spa_kitten.png` | animalSpa | Calm kitten in the same tub. Lilac-grey with a white tummy. Pointed ears with pink insides, eyes gently closed or half closed, paws on the rim. |
| 7 | `spa_bunny.png` | animalSpa | Bunny in the same tub. White, with upright ears that are pink inside, pink nose, paws on the rim. |
| 8 | `orchestra_cats.png` | animalOrchestra | Three cats (cream, lilac-grey and caramel) standing on a little bandstand, paws held out ready. **Shared for files 8–10:** a low wooden platform with a coral front edge across the bottom quarter; no instruments drawn; the group overlaps into one connected piece. |
| 9 | `orchestra_frogs.png` | animalOrchestra | Two frogs on the same bandstand, hands ready. Golden-yellow with orange spots (not green). |
| 10 | `orchestra_bears.png` | animalOrchestra | Three bear cubs on the same bandstand, hands ready. Warm brown, honey and cream. |
| 11 | `eggs_toy0.png` | surpriseEggKingdom | Duckling popping out of an egg, wearing a tiny crown, wings up. Soft yellow body, orange beak and feet, small golden crown with coral dots, pink cheeks. Show the duckling only, no egg. |
| 12 | `eggs_toy1.png` | surpriseEggKingdom | Little wind-up robot, arms up. Rounded lavender body with a turquoise-blue chest panel that is bluer than the mint. Square head with two big round eyes and a smile. Golden wind-up key on its back, touching the body. Short legs. |

The next file after this batch is `eggs_toy2.png`: a baby unicorn sitting and smiling. Cream-white body, short rounded golden horn, soft pink and lavender mane and tail curled against the body.

## Intake

1. Use the exact file names above. Put the files in `art/incoming/` or send them to Deep.
2. Each file is first run with `scripts/ingest_generated.py <file> --inspect`, then through the guarded intake. The original's hash is recorded.
3. A file that fails any check is redrawn; the checks are never relaxed.
4. An accepted file stays `pendingApproval`. Its games stay developer-only until Deep approves the art.
