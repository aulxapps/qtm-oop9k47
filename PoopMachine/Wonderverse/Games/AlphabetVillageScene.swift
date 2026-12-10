import SpriteKit
import UIKit

/// LEARN · Magical Alphabet Village
/// A street of 26 letter houses. FREE EXPLORATION is the default: open any door and step inside a room
/// full of animated things that start with that letter (A: apple, aeroplane, ant, alligator) — drag them,
/// fling the aeroplane into a loop, feed the apple to the alligator, tap the ant to make it hop. Every
/// tap says the word with its true Australian-English first sound (IPA, no added "uh").
/// GUIDED mode is optional (Panda button): Panda suggests a letter; finding it fills the star jar.
/// Nothing ever blocks exploring.
final class AlphabetVillageScene: WonderScene, PlaygroundDelegate {
    private var playsSinceLine = 0                       // RouteAudio: a run of play, then quiet, may earn a rare reaction
    private var lastPlayAt: TimeInterval = 0
    struct Thing { let word: String; let art: String; let behaviour: PlayBehaviour }
    struct Letter { let letter: Character; let things: [Thing] }

    private static func T(_ w: String, _ a: String, _ b: PlayBehaviour) -> Thing { Thing(word: w, art: a, behaviour: b) }

    static let letters: [Letter] = [
        Letter(letter: "a", things: [T("apple", "🍎", .food), T("aeroplane", "✈️", .flyer), T("ant", "🐜", .creature), T("alligator", "🐊", .eater)]),
        Letter(letter: "b", things: [T("banana", "🍌", .food), T("bear", "🐻", .eater), T("ball", "⚽", .ball), T("butterfly", "🦋", .flyer)]),
        Letter(letter: "c", things: [T("cake", "🍰", .food), T("cow", "🐮", .eater), T("cat", "🐱", .creature), T("car", "🚗", .toy)]),
        Letter(letter: "d", things: [T("donut", "🍩", .food), T("dog", "🐶", .eater), T("duck", "🦆", .creature), T("drum", "🥁", .tapper(.drum))]),
        Letter(letter: "e", things: [T("elephant", "🐘", .creature), T("egg", "🥚", .egg(taps: 3, hatchInto: "🐥")), T("eagle", "🦅", .flyer)]),
        Letter(letter: "f", things: [T("frog", "🐸", .creature), T("fish", "🐟", .floater), T("flower", "🌸", .tapper(.glow)), T("fox", "🦊", .creature)]),
        Letter(letter: "g", things: [T("grapes", "🍇", .food), T("goat", "🐐", .eater), T("giraffe", "🦒", .creature), T("guitar", "🎸", .tapper(.chime))]),
        Letter(letter: "h", things: [T("honey", "🍯", .food), T("hippo", "🦛", .eater), T("helicopter", "🚁", .flyer), T("horse", "🐴", .creature)]),
        Letter(letter: "i", things: [T("ice cream", "🍦", .food), T("iguana", "🦎", .eater), T("insect", "🐞", .creature)]),
        Letter(letter: "j", things: [T("jellyfish", "🪼", .floater), T("juice", "🧃", .toy), T("jeep", "🚙", .toy)]),
        Letter(letter: "k", things: [T("kiwi fruit", "🥝", .food), T("koala", "🐨", .eater), T("kangaroo", "🦘", .creature), T("kite", "🪁", .flyer)]),
        Letter(letter: "l", things: [T("lemon", "🍋", .food), T("lion", "🦁", .eater), T("ladybird", "🐞", .creature), T("leaf", "🍃", .floater)]),
        Letter(letter: "m", things: [T("mango", "🥭", .food), T("monkey", "🐵", .eater), T("mouse", "🐭", .creature), T("moon", "🌙", .floater)]),
        Letter(letter: "n", things: [T("nuts", "🥜", .food), T("nest", "🪺", .toy), T("noodles", "🍜", .toy)]),
        Letter(letter: "o", things: [T("orange", "🍊", .food), T("otter", "🦦", .eater), T("octopus", "🐙", .creature), T("owl", "🦉", .flyer)]),
        Letter(letter: "p", things: [T("pear", "🍐", .food), T("pig", "🐷", .eater), T("penguin", "🐧", .creature), T("parrot", "🦜", .flyer)]),
        Letter(letter: "q", things: [T("queen's crown", "👑", .toy), T("quail", "🐦", .creature)]),
        Letter(letter: "r", things: [T("rice ball", "🍙", .food), T("rabbit", "🐰", .eater), T("rocket", "🚀", .flyer), T("rainbow", "🌈", .tapper(.glow))]),
        Letter(letter: "s", things: [T("strawberry", "🍓", .food), T("snake", "🐍", .eater), T("snail", "🐌", .creature), T("sun", "☀️", .tapper(.glow))]),
        Letter(letter: "t", things: [T("tomato", "🍅", .food), T("turtle", "🐢", .eater), T("train", "🚂", .toy), T("teddy", "🧸", .toy)]),
        Letter(letter: "u", things: [T("umbrella", "☂️", .floater), T("unicorn", "🦄", .creature), T("UFO", "🛸", .flyer)]),
        Letter(letter: "v", things: [T("violin", "🎻", .tapper(.chime)), T("van", "🚐", .toy), T("volcano", "🌋", .tapper(.erupt))]),
        Letter(letter: "w", things: [T("watermelon", "🍉", .food), T("whale", "🐳", .creature), T("worm", "🪱", .creature)]),
        Letter(letter: "x", things: [T("fox", "🦊", .creature), T("box", "📦", .toy), T("T-rex", "🦖", .creature)]),
        Letter(letter: "y", things: [T("yoghurt", "🥛", .food), T("yak", "🐃", .eater), T("yo-yo", "🪀", .ball), T("yacht", "⛵", .floater)]),
        Letter(letter: "z", things: [T("zucchini", "🥒", .food), T("zebra", "🦓", .eater)]),
    ]

