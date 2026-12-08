# Dinosaur Nursery nest-art integration candidate (review-only, not merged, not approved)

Branch `claude/dino-nest-art-integration-candidate`, based on `b52af97` (chatgpt/dino-nest-adaptive-sizing, verified at 5e4dc97).

## What changed
- `PoopMachine/Art/Sprites/dino_nest.png`: byte-identical to the art reviewed at `f576884` (sha256 d42a234f…985e). It is the only bundle file named `dino_nest`.
- `FunGames.swift`, `DinoNurseryScene.setUp()`. If `ArtLoader.texture("dino_nest")` loads, the nest is a sprite:
  - canvas width = nestWidth × 1536/1194, so the visible 1194×464 shell exactly matches the ellipse b52af97 draws;
  - height comes from the texture's own aspect (it is never stretched);
  - same centre and z as the ellipse.
  Otherwise the unchanged b52af97 ellipse is drawn.
- Governance: `dino_nest` was added to `art/manifest.json`, under the dinoNursery assets and `pendingApproval`. These files were regenerated: `AssetManifest.swift`, the handoff CSV/summary and `docs/INVENTORY.md`. The art is a **candidate, awaiting owner approval**, and Dino Nursery stays `inDevelopment` (developer-only).
- Not touched:
  - balanced eggs (46bd3ea), egg wobble and the other candidate assets;
  - the approved Home, approved baseline and production refs;
  - checker 8a38a65;
  - every other game.

## Evidence (reproduce: `python3 art/review/qa/dinoNestArtIntegration/verify_integration.py . art/review/qa/dinoNestArtIntegration`)
- `verify_output.txt` and `results.json` report 11/11 checks passing. In the 14 adaptive windows:
  - the visible shell matches the ellipse with a 0.00 pt error, and the anchor is 0.00 pt off;
  - all egg bases sit on opaque nest pixels (100%);
  - the nest is in the safe area and overlaps nothing;
  - the texture is never stretched.
- The unchanged checker 8a38a65 gives the bundled nest 1 pass and 0 fails.
- `check_logic_output.txt`: the full offline suite returns rc=0.
- Art isolation: rc=0.
- `layouts_1.jpg` and `layouts_2.jpg` show each window with the art on the left and the fallback ellipse on the right.
- Fallback: `ArtLoader.texture` returns nil when the file is missing, and the else branch is the b52af97 ellipse verbatim (geometry verified at 5e4dc97).

## Known limitation
`art/handoff/pending_art.csv` lists dino_nest with the generator's default spec text "1024×1024 on mint". The real spec, 1536×512 with a 24 px margin, is in `art/handoff/flagship_assets.csv`. The generator was not changed.

## Remaining native gates
- No Xcode build, simulator, XCTest or device run has been done (offline only).
- Owner art approval is still needed.
- Hosted CI is paused at A$0.
- TestFlight is pending explicit approval.
