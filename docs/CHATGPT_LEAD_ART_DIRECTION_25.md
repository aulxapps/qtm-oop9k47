# OOPSY — Lead art direction: release 25
Owner request, 6 December 2026: ChatGPT leads design, Claude integrates. This is a design handoff, not approval of any art. Keep existing working designs until a superior candidate is accepted; do not duplicate assets already delivered. Read docs/HANDOFF_STATUS.md and art/handoff/flagship_assets.csv first.

## Production style
Premium preschool toy world: rounded, softly sculpted vinyl/clay, joyful eyes and tiny smiles, cream/peach highlights, soft sky, lavender, turquoise and honey, clean silhouettes. Soft top-left light, gentle rim, no black or dark colours, harsh shadows, clutter, branded characters, or gross detail. Preserve approved Oopsy mascot and Plop (machine_plop). No text inside illustrations except requested educational letters/numbers. A child aged 2–5 must identify the interactive object instantly. Realistic toy depth, not flat emoji or generic vector placeholder. Each scene has a distinct theme, not a recoloured template. Keep the central play area calm; decorative objects never compete with hit targets. Use existing approved visual baseline; do not recolour approved references.
 
## Art–engineering contract
Claude: continue game logic, native accessibility and interaction; prepare exact missing-asset inventory for each release route (name, size, anchor, action, currently loaded art). ChatGPT: supply candidate designs, sprite layers, clips and source where available; avoid producing a competing set for assets already in production. Integrate only reviewed candidates on premium/wonderverse. Static cutout and flagship rules differ: see docs/ART_HANDOFF.md and flagship_assets.csv; do not assume mint background for RGBA flagship sprites. Each animation frame has identical canvas, anchor, lighting and scale; no camera drift. Animate 8–12 frames at existing 12 fps where appropriate. Reduce Motion uses stills; no flashing, forced movement or autoplay audio. Keep tap targets >=44pt and audio responsive. Test portrait iPhone, landscape, iPad and split windows before release.
 
## Flagships — first five
- ultimatePoopMachine: cheerful pastel enamel factory with clean central play area, body (already supplied candidate), separate lid, crank, gears, toilet handle (candidate branches already exist). Remaining priority: 4 friendly swirl outputs without replacing approved Plop, toilet shell + water-only 12-frame clip, 8-frame plop clip, factory backdrop. Keep exact CSV canvas/anchor and all frame names.
- carWash: toy wash tunnel, three soft mud splats, chunky roller brush with 8-frame spin, foam/water/shine particles, arch. Existing approved car models and wash background remain; avoid regenerating.
- alphabetVillage: 26 tactile uppercase blocks (consistent letter legibility), bounce clip, six-frame door swing matching existing door; enchanted but uncluttered village.
- dinoNursery: three eggs with distinct patterns, nest and tub, baby longneck/T-rex/triceratops happy and eating clips matching existing babies exactly; egg wobble; no scary teeth.
- counting: 0–10 numerals, number pop clip, woven toy basket, open sunny meadow; reuse approved countable toys.
 
## Remaining 20 — individual design assignments
| Route | Main scene / hero props | Interaction animation |
|---|---|---|
| phonicsExpress | miniature pastel steam train, sound-letter cargo blocks | correct block snaps into wagon, gentle departure |
| colorsShapes | cream craft table, rounded geometric toys in distinct hues | shape lifts, settles, soft success glow |
| colorSort | colour-coded toy sorting bins, chunky matching tokens | bin bounce and token snap |
| shapeCatcher | cloud-soft catch basket and large readable shapes | gentle float, caught shape pop |
| animalSafari | sunny toy safari clearing, approved animal characters | friendly blink, tail/ear wiggle |
| bodyParts | friendly fully clothed toddler-style character, simple body markers | targeted soft highlight, nod |
| feelings | expressive plush faces, neutral/happy/sad/surprised with clear features | eyes and brows change gently |
| patternRailway | toy tracks, repeating colour/shape carriages | coupling snap and train roll |
| littleSupermarket | play shop shelves, basket, approved fruit and food toys | item drops, basket bounce |
| weatherScientist | sunny cloud laboratory, weather tokens, rain/sun/snow | gentle cloud drift and droplets |
| oceanLab | clear shallow pastel underwater world, friendly fish, shells | fin wiggle and small bubbles |
| aroundTheWorld | toy globe, original landmark miniatures, luggage | globe turns gently, landmark pop |
| roadSafetyTown | miniature crossing, light, child with grown-up | signal changes; safe pedestrian sequence |
| iceCreamFactory | pastel dispenser, cone, scoop, sprinkles | scoop drops, topping sprinkle |
| surpriseEggKingdom | bright toy egg stands, patterned eggs, original surprise toys | crack stages, reveal bounce |
| animalSpa | soft tub, towel, brush, friendly approved animals | bubbles, rinse and happy wiggle |
| kineticSand | sand tray, moulds, shovel, soft castle forms | smooth mould lift and crumble |
| paintStudio | approved easel, chunky brush, original pictures | paint fill, small sparkle |
| musicalWaterPark | toy fountains, coloured water instruments | gentle water arcs triggered by play |
| littleBakery | cozy toy oven, dough, cookie cutters, mixing bowl | knead, rise, decorate |
 
## Delivery and sign-off
Candidate art only, new chatgpt/* branches, [skip ci], no PR, no hosted build or new paid services. Original sources and SHA-256 manifest per asset. Run check_flagship_candidates.py for flagship deliveries; use the existing ingestion checks for standard assets. Claude independently checks scale, colour, legibility, hit zones and full clips. Owner approval remains required. First release exactly 15 LEARN + 10 FUN from ReleaseScope.swift; retain other 64 games in source, do not add to current release. No external TestFlight, no App Store submission. Native verification and existing owner gates remain mandatory.
 
## Claude: next response requested
Provide a machine-readable missing-art queue for the five flagships first, marking existing chatgpt branches received/reviewed, then for the other 20 games. Continue native integration in parallel. Do not stop working waiting for art unless no independent task remains. Do not replace approved assets or turn candidate art approval into an automated pass.
