# Dinosaur Nursery tub-art integration candidate (review-only, not merged, not approved)

Branch `claude/dino-tub-art-integration-candidate`, based on `2bc34b2`, which carries the nest integration f6ebc91 and the exact flagship hand-off spec.

## What changed
- `PoopMachine/Art/Sprites/dino_tub.png`:
  - a byte-for-byte copy of `chatgpt/dino-tub-tier1` @ `3a0bd825` (sha256 65255e76…6ee6561);
  - its provenance is in `provenance.json`, including the source manifest verbatim;
  - it is the only bundle file named `dino_tub`.
- `FunGames.swift`, `DinoNurseryScene.setUp()` only. If `ArtLoader.texture("dino_tub")` loads:
  - the visible tub (973×478 px at 26, 266 on the 1024×768 canvas) is **aspect-fitted inside the drawn tub's rect** (`0.12W, −0.43H, 0.36W × 0.13H`) and centred on it;
  - it sits at z −5 and its height comes from the texture's own aspect (never stretched).

  Otherwise the unchanged 2bc34b2 drawn tub is used.
- Not changed:
  - `tubRect` and the bath drop target (`tubRect.insetBy(dx: 0, dy: -30)`);
  - the `place()` seat point, all touch areas and the gameplay;
  - the nest code, other games, the shared kit, the approved Home and the approved art.
- Governance: `dino_tub` was added to `art/manifest.json`, under the dinoNursery assets and `pendingApproval`. `AssetManifest.swift`, the handoff CSV/summary and `docs/INVENTORY.md` were regenerated. The art is a candidate awaiting owner approval, and Dino Nursery stays developer-only. With the 2bc34b2 generator fix, the handoff ledger shows the exact spec: 1024×768 transparent PNG, 24 px clear margin.

## Evidence (reproduce: `python3 art/review/qa/dinoTubArtIntegration/verify_tub_integration.py . art/review/qa/dinoTubArtIntegration`)
- `verify_output.txt` and `results.json` report 15/15 checks passing. In the 14 windows:
  - fit and centre errors are 0.0 pt and the art is never stretched;
  - the art never extends past the old drawn tub or the drop target;
  - the seat point lands on the tub's water, and the seated babies stay within the tub's width;
  - the tub is inside the safe area and clear of the back button, ball, foods, eggs and nest.
- The unchanged checker 8a38a65 gives the bundled tub and nest 2 passes and 0 fails.
- `check_logic_output.txt` (rc=0) and `art_isolation_output.txt` (rc=0).
- `layouts_1.jpg` and `layouts_2.jpg` show each window with the art on the left and the fallback on the right. The outlines are:
  - blue for the back button;
  - orange for the drop target;
  - green for the safe area;
  - magenta for the seat point.

## Review notes
- In wide, short windows the tub is limited by height. For example, iPhone 17 Pro landscape draws it at 106×52 pt inside a 315×52 pt drawn tub. The drop target stays the full old rect, so the tub looks smaller but plays the same. A larger tub there would need an owner decision on layout.
- For reference, the unchanged drawn fallback tub goes past the safe area in iPhone 17 Pro landscape. The art does not.

## Remaining native gates
- No Xcode build, simulator, XCTest or device run has been done.
- Owner art approval is still needed.
- Hosted CI is paused at A$0.
- TestFlight is pending explicit approval.
