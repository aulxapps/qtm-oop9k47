# Native release verification — test plan, NOT test results

Generated from the latest 89-route source audit. No native run has started. Use the current clean private branch and record exact commit, Xcode version, simulator/device model, OS, workflow run ID and result artifact. Do not count source checks or browser preview as native. Do not start paid CI runs or alter budget/permissions.

## Run order when a supported runner becomes available
1. Compile and unit-test using existing scheme and workflow, preserve .xcresult/report; stop to diagnose failures rather than launching new repeated paid jobs.
2. UI smoke test home: door opening/walk-in animation, correct library, all 89 routes, route return and parent gate. Test small iPhone, large iPad/landscape and reduced motion. Capture real screenshots only from running app.
3. Follow the CSV for each title. Record individual native evidence and results; no bulk "pass" without actual observations. Five optional classic replay gaps remain honest and unchanged unless owner decides.
4. Audio focused checks: speaker/headphones at conservative volume, correct pronunciation of selected vocabulary (e.g. yo-yo, letter sounds, counting, labels), incorrect-answer encouragement, no overlapping speech, music ducking, child-name input/clear, independent parent toggles, interruption/background/resume, no unexpected network use, pause and exit.
5. Original 26 regression: verify unchanged route behaviors and approved art; 63 premium routes remain gated until owner acceptance. Check final selected art against recorded fingerprint and actual cover/scene renders, do not activate preview candidates.
6. Stop release handoff until owner decisions, rights review, and native successful build/unit/UI tests. Native gameplay/audio manual checks are separate from build success.

## Evidence rules
- A source-confirmed feature is not a runtime success.
- A failed action startup is not a failed Swift test.
- Use actual launchable build, test logs and real screenshots; each result must identify commit and device information.
- Candidate variants remain review-only. No publishing, budget, permission or approval changes.
