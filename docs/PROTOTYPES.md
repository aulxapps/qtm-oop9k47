# Developer-only prototypes

These are three original toddler mechanics. They sit outside the 63-game catalogue (`GameCatalog.all` is unchanged).
They are never visible to children: `isChildVisible` returns false for `.prototype`.
They appear in the Library only when both `-devGames YES` and `-devPrototypes YES` are set. Open one directly with `-startScreen game:protoDotToDot` (or `protoFingerMaze` or `protoHeavyLight`).

| Id | World | What the child does |
|---|---|---|
| `protoDotToDot` | Learn | Touch the shining dot, then drag to the next to join it. When the shape closes it fills and is named. There are 6 pictures: kite, house, star, boat, fish, heart. No numerals are shown, and a hint glows after 4 s idle. |
| `protoFingerMaze` | Fun | Drag a toy along a wide soft path to its goal. There are 5 mazes: bunny→carrot, teddy→blanket, monkey→banana, duck→boat, panda→ball. If the finger leaves the path, the toy waits ("Back to the path!"). |
| `protoHeavyLight` | Learn | Drop two things on the scale pans, watch the beam tip, then tap the heavy one. There are 10 rounds using weights 1–6. After 2 wrong taps the heavy pan glows. |

Code:
- Rules and layouts: `Wonderverse/Logic/PrototypeGames.swift`.
- Scenes: `Wonderverse/Prototypes/PrototypeScenes.swift`.
- Catalogue and host: `Wonderverse/Prototypes/PrototypeCatalog.swift`.

Tests:
- `PoopMachineTests/PrototypeGamesTests.swift` (unit).
- `PoopMachineUITests/PrototypeUITests.swift` (UI).
- `scripts/check_prototypes.py`, a Python mirror run by `check_logic.py`. It plays both rules through twice and proves the layouts on 14 window shapes: dot targets ≥ 68 pt, path ≥ 60 pt wide, scale items ≥ 64 pt.

Licences: no third-party code or assets were added. The geometry (nearest point on a polyline, beam tilt) is standard and written here. All pictures, layouts, words and sounds are original or already in the app.

Art: each prototype falls back to gradients and the existing `obj_<word>` pictures or emoji stand-ins. Optional backdrops: `proto_dots_bg`, `proto_maze_bg`, `proto_scale_bg` (1024×1536 RGB).

Status: none of this has been compiled or run on a device yet. It needs the next native build and Deep's review before any production use.
