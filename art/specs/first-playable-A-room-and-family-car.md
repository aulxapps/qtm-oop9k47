# First playable assets: Alphabet "A" room + Car Wash family car

Precise specs matched to the current code on `premium/wonderverse`. For every image:
- Start the prompt with the STYLE LOCK.
- Attach `magical-playroom-approved.png`.
- Use **original designs only**.
- Put **nothing touching the subject**, and **no text, no watermark**.

Deliver by chat attachment or into `Downloads\PoopMachine-Art\`. Claude checks each file (size, alpha, SHA-256), cuts it out, trims it, checks the edges, and only then integrates it.

---

## A. Magical Alphabet Village: the "A" house room (4 objects + room)

### A1. `village_interior.png`: room background
| Field | Value |
|---|---|
| Size / orientation | 1024×1536 portrait, solid background (no alpha needed) |
| Layer | Background (back-most) |
| Camera | Straight-on, eye level, slight wide angle |
| Content | Cosy rounded cottage interior: painted-wood walls, a round window, shelves at the **left and right edges only**, a soft rug. **Empty**: no characters, no objects, no letters, no text |
| Framing | Floor line (where the wall meets the floor) at **y ≈ 1150** (lower quarter). **Keep the central area x 200–824, y 250–1150 calm and uncluttered**: objects fly, hop and fall there |
| How it's used | Aspect-fill into the room panel, anchored at the bottom. Phones crop about 10–30% from the sides and iPad crops the top, so keep important detail away from the outer 100 px |

### A2. Objects: one file per object, individual images
Common to all four:
- **1024×1024**, flat plain **mint #8ED5A8** background (for clean cut-out). Never transparent-looking checkerboards.
- Subject centred, filling **about 75% of the frame**, with at least 80 px clear margin on every side.
- Three-quarter view; **animals face RIGHT**.
- Soft toy render, consistent lighting from the top-left, **no cast shadow on the floor** (the game adds its own).
- Display size in game: about **30% of the screen's short side** (iPhone about 120 pt ≈ 360 px; iPad about 310 pt ≈ 620 px). 1024 px source is enough; Claude trims it to the subject.
- **Anchor = centre of the trimmed subject.** Physics shape = circle of radius 0.42 × the shorter side, so a compact silhouette is best (no long thin parts sticking out).

| File | Behaviour in game | Pose / framing rules | Interaction points |
|---|---|---|---|
| `obj_apple.png` | **Food**: drag, throw, bounces; dropped near the alligator's mouth, it gets eaten (and a new apple drops in) | Round shiny apple with a leaf, upright | Centre only |
| `obj_aeroplane.png` | **Flyer**: hovers and bobs; after a fling it flies a figure-8 loop; tilts with speed | Toy propeller plane, **side view facing right**, wings level, propeller at the **right** edge | Tilt pivot = centre. Optional `obj_aeroplane_propeller.png` (a propeller alone, 512×512, centred) to spin |
| `obj_ant.png` | **Creature**: hops around and turns; tap = big hop + giggle | Cute ant standing on all legs, facing right, feet on an imaginary line at the bottom of the subject | Feet = bottom of the subject (it lands on the floor) |
| `obj_alligator.png` | **Eater**: walks/hops; food dropped within 0.55 × its width of the mouth is eaten (chomp, hearts, "Yum!") | Friendly alligator, **facing right**, mouth closed, smiling | **Mouth tip at about 82% of the width from the left, 42% from the top** (of the trimmed subject). The game feeds food to that point |

Optional animation frames (same canvas, same pose, same position, only the part named changes), wired in as soon as they arrive:
- `obj_alligator_open.png`: mouth wide open, for the moment before the chomp
- `obj_alligator_blink.png`: eyes closed
- `obj_ant_blink.png`: eyes closed

On screen, Claude draws the title **"A a"** and speaks **"A … /æ/ … apple, aeroplane, ant, alligator"**. Do not put letters on any image.

---

## B. Ultimate Car Wash: family car (`vehicle_0`)

### B1. `vehicle_0.png`: the whole car (required)
| Field | Value |
|---|---|
| Size / orientation | **1536×1024 landscape** |
| Background | Flat plain **mint #8ED5A8** (contrasts with the light car, not used on the car) |
| Camera | **Exact side view (orthographic feel), facing RIGHT**, no perspective tilt, horizon at wheel height |
| Car | Rounded friendly family toy car; **body paint plain light neutral (#EEEEEE–#F4F1EC) with soft shading**, so the game can repaint it any colour. Windows, bumpers, lights and wheels in their own colours. Friendly face at the front-right: headlight eyes + small smile |
| Framing | Car spans **x ≈ 150 to 1386** (about 80% of the width), centred. **Ground line (bottoms of both tyres) at y = 900.** Roof top no higher than y ≈ 250 |
| Wheels | Two identical round wheels, **fully visible, not hidden by the body or arches**, simple hub with 4–5 spokes or dots so rotation is visible. Front wheel centre at about 74% of the car length, rear at about 28% |
| Must avoid | Mud, foam or water (the game adds them), text, logos, number plates, shadows on the ground, other objects |

**What Claude builds from it:**
- `body`: the car with wheel wells repaired.
- `wheel`: one wheel cut out, pivot at the hub centre, spins while driving.
- `paint mask`: only the light body paint is recoloured by the paint tool; windows and face never change colour.

Placement in game:
- Anchor at the **bottom centre (x 768, y 900)**, on the wash-bay floor.
- Car width = min(82% of screen width, 560 pt).

Interaction zones (relative to the car body bounding box):

| Zone | Where | What happens |
|---|---|---|
| Mud and foam | Body from 22% to 85% of the height, full length | 44 mud patches clear gradually; foam builds up; drips run down |
| Wheel mud | Each wheel disc | Needs its own scrub |
| Face | Front 20% of the length, around the headlight | Tap = honk or giggle |
| Body | Anywhere else | Tap = funny sound + suspension bounce |
| Shine sweep | Diagonal band across the body | Shows when wet or polished |

### B2. Optional now, needed next: `carwash_bg.png`
1024×1536 portrait, solid background. A tiled toy car-wash workshop:
- A roller garage door centred at the back (closed).
- Brush arches at the left and right edges, pipes, soap dispensers, shelves, a floor drain.
- The **floor area y 900–1300 must be clear and flat**: the car sits there with its ground line at about y 1180 of this image.
- Keep the centre calm.
