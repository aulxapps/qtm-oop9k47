# Optional local native QA on a Mac (no cloud CI, no cost)

From Codex's Mac test kit (5 Dec 2026), checked against this repo and adapted. **Nothing here has been run**: this workspace is Linux, so the script has only passed a shell syntax check.

- `scripts/native_qa_mac.sh`: run from the repository root on a Mac with full Xcode and an iOS simulator. It refuses a dirty checkout, records the commit and Xcode version, lists simulators, generates the Xcode project from `project.yml` with XcodeGen (the `.xcodeproj` is not committed; `brew install xcodegen`, free), then builds for testing and runs the unit and UI tests with signing off, on the simulator you pass as `OOPSY_DESTINATION="platform=iOS Simulator,id=<UDID>"`. Evidence (logs, `.xcresult` bundles, test summary) goes to `~/OOPSY-QA/<commit>-<time>` outside the repo.
- Verified against the repo: project `PoopMachine.xcodeproj` (generated), scheme `PoopMachine` (the internal name kept for compatibility), the same `xcodegen generate` step the CI workflow uses. Override with `OOPSY_PROJECT`, `OOPSY_WORKSPACE` or `OOPSY_SCHEME` if needed.
- No remote writes, no account or signing set-up, no CI dispatch, no billing changes, no publishing.
- `route_checklist.csv`: the manual 89-route checklist (every row NOT RUN), identical to `docs/native-qa-plan-2026-12-05/native_route_checklist.csv`; route IDs match `art/handoff/route_matrix.csv` exactly. Fill `native_status`, `commit_sha`, `device_os` and `test_evidence` only from a real run.
- Useful launch flags on a Debug build: `-devGames YES -devOopsyHome YES` (Oopsy home preview), `-previewClassicInstructionReplay` (the DEBUG-only replay button in five original learning games).
- A passing automated run does not prove the 89 games were played: the checklist is separate, and a successful build is not a listening or approval sign-off.
