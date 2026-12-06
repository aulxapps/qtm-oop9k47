# Dinosaur Nursery egg candidates

Three corrected, original review-only OOPSY sprites matching tier 1 rows 2–4 of `art/handoff/next_3d_batch.csv`.

- Exact filenames and 640×820 RGBA canvases.
- Each visible alpha bound ends exactly at row 796, leaving the required 24 px bottom clearance.
- Horizontally centred with at least 24 px clear space on every edge.
- Faint low-alpha fringe pixels were removed.
- Coral-red accents were changed to sky blue; the three eggs remain visually distinct.
- QA files are outside the candidate folder so the full manifest checker sees only candidates plus `manifest.json`.
- No app bundle, loader, Home, project or release changes.

Run `python3 art/review/qa/dinoNursery/check_candidates.py` before review. Approval and bundling are separate steps.
