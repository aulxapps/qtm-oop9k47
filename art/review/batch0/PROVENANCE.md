# Artwork batch 0: provenance of the Living Storybooks cover

Status: **candidate, not owner-approved** (`pendingApproval` in `art/manifest.json`); the game stays behind the developer switch.

This cover was made on 4 Dec 2026, before the numbered batches and their provenance files existed, so it had a log entry but no record here. This record was written on 5 Dec 2026 **from the git history and the intake log only**; nothing was redrawn, replaced or re-approved.

| Evidence | Value |
|---|---|
| Bundled file | `PoopMachine/Art/Covers/cover_livingStorybooks.jpg`, 152,572 bytes, sha256 `e70efcd3fd5979c47b62321995145835b49539ccabe0a286201b78642bf62e03` |
| Same bytes as in commit | `7d7b900` ("Living Storybooks cover candidate B …"), unchanged since |
| Source PNG | `art/review/cover_livingStorybooks_B.png` = `art/incoming/cover_livingStorybooks.png` = the copy in this folder, sha256 `bfafe42a64ff0be441b4b7cde36a33b4828f94785b506d30190e3b93bca9c420` (the value in `art/incoming/LOG.md`) |
| Script | `scripts/compose_cover_storybooks_v2.py` (added in `7d7b900`); not re-run for this record |
| Made from | approved layers `village_interior`, `obj_ant`, `obj_apple`, `obj_alligator`, plus a book, light and sparkles drawn in the script. No generation service, no third-party art. |
| Earlier version | candidate A, commit `b4d040a`, `scripts/compose_cover_storybooks.py`, kept as `art/review/cover_livingStorybooks_A.png` |

Not verified: that re-running the script today reproduces the same bytes.