    /// Pastel house colours (white, cream, silver, soft blue/green first; no red / black / dark blue).
    private static let houseColors: [UIColor] = [
        UIColor(red: 0.80, green: 0.92, blue: 1.00, alpha: 1), UIColor(red: 0.82, green: 0.95, blue: 0.84, alpha: 1),
        UIColor(red: 1.00, green: 0.96, blue: 0.86, alpha: 1), UIColor(red: 0.92, green: 0.90, blue: 1.00, alpha: 1),
        UIColor(red: 1.00, green: 0.89, blue: 0.93, alpha: 1), UIColor(red: 0.93, green: 0.94, blue: 0.96, alpha: 1),
    ]
    private static let roofColors: [UIColor] = [
        UIColor(red: 0.62, green: 0.80, blue: 0.95, alpha: 1), UIColor(red: 0.60, green: 0.84, blue: 0.66, alpha: 1),
        UIColor(red: 1.00, green: 0.80, blue: 0.55, alpha: 1), UIColor(red: 0.74, green: 0.66, blue: 0.95, alpha: 1),
        UIColor(red: 1.00, green: 0.70, blue: 0.80, alpha: 1), UIColor(red: 0.80, green: 0.82, blue: 0.86, alpha: 1),
    ]
    private static let ink = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)

    private final class House {
        let index: Int
        /// The placed container on the street that holds this house's body, door (with its letter) and window peek.
        let node: SKNode
        let body: SKSpriteNode
        let door: SKSpriteNode
        var wiggleAt: TimeInterval = -9
        init(index: Int, node: SKNode, body: SKSpriteNode, door: SKSpriteNode) { self.index = index; self.node = node; self.body = body; self.door = door }
    }

    private let cam = SKCameraNode()
    private let street = SKNode()
    private var houses: [House] = []
    private var guide: CharacterNode?
    private let hud = SKNode()
    private let bubble = SKNode()
    private let bubbleLetter = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    private let modeButton = SKNode()
    private var jarStars: [SKSpriteNode] = []
    private var spacing: CGFloat = 300
    private var houseW: CGFloat = 220
    private var groundY: CGFloat = 0
    /// House whose visible door took a touch inside the mode button's touch circle (opened on a tap, dropped on drag/cancel).
    private var haloDoorHouse: House?
    private var guided = false
    private var target: Int?
    private var stars = 0
    private var built = false
    private var lastHint: TimeInterval = 0

    // interior
    private var room: SKNode?
    private var roomPlay: Playground?
    private var roomExit: SKNode?
    private var roomTouches: [UITouch: Bool] = [:]
    // phase 2 (ChatGPT review): every discovery fills a dot; a finished room makes its house bloom on the street
    private var bloom = VillageBloom(bloomed: VillageBloom.load())
    private var roomDots: [SKShapeNode] = []
    private weak var roomTitle: SKLabelNode?
    private var openHouse: Int?
    private var pendingBloom: Int?

    // street touch: a finger that moves becomes a pan; otherwise it is a tap
    private var panTouch: UITouch?
    private var panStart = CGPoint.zero
    private var camStart = CGFloat(0)
    private var velocity: CGFloat = 0
    private var moved = false
    /// Finger position (view points) at the previous move: velocity comes from it, not from UITouch.previousLocation,
    /// so a gesture rebased by a live resize never measures a speed across two different window layouts.
    private var panLast = CGPoint.zero

    override var ambience: AmbientLoop? { .birdsong }     // outdoor village, very quiet

    // MARK: VoiceOver
    private var centredHouse: Int {
        guard !houses.isEmpty else { return 0 }
        return houses.indices.min { abs(houses[$0].node.position.x - cam.position.x) < abs(houses[$1].node.position.x - cam.position.x) }!
    }
    override var accessibilitySummary: String {
        if let l = currentLetter {
            let words = Self.letters.first { $0.letter == l }?.things.map(\.word).joined(separator: ", ") ?? ""
            return "Inside the \(String(l).uppercased()) house: \(words)."
        }
        return "Alphabet Village street. The \(String(Self.letters[centredHouse].letter).uppercased()) house is in front of you. Mode: \(guided ? "Sounds" : "Explore")."
    }
    override var accessibilityActionNames: [String] {
        room != nil ? ["Say the words again", "Leave the house"] : ["Next house", "Previous house", "Open this house", guided ? "Switch to Explore" : "Switch to Sounds"]
    }
    override func performAccessibilityAction(_ name: String) {
        switch name {
        case "Next house", "Previous house":
            let i = max(0, min(houses.count - 1, centredHouse + (name == "Next house" ? 1 : -1)))
            velocity = 0; cam.run(.moveTo(x: houses[i].node.position.x, duration: CalmMotion.enabled ? 0 : 0.35))
            Phonics.shared.say("The \(String(Self.letters[i].letter).uppercased()) house")
        case "Open this house": openRoom(houses[centredHouse])
        case "Leave the house": closeRoom()
        case "Say the words again":
            if let l = currentLetter, let L = Self.letters.first(where: { $0.letter == l }) {
                Phonics.shared.speak(AlphabetLoop.roomGreeting(letter: l, words: L.things.map(\.word), mode: mode, firstVisit: true))
            }
        default: toggleMode()
        }
    }

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        backgroundColor = UIColor(red: 0.86, green: 0.94, blue: 1.0, alpha: 1)
        physicsWorld.gravity = CGVector(dx: 0, dy: -6)
        if !built, size.width > 10 { build(); built = true; markLaidOut() }
    }

    override func didChangeSize(_ oldSize: CGSize) {
        // Keep the open room, quest and camera position; the village camera re-fits the laid-out area.
        if built { refitForWindowChange(); relayoutStreetLine(); layoutControls() }
        if built { rebasePanForResize() }
    }

    /// Window size the open room was built for (rooms are built in screen points when opened).
    private var roomBuiltSize: CGSize = .zero
    private var backdrop: SKSpriteNode?

    /// Child controls in SCREEN space: inside the safe area, clear of the back button, and at full size through any
    /// camera refit (cam children render at 1/cam.scale, so positions and scales are multiplied back by it).
    private func layoutControls() {
        let W = size.width, H = size.height, k = cam.xScale
        let L = VillageControlsLayout.compute(width: W, height: H,
                                              insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        modeButton.setScale(k); modeButton.position = CGPoint(x: L.mode.x * k, y: L.mode.y * k)
        hud.setScale(k); hud.position = CGPoint(x: L.hud.x * k, y: L.hud.y * k)
        if let bg = backdrop, let tex = bg.texture {
            // the street ground (world y = groundY, camera at y 0) appears at groundY / k on screen
            let fit = VillageControlsLayout.backdropFit(width: W, height: H, groundScreenY: groundY / k, textureSize: tex.size())
            bg.setScale(fit.scale * k); bg.position = CGPoint(x: 0, y: fit.centreY * k)
        }
        if let r = room {
            // the open room keeps its content and physics; it is fitted to the new window as a whole
            let fit = roomBuiltSize.width > 0 ? min(W / roomBuiltSize.width, H / roomBuiltSize.height) : 1
            r.setScale(k * fit)
            if let ex = roomExit { ex.setScale(L.exitScale / fit); ex.position = CGPoint(x: L.exit.x / fit, y: L.exit.y / fit) }
        }
    }

    /// Street line for the CURRENT window and safe area, recomputed from scratch after every live resize / rotation: the build
    /// line seen through the refitted camera, lowered only where a door would reach the top bar, never onto the mode button.
    /// It depends only on the build size, the camera scale and the current window (no drift, no oscillation). Houses keep
    /// their size, door, hinge and letter; only their common line moves (each house's real parent node).
    private func relayoutStreetLine() {
        let k = cam.xScale
        guard designSize.height > 1, k > 0 else { return }
        let ins = VillageControlsLayout.Insets(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing)
        let line = VillageControlsLayout.streetGroundY(width: size.width, height: size.height, insets: ins, houseWidth: houseW / k,
                                                      usual: -designSize.height * VillageControlsLayout.groundFraction / k)
        groundY = line * k
        for h in houses { h.door.parent?.position.y = groundY }
    }

    /// The house whose door artwork is visible under the touch: the door's live frame in its own parent's space, so camera
    /// scroll / scale and door animations are respected. nil when no door is visible there.
    private func visibleDoorHouse(under touch: UITouch) -> House? {
        houses.first { h in
            guard let parent = h.door.parent, !h.door.isHidden, h.door.alpha > 0.01, parent.alpha > 0.01 else { return false }
            return h.door.contains(touch.location(in: parent))
        }
    }

    /// A live resize (rotation, Stage Manager, Duo fold) changes the camera scale and the view coordinates under a finger.
    /// Momentum from before the resize is dropped; a finger still down is re-anchored where it is now, at the camera's
    /// current position, so the street neither jumps nor drifts, and that gesture can no longer end as a tap.
    private func rebasePanForResize() {
        velocity = 0
        guard let p = panTouch else { return }
        panStart = p.location(in: view); panLast = panStart; camStart = cam.position.x; moved = true
    }

    // MARK: Build

    private func build() {
        let W = size.width, H = size.height
        houseW = min(W * 0.56, 340)
        spacing = houseW * 1.18
        // door tops stay clear of the back button and stars (short landscape windows); every other window unchanged
        groundY = VillageControlsLayout.streetGroundY(width: W, height: H,
                                                      insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing),
                                                      houseWidth: houseW)
        camera = cam
        addChild(cam)
        addChild(street)

        if let bg = ArtLoader.texture("village_bg") {
            let n = SKSpriteNode(texture: bg); n.size = bg.size(); n.zPosition = -100
            cam.addChild(n); backdrop = n            // fitted (cover + ground-locked) in layoutControls()
        } else {
            let sky = SKSpriteNode(texture: Self.gradient([UIColor(red: 0.74, green: 0.88, blue: 1, alpha: 1), UIColor(red: 1, green: 0.96, blue: 0.9, alpha: 1)], size: CGSize(width: 8, height: 256)))
            sky.size = CGSize(width: W * 1.2, height: H * 1.2); sky.zPosition = -100
            cam.addChild(sky)
        }
        // Drawn clouds, hills and road are development stand-ins only: the supplied backdrop paints them.
        if backdrop == nil {
            for i in 0..<5 {
                let c = SKSpriteNode.glow(color: .white, radius: W * CGFloat.random(in: 0.12...0.2))
                c.blendMode = .alpha; c.alpha = 0.85; c.yScale = 0.45
                c.position = CGPoint(x: -W / 2 + CGFloat(i) * W * 0.3, y: H * CGFloat.random(in: 0.18...0.36))
                c.zPosition = -90; c.name = "cloud"
                cam.addChild(c)
            }
            let hills = SKShapeNode(path: Self.hillsPath(width: CGFloat(Self.letters.count + 4) * spacing, height: H * 0.18))
            hills.fillColor = UIColor(red: 0.72, green: 0.90, blue: 0.74, alpha: 1); hills.strokeColor = .clear
            hills.position = CGPoint(x: -spacing * 2, y: groundY + houseW * 0.25); hills.zPosition = -50
            street.addChild(hills)
            let road = SKSpriteNode(color: UIColor(red: 0.98, green: 0.91, blue: 0.80, alpha: 1), size: CGSize(width: CGFloat(Self.letters.count + 6) * spacing, height: H * 0.5))
            road.anchorPoint = CGPoint(x: 0, y: 1); road.position = CGPoint(x: -spacing * 3, y: groundY); road.zPosition = -40
            street.addChild(road)
        }

        for i in 0..<Self.letters.count { houses.append(makeHouse(i)) }

        if CharacterNode.available("panda") {
            let g = CharacterNode(character: "panda", height: min(H * 0.2, 240))
            g.position = CGPoint(x: -W * 0.3, y: -H * 0.5 + H * 0.05)
            g.zPosition = 200
            cam.addChild(g); guide = g
        }
        let bShape = SKShapeNode(rectOf: CGSize(width: 140, height: 120), cornerRadius: 40)
        bShape.fillColor = .white; bShape.strokeColor = Self.ink; bShape.lineWidth = 6
        bubble.addChild(bShape)
        bubbleLetter.fontSize = 84; bubbleLetter.fontColor = Self.ink; bubbleLetter.verticalAlignmentMode = .center
        bubble.addChild(bubbleLetter)
        bubble.position = CGPoint(x: -W * 0.3 + 130, y: -H * 0.5 + H * 0.05 + min(H * 0.2, 240) + 30)
        bubble.zPosition = 210; bubble.setScale(0)
        cam.addChild(bubble)

        // Optional guided-mode switch (bottom right): explore ⇄ play with Panda
        let mb = SKShapeNode(rectOf: CGSize(width: 150, height: 70), cornerRadius: 35)
        mb.fillColor = .white; mb.strokeColor = Self.ink; mb.lineWidth = 5; mb.name = "bg"
        modeButton.addChild(mb)
        let ml = SKLabelNode(fontNamed: "AvenirNext-Heavy"); ml.fontSize = 24; ml.fontColor = Self.ink
        ml.verticalAlignmentMode = .center; ml.name = "label"
        modeButton.addChild(ml)
        modeButton.zPosition = 300
        cam.addChild(modeButton)
        updateModeButton()

        hud.zPosition = 300
        cam.addChild(hud)
        for k in 0..<5 {
            let s = SKSpriteNode(texture: FXTexture.symbol("star.fill"))
            s.size = CGSize(width: 44, height: 44); s.position = CGPoint(x: CGFloat(k - 2) * 50, y: 0)
            s.color = .white; s.colorBlendFactor = 1; s.alpha = 0.55
            hud.addChild(s); jarStars.append(s)
        }
        hud.alpha = 0
        cam.position = CGPoint(x: houses[0].node.position.x + spacing * 0.6, y: 0)
        layoutControls()
        if let l = LaunchOptions.openRoom, let i = Self.letters.firstIndex(where: { $0.letter == l }) {
            run(.wait(forDuration: 0.3)) { [weak self] in guard let self else { return }; self.openRoom(self.houses[i]) }
        } else {
            run(.sequence([.wait(forDuration: 0.8), .run { Phonics.shared.say("Welcome to Alphabet Village! Open any door!") }]))
        }
    }

    private func makeHouse(_ i: Int) -> House {
        let L = Self.letters[i]
        let n = SKNode()
        n.position = CGPoint(x: CGFloat(i) * spacing, y: groundY)
        street.addChild(n)
        let tex = ArtLoader.texture("village_house_\(i % 6)") ?? Self.houseTexture(wall: Self.houseColors[i % 6], roof: Self.roofColors[(i + 2) % 6])
        let body = SKSpriteNode(texture: tex)
        body.size = CGSize(width: houseW, height: houseW * 1.25); body.anchorPoint = CGPoint(x: 0.5, y: 0)
        n.addChild(body)
        // supplied door art ("village_door") swings on its left edge; the drawn door is the development stand-in
        let door = SKSpriteNode(texture: ArtLoader.texture("village_door") ?? Self.doorTexture())
        door.size = CGSize(width: houseW * 0.42, height: houseW * 0.5); door.anchorPoint = .zero
        door.position = CGPoint(x: -houseW * 0.21, y: houseW * 0.02); door.zPosition = 2
        n.addChild(door)
        let l = SKLabelNode(fontNamed: "AvenirNext-Heavy")
        l.text = String(L.letter).uppercased() + String(L.letter)
        l.fontSize = houseW * 0.2; l.fontColor = Self.ink; l.verticalAlignmentMode = .center
        l.position = CGPoint(x: houseW * 0.21, y: houseW * 0.26); l.zPosition = 3
        door.addChild(l)
        // a peek of the first thing in the window
        let peek = SKSpriteNode(texture: PlayObject.texture(word: L.things[0].word, art: L.things[0].art))
        peek.size = CGSize(width: houseW * 0.16, height: houseW * 0.16)
        peek.position = CGPoint(x: -houseW * 0.25, y: houseW * 0.78); peek.zPosition = 3
        peek.run(.repeatForever(.sequence([.moveBy(x: 0, y: 6, duration: 0.9), .moveBy(x: 0, y: -6, duration: 0.9)])))
        n.addChild(peek)
        if bloom.bloomed.contains(i) { addFlower(to: n, house: i, animated: false) }   // finished rooms keep their flower
        return House(index: i, node: n, body: body, door: door)
    }

    // MARK: Interiors

    private func openRoom(_ h: House) {
        let L = Self.letters[h.index]
        h.door.run(.sequence([.scaleX(to: 0.1, duration: 0.25), .wait(forDuration: 0.6), .scaleX(to: 1, duration: 0.3)]))
        Sfx.whoosh()
        let W = size.width, H = size.height
        let r = SKNode(); r.zPosition = 500
        // oversized so it still covers the whole window after a live resize scales the open room down
        let dim = SKSpriteNode(color: UIColor(red: 1, green: 0.97, blue: 0.92, alpha: 1), size: CGSize(width: 6000, height: 6000))
        dim.alpha = 0; dim.run(.fadeAlpha(to: 0.97, duration: 0.25))
        r.addChild(dim)
        let VL = VillageControlsLayout.compute(width: W, height: H,
                                               insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing))
        let panelRect = VL.panel
        if let art = ArtLoader.texture("village_interior_\(h.index % 6)") ?? ArtLoader.texture("village_interior") {
            // Aspect-fill (no stretching), cropped to the rounded room panel; floor kept at the bottom.
            let k = max(panelRect.width / art.size().width, panelRect.height / art.size().height)
            let bg = SKSpriteNode(texture: art)
            bg.size = CGSize(width: art.size().width * k, height: art.size().height * k)
            bg.anchorPoint = CGPoint(x: 0.5, y: 0)
            bg.position = CGPoint(x: panelRect.midX, y: panelRect.minY)
            let crop = SKCropNode()
            let mask = SKShapeNode(rect: panelRect, cornerRadius: 40); mask.fillColor = .white; mask.strokeColor = .clear
            crop.maskNode = mask
            crop.addChild(bg)
            r.addChild(crop)
        } else {
            let panel = SKShapeNode(rect: panelRect, cornerRadius: 40)
            panel.fillColor = Self.houseColors[h.index % 6]; panel.strokeColor = .white; panel.lineWidth = 10
            r.addChild(panel)
            let floor = SKShapeNode(rect: CGRect(x: panelRect.minX, y: panelRect.minY, width: panelRect.width, height: panelRect.height * 0.22), cornerRadius: 40)
            floor.fillColor = UIColor(red: 0.98, green: 0.9, blue: 0.78, alpha: 1); floor.strokeColor = .clear
            r.addChild(floor)
        }
        let title = SKLabelNode(fontNamed: "AvenirNext-Heavy")
        title.text = String(L.letter).uppercased() + " " + String(L.letter)
        title.fontSize = 76; title.fontColor = Self.ink; title.verticalAlignmentMode = .center
        title.position = VL.roomTitle; title.setScale(VL.roomTitleScale)
        r.addChild(title); roomTitle = title
        // one dot per thing in the room, under the letter: each discovery fills one
        bloom.open(words: L.things.map(\.word)); openHouse = h.index; roomDots = []
        let dotR = 9 * VL.roomTitleScale, gap = 26 * VL.roomTitleScale
        for k in L.things.indices {
            let d = SKShapeNode(circleOfRadius: dotR); d.fillColor = UIColor.white.withAlphaComponent(0.8); d.strokeColor = Self.ink.withAlphaComponent(0.4); d.lineWidth = 2
            d.position = CGPoint(x: VL.roomTitle.x + (CGFloat(k) - CGFloat(L.things.count - 1) / 2) * gap, y: VL.roomTitle.y - 52 * VL.roomTitleScale)
            r.addChild(d); roomDots.append(d)
        }
        // exit (back to the street)
        let ex = SKNode()
        let disc = SKShapeNode(circleOfRadius: 42); disc.fillColor = .white; disc.strokeColor = Self.ink; disc.lineWidth = 6
        ex.addChild(disc)
        let ic = SKSpriteNode(texture: FXTexture.symbol("door.left.hand.open")); ic.size = CGSize(width: 44, height: 44); ic.color = Self.ink; ic.colorBlendFactor = 1
        ex.addChild(ic)
        ex.position = VL.exit; ex.setScale(VL.exitScale)
        r.addChild(ex)
        roomExit = ex

        // Physics floor on the rug (≈12% above the panel bottom), so things rest on the room's floor art.
        let play = CGRect(x: panelRect.minX + 12, y: panelRect.minY + panelRect.height * 0.12,
                          width: panelRect.width - 24, height: panelRect.height * 0.88 - 12)
        let pg = Playground(area: play)
        pg.letter = L.letter
        pg.speaksWords = false                // speech comes from AlphabetLoop (mode-aware, true first sounds)
        pg.delegate = self
        r.addChild(pg)
        let sz = VL.objectSize                // big, toddler-sized objects, capped by the room height
        for (k, th) in L.things.enumerated() {
            let fx = (CGFloat(k) + 0.5) / CGFloat(L.things.count)
            let p = CGPoint(x: panelRect.minX + panelRect.width * fx, y: panelRect.midY + (LaunchOptions.uiTestLayout ? 0 : CGFloat.random(in: -40...60)))
            let o = PlayObject(word: th.word, art: th.art, behaviour: th.behaviour, size: sz)
            r.run(.wait(forDuration: 0.25 + Double(k) * 0.15)) { pg.add(o, at: p) }
        }
        r.setScale(cam.xScale)                     // built in screen points; shown at screen size under a refitted camera
        cam.addChild(r)
        room = r; roomPlay = pg; roomBuiltSize = size
        let first = !visitedRooms.contains(h.index); visitedRooms.insert(h.index)
        Phonics.shared.speak(AlphabetLoop.roomGreeting(letter: L.letter, words: L.things.map(\.word), mode: mode, firstVisit: first))
        guide?.noteAttention()
        if guided, target == h.index { found(h) }
    }

    private func closeRoom() {
        guard let r = room else { return }
        Sfx.whoosh(); Phonics.shared.stop()
        roomPlay?.cancelAllTouches()
        room = nil; roomPlay = nil; roomTouches = [:]; lastSpoken = [:]; roomDots = []; openHouse = nil
        if let i = pendingBloom, let h = houses.first(where: { $0.index == i }) {   // back on the street, the house blooms
            pendingBloom = nil; run(.wait(forDuration: 0.3)) { [weak self] in self?.addFlower(to: h.node, house: i, animated: true) }
        }
        r.run(.sequence([.fadeOut(withDuration: 0.2), .removeFromParent()]))
        if guided, target == nil { run(.sequence([.wait(forDuration: 0.8), .run { [weak self] in self?.newQuest() }])) }
    }

    /// Explore: the object's name. Sounds: its true first sound (or the letter name), then the name.
    /// Every object also answers in its own way (voice, movement, a playful line).
    func playgroundTapped(_ o: PlayObject) {
        guide?.noteAttention()
        guard let room = currentLetter else { return }
        let rx = AlphabetLoop.reaction(for: o.word)
        var parts = AlphabetLoop.speech(for: o.word, letter: room, mode: mode)
        if mode == .explore, let line = rx.line, Int.random(in: 0..<2) == 0 { parts.append(.word(line)) }
        let id = ObjectIdentifier(o)
        if AlphabetLoop.shouldSpeak(now: t, lastSpoken: lastSpoken[id]) { Phonics.shared.speak(parts); lastSpoken[id] = t }
        if let v = rx.voice { Self.play(voice: v) }
        roomPlay?.react(o, rx.motion)
        discovered(o)
    }

    // MARK: Phase 2 (ChatGPT flagship review): discoveries change the village

    /// A first tap on a thing discovers it: its dot fills gold; the last discovery completes the room.
    private func discovered(_ o: PlayObject) {
        guard let house = openHouse else { return }
        switch bloom.discover(o.word, house: house) {
        case .again: return
        case .new(let found, _): fillDot(found - 1)
        case .roomComplete:
            fillDot(roomDots.count - 1); VillageBloom.save(bloom.bloomed); pendingBloom = house
            roomWow()
        }
    }

    private func fillDot(_ k: Int) {
        guard roomDots.indices.contains(k) else { return }
        let d = roomDots[k]; d.fillColor = PlayArt.gold
        if !CalmMotion.enabled { d.run(.sequence([.scale(to: 1.5, duration: 0.12), .scale(to: 1, duration: 0.15)])) }
    }

    /// The room's wow: the letter grows to about a fifth of the screen, every thing in the room hops together, and a
    /// celebration follows once the words have been said. On the street the house will bloom.
    private func roomWow() {
        guard let title = roomTitle else { return }
        let k = size.width * VillageBloom.letterShare / max(1, title.frame.width) * title.xScale
        if !CalmMotion.enabled {
            title.run(.sequence([.scale(to: k, duration: 0.35), .scale(to: k * 0.92, duration: 0.15), .scale(to: k, duration: 0.15)]))
            for (j, o) in (roomPlay?.objects ?? []).enumerated() { o.run(.wait(forDuration: Double(j) * 0.08)) { [weak self] in self?.roomPlay?.react(o, .hop) } }
        } else { title.setScale(k) }
        run(.wait(forDuration: 1.4)) { [weak self] in       // after the words, never over them
            guard self?.room != nil else { return }
            Sfx.tada(); if let self { Burst.emit(.stars, at: title.position, in: title.parent ?? self, count: 18) }
        }
    }

    /// A flower beside a house (approved flower art, about a third of the house width).
    private func addFlower(to n: SKNode, house i: Int, animated: Bool) {
        guard n.childNode(withName: "bloom") == nil else { return }
        let side = houseW * CGFloat(VillageBloom.flowerShare)
        // approved flower art only (no emoji stand-in in this scene): if it were ever missing, no flower is drawn
        guard let tex = ArtLoader.texture(VillageBloom.flower(for: i)) else { return }
        let f = SKSpriteNode(texture: tex), ts = tex.size(); f.name = "bloom"
        f.size = CGSize(width: side * ts.width / max(1, ts.height), height: side)
        f.anchorPoint = CGPoint(x: 0.5, y: 0); f.position = CGPoint(x: houseW * 0.62, y: 0); f.zPosition = 4; n.addChild(f)
        guard animated, !CalmMotion.enabled else { return }
        f.yScale = 0.05; f.run(.sequence([.scaleY(to: 1.1, duration: 0.45), .scaleY(to: 1, duration: 0.15)]))
        Burst.emit(.sparkles, at: CGPoint(x: n.position.x + houseW * 0.62, y: n.position.y + side * 0.6), in: street, count: 10)
    }

    private var currentLetter: Character? { roomPlay?.letter }
    private var visitedRooms: Set<Int> = []
    private var lastSpoken: [ObjectIdentifier: TimeInterval] = [:]
    private var mode: AlphabetLoop.Mode { guided ? .sounds : .explore }

    private static func play(voice: String) {
        let map: [String: AnimalVoice] = Dictionary(uniqueKeysWithValues: AnimalVoice.allCases.map { ("\($0)", $0) })
        if let v = map[voice] { SoundEngine.shared.play(.voice(v), volume: 0.8) } else if voice == "squeak" { Sfx.squeak() }
    }

    func playgroundFed(_ food: PlayObject, to eater: PlayObject) {
        if let line = PlayRules.feedLine(eater: eater.word, food: food.word, count: feedCount, now: t, lastSpoken: lastFeedLine) {
            Phonics.shared.say(line); lastFeedLine = t
        }
        feedCount += 1
    }
    private var feedCount = 0
    private var lastFeedLine: TimeInterval?
    func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {}
    func playgroundRemoved(_ o: PlayObject, from target: PlayTarget) {}
    func playgroundHatched(_ o: PlayObject) { Phonics.shared.say("A baby chick!") }

    // MARK: Guided mode (optional)

    private func updateModeButton() {
        // The button names the mode you can switch TO.
        (modeButton.childNode(withName: "label") as? SKLabelNode)?.text = guided ? "Explore" : "Sounds"
        (modeButton.childNode(withName: "bg") as? SKShapeNode)?.fillColor = guided ? UIColor(red: 1, green: 0.96, blue: 0.78, alpha: 1) : .white
    }

    private func toggleMode() {
        guided.toggle()
        updateModeButton(); Sfx.click()
        if guided {
            hud.run(.fadeIn(withDuration: 0.3))
            Phonics.shared.say("Let's listen to letter sounds with Panda!")
            run(.sequence([.wait(forDuration: 1.2), .run { [weak self] in self?.newQuest() }]))
        } else {
            hud.run(.fadeOut(withDuration: 0.3)); bubble.run(.scale(to: 0, duration: 0.2)); target = nil
            Phonics.shared.say("Explore anywhere!")
        }
    }

    private func newQuest() {
        guard guided, room == nil else { return }
        let centre = Int((cam.position.x / spacing).rounded())
        let options = (max(0, centre - 3)...min(Self.letters.count - 1, centre + 3)).filter { $0 != target }
        target = options.randomElement() ?? 0
        guard let ti = target else { return }
        let L = Self.letters[ti]
        bubbleLetter.text = String(L.letter).uppercased()
        bubble.removeAllActions()
        bubble.run(.sequence([.scale(to: 1.15, duration: 0.2), .scale(to: 1, duration: 0.12)]))
        guide?.react(.wave, hold: 1.4)
        Phonics.shared.say("Can you find the \(String(L.letter).uppercased()) house?")
        Phonics.shared.sound(L.letter, interrupt: false)
        lastHint = t
    }

    private func found(_ h: House) {
        target = nil
        if !CalmMotion.enabled { h.node.run(.sequence([.scale(to: 1.05, duration: 0.15), .scale(to: 1, duration: 0.2)])) }   // the found house swells 5%
        bubble.run(.scale(to: 0, duration: 0.2))
        Sfx.tada(); guide?.react(.laugh, hold: 1.6)
        let star = SKSpriteNode(texture: FXTexture.symbol("star.fill"))
        star.color = Burst.pastel[0]; star.colorBlendFactor = 1; star.size = CGSize(width: 70, height: 70)
        star.position = CGPoint(x: 0, y: 0); star.zPosition = 900
        cam.addChild(star)
        let slot = jarStars[min(stars, jarStars.count - 1)]
        star.run(.sequence([.group([.move(to: CGPoint(x: hud.position.x + slot.position.x, y: hud.position.y), duration: 0.8),
                                    .rotate(byAngle: .pi * 2, duration: 0.8), .scale(to: 0.63, duration: 0.8)]), .removeFromParent()])) { [weak self] in
            guard let self else { return }
            slot.color = Burst.pastel[0]; slot.alpha = 1
            Sfx.chime(76 + self.stars * 2)
            self.stars += 1
            if self.stars >= 5 {
                self.stars = 0
                Phonics.shared.say("Hooray! You found five letters!")
                for k in 0..<6 { self.run(.wait(forDuration: Double(k) * 0.25)) { Burst.emit(.stars, at: CGPoint(x: .random(in: -150...150), y: .random(in: 0...250)), in: self.cam, count: 20) } }
                self.run(.wait(forDuration: 2)) { for s in self.jarStars { s.color = .white; s.alpha = 0.55 } }
            }
        }
    }

    // MARK: Frame

    override func tick(_ dt: TimeInterval) {
        if playsSinceLine >= 12, CACurrentMediaTime() - lastPlayAt > 2.5 { playsSinceLine = 0; RouteAudio.shared.react() }   // a run of play, then quiet
        guard built, !houses.isEmpty else { return }
        roomPlay?.update(dt)
        if CalmMotion.enabled { velocity = 0 }          // Reduce Motion: the street stops where the finger lets go
        if room == nil, panTouch == nil, abs(velocity) > 1 { cam.position.x -= velocity * CGFloat(dt); velocity *= 0.92 }
        cam.position.x = max(houses.first!.node.position.x, min(houses.last!.node.position.x, cam.position.x))
        for h in houses {
            let k = t - h.wiggleAt
            h.node.zRotation = k < 0.6 ? CGFloat(sin(k * 40) * exp(-k * 5)) * (CalmMotion.enabled ? 0.015 : 0.05) : 0
            let isTarget = guided && target == h.index && t - lastHint > 8
            h.body.color = .white
            h.body.colorBlendFactor = isTarget ? CGFloat(0.25 + 0.25 * sin(t * 5)) : 0
        }
        for c in cam.children where c.name == "cloud" {
            c.position.x -= CGFloat(dt) * 12
            if c.position.x < -size.width * 0.8 { c.position.x = size.width * 0.8 }
        }
        guide?.update(dt)
    }

    // MARK: Touch

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        playsSinceLine += touches.count; lastPlayAt = CACurrentMediaTime()
        for touch in touches {
            if let r = room, let pg = roomPlay {
                // hit radius measured on screen (50 pt) whatever the room / camera scale
                // ex.xScale already compensates the room's fit scale, so this is a constant radius on screen
                if let ex = roomExit, hypot(touch.location(in: r).x - ex.position.x, touch.location(in: r).y - ex.position.y)
                    < VillageControlsLayout.exitHitRadius * ex.xScale { closeRoom(); return }
                roomTouches[touch] = pg.touchBegan(touch, at: touch.location(in: pg))
                continue
            }
            let cp = touch.location(in: cam), k = cam.xScale
            let p = CGPoint(x: cp.x / k, y: cp.y / k), m = CGPoint(x: modeButton.position.x / k, y: modeButton.position.y / k)
            let inCircle = hypot(p.x - m.x, p.y - m.y) < VillageControlsLayout.modeHitRadius
            let door = inCircle ? visibleDoorHouse(under: touch) : nil
            if VillageControlsLayout.modeTakesTouch(p, modeCentre: m, onVisibleDoor: door != nil) { toggleMode(); continue }
            guard panTouch == nil else { continue }
            panTouch = touch; panStart = touch.location(in: view); camStart = cam.position.x; velocity = 0; moved = false
            panLast = panStart
            haloDoorHouse = door
        }
    }

    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let pg = roomPlay {
            for touch in touches where roomTouches[touch] == true { pg.touchMoved(touch, at: touch.location(in: pg)) }
            return
        }
        guard let p = panTouch, touches.contains(p) else { return }
        let now = p.location(in: view), k = cam.xScale
        if abs(now.x - panStart.x) > 14 { moved = true }
        // view points are scene screen points (.resizeFill); the camera shows k world points per screen point
        if moved { cam.position.x = camStart - (now.x - panStart.x) * k; velocity = (now.x - panLast.x) * k / max(CGFloat(dt), 1.0 / 120) }
        panLast = now
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        if let pg = roomPlay {
            for touch in touches { if roomTouches[touch] == true { pg.touchEnded(touch, at: touch.location(in: pg)) }; roomTouches[touch] = nil }
            return
        }
        guard let p = panTouch, touches.contains(p) else { return }
        panTouch = nil
        let haloDoor = haloDoorHouse; haloDoorHouse = nil
        guard !moved else { return }
        if let g = guide, g.contains(scenePoint: p.location(in: self), in: self) { g.poke(); return }
        if let h = haloDoor { openRoom(h); return }          // a tap on a door inside the mode button's touch circle opens that house
        let local = p.location(in: street)
        if let h = houses.first(where: { abs($0.node.position.x - local.x) < houseW * 0.55 && local.y > groundY - 20 && local.y < groundY + houseW * 1.3 }) {
            openRoom(h)
        } else {
            Burst.emit(.sparkles, at: p.location(in: cam), in: cam, count: 6)
        }
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        panTouch = nil; haloDoorHouse = nil; velocity = 0        // a system cancel leaves no momentum
        for touch in touches { roomPlay?.touchCancelled(touch); roomTouches[touch] = nil }
    }

    // MARK: Interim procedural textures (replaced by supplied "village_house_N" artwork)

    static func gradient(_ colors: [UIColor], size: CGSize) -> SKTexture {
        let img = UIGraphicsImageRenderer(size: size).image { ctx in
            let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: colors.map(\.cgColor) as CFArray, locations: nil)!
            ctx.cgContext.drawLinearGradient(g, start: CGPoint(x: 0, y: size.height), end: .zero, options: [])
        }
        return SKTexture(image: img)
    }

    static func hillsPath(width: CGFloat, height: CGFloat) -> CGPath {
        let p = CGMutablePath()
        p.move(to: .zero)
        var x: CGFloat = 0
        while x < width {
            p.addQuadCurve(to: CGPoint(x: x + 300, y: 0), control: CGPoint(x: x + 150, y: height * CGFloat.random(in: 0.7...1.3)))
            x += 300
        }
        p.addLine(to: CGPoint(x: x, y: -10)); p.addLine(to: CGPoint(x: 0, y: -10)); p.closeSubpath()
        return p
    }

    static func houseTexture(wall: UIColor, roof: UIColor) -> SKTexture {
        let s = CGSize(width: 400, height: 500)
        let img = UIGraphicsImageRenderer(size: s).image { ctx in
            let c = ctx.cgContext
            // soft wall with rounded corners and a gentle vertical shade
            let wallRect = CGRect(x: 40, y: 200, width: 320, height: 290)
            c.saveGState()
            c.addPath(UIBezierPath(roundedRect: wallRect, cornerRadius: 36).cgPath); c.clip()
            let g = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [UIColor.white.cgColor, wall.cgColor] as CFArray, locations: [0, 0.6])!
            c.drawLinearGradient(g, start: CGPoint(x: 0, y: 200), end: CGPoint(x: 0, y: 490), options: [])
            c.restoreGState()
            // roof
            let roofPath = UIBezierPath()
            roofPath.move(to: CGPoint(x: 10, y: 225)); roofPath.addQuadCurve(to: CGPoint(x: 200, y: 30), controlPoint: CGPoint(x: 80, y: 90))
            roofPath.addQuadCurve(to: CGPoint(x: 390, y: 225), controlPoint: CGPoint(x: 320, y: 90))
            roofPath.addQuadCurve(to: CGPoint(x: 10, y: 225), controlPoint: CGPoint(x: 200, y: 250))
            c.setShadow(offset: CGSize(width: 0, height: 6), blur: 10, color: UIColor(white: 0.4, alpha: 0.25).cgColor)
            roof.setFill(); roofPath.fill()
            c.setShadow(offset: .zero, blur: 0)
            UIColor.white.withAlphaComponent(0.35).setFill()
            UIBezierPath(ovalIn: CGRect(x: 120, y: 80, width: 90, height: 40)).fill()
            // windows with warm light
            for x in [70.0, 270.0] {
                let r = CGRect(x: x, y: 260, width: 60, height: 70)
                UIColor(red: 1, green: 0.93, blue: 0.7, alpha: 1).setFill()
                UIBezierPath(roundedRect: r, cornerRadius: 18).fill()
                UIColor.white.setStroke()
                let fr = UIBezierPath(roundedRect: r, cornerRadius: 18); fr.lineWidth = 7; fr.stroke()
            }
            // flower boxes
            for x in [64.0, 264.0] {
                UIColor(red: 0.6, green: 0.84, blue: 0.66, alpha: 1).setFill()
                UIBezierPath(roundedRect: CGRect(x: x, y: 335, width: 72, height: 16), cornerRadius: 8).fill()
                for k in 0..<3 {
                    UIColor(red: 1, green: 0.75, blue: 0.85, alpha: 1).setFill()
                    UIBezierPath(ovalIn: CGRect(x: x + 8 + Double(k) * 22, y: 324, width: 16, height: 16)).fill()
                }
            }
        }
        return SKTexture(image: img)
    }

    static func doorTexture() -> SKTexture {
        let s = CGSize(width: 170, height: 200)
        let img = UIGraphicsImageRenderer(size: s).image { ctx in
            let r = CGRect(origin: .zero, size: s).insetBy(dx: 6, dy: 0)
            let p = UIBezierPath(roundedRect: r, byRoundingCorners: [.topLeft, .topRight], cornerRadii: CGSize(width: 80, height: 80))
            UIColor(red: 1, green: 0.98, blue: 0.94, alpha: 1).setFill(); p.fill()
            UIColor(red: 0.85, green: 0.78, blue: 0.95, alpha: 1).setStroke(); p.lineWidth = 10; p.stroke()
            UIColor(red: 1, green: 0.82, blue: 0.45, alpha: 1).setFill()
            UIBezierPath(ovalIn: CGRect(x: 130, y: 110, width: 18, height: 18)).fill()
        }
        return SKTexture(image: img)
    }
}
