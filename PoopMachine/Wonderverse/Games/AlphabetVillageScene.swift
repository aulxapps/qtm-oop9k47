import SpriteKit
import UIKit

/// LEARN · Magical Alphabet Village
/// A street of 26 letter houses. Explore freely (every door opens to its word, with phonics),
/// or follow Panda's quest: "Can you find the house for B? B says buh!" — five stars fill the jar,
/// then a village-wide celebration and a new round. Houses near the camera are chosen so toddlers
/// are never sent on long hunts.
final class AlphabetVillageScene: WonderScene {
    struct Word { let letter: String; let word: String; let art: String; let sound: String }

    static let words: [Word] = [
        .init(letter: "A", word: "Apple", art: "🍎", sound: "ah"), .init(letter: "B", word: "Banana", art: "🍌", sound: "buh"),
        .init(letter: "C", word: "Cat", art: "🐱", sound: "kuh"), .init(letter: "D", word: "Dog", art: "🐶", sound: "duh"),
        .init(letter: "E", word: "Elephant", art: "🐘", sound: "eh"), .init(letter: "F", word: "Frog", art: "🐸", sound: "fff"),
        .init(letter: "G", word: "Grapes", art: "🍇", sound: "guh"), .init(letter: "H", word: "Horse", art: "🐴", sound: "huh"),
        .init(letter: "I", word: "Insect", art: "🐞", sound: "ih"), .init(letter: "J", word: "Jellyfish", art: "🪼", sound: "juh"),
        .init(letter: "K", word: "Kiwi", art: "🥝", sound: "kuh"), .init(letter: "L", word: "Lion", art: "🦁", sound: "lll"),
        .init(letter: "M", word: "Monkey", art: "🐵", sound: "mmm"), .init(letter: "N", word: "Nest", art: "🪺", sound: "nnn"),
        .init(letter: "O", word: "Octopus", art: "🐙", sound: "oh"), .init(letter: "P", word: "Pig", art: "🐷", sound: "puh"),
        .init(letter: "Q", word: "Queen", art: "👑", sound: "kwuh"), .init(letter: "R", word: "Rabbit", art: "🐰", sound: "rrr"),
        .init(letter: "S", word: "Snail", art: "🐌", sound: "sss"), .init(letter: "T", word: "Turtle", art: "🐢", sound: "tuh"),
        .init(letter: "U", word: "Umbrella", art: "☂️", sound: "uh"), .init(letter: "V", word: "Violin", art: "🎻", sound: "vvv"),
        .init(letter: "W", word: "Whale", art: "🐳", sound: "wuh"), .init(letter: "X", word: "Fox", art: "🦊", sound: "ks"),
        .init(letter: "Y", word: "Yo-yo", art: "🪀", sound: "yuh"), .init(letter: "Z", word: "Zebra", art: "🦓", sound: "zzz"),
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

    private final class House {
        let index: Int
        let node = SKNode()
        let body: SKSpriteNode
        let door: SKSpriteNode
        let letter: SKLabelNode
        let prize: SKSpriteNode
        var openUntil: TimeInterval = 0
        var wiggleAt: TimeInterval = -9
        init(index: Int, body: SKSpriteNode, door: SKSpriteNode, letter: SKLabelNode, prize: SKSpriteNode) {
            self.index = index; self.body = body; self.door = door; self.letter = letter; self.prize = prize
        }
    }

    private let cam = SKCameraNode()
    private let street = SKNode()
    private var houses: [House] = []
    private var guide: CharacterNode?
    private let hud = SKNode()
    private let bubble = SKNode()
    private let bubbleLetter = SKLabelNode(fontNamed: "AvenirNext-Heavy")
    private var jarStars: [SKSpriteNode] = []
    private var spacing: CGFloat = 300
    private var houseW: CGFloat = 220
    private var groundY: CGFloat = 0
    private var target: Int?
    private var stars = 0
    private var built = false
    private var lastHint: TimeInterval = 0

    // touch: a finger that moves becomes a pan; otherwise it is a tap
    private var panTouch: UITouch?
    private var panStart = CGPoint.zero
    private var camStart = CGFloat(0)
    private var velocity: CGFloat = 0
    private var moved = false

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        backgroundColor = UIColor(red: 0.86, green: 0.94, blue: 1.0, alpha: 1)
        if !built { build(); built = true }
    }

    override func didChangeSize(_ oldSize: CGSize) { if built { removeAllChildren(); houses = []; jarStars = []; build() } }

    // MARK: Build

    private func build() {
        let W = size.width, H = size.height
        guard W > 10 else { return }
        houseW = min(W * 0.56, 340)
        spacing = houseW * 1.18
        groundY = -H * 0.18
        camera = cam
        addChild(cam)
        addChild(street)

        // Sky, far hills and clouds (parallax children of the camera so they never run out)
        let sky = SKSpriteNode(texture: Self.gradient([UIColor(red: 0.74, green: 0.88, blue: 1, alpha: 1), UIColor(red: 1, green: 0.96, blue: 0.9, alpha: 1)], size: CGSize(width: 8, height: 256)))
        sky.size = CGSize(width: W * 1.2, height: H * 1.2); sky.zPosition = -100
        cam.addChild(sky)
        for i in 0..<5 {
            let c = SKSpriteNode.glow(color: .white, radius: W * CGFloat.random(in: 0.12...0.2))
            c.blendMode = .alpha; c.alpha = 0.85
            c.yScale = 0.45
            c.position = CGPoint(x: -W / 2 + CGFloat(i) * W * 0.3, y: H * CGFloat.random(in: 0.18...0.36))
            c.zPosition = -90; c.name = "cloud"
            cam.addChild(c)
        }
        let hills = SKShapeNode(path: Self.hillsPath(width: CGFloat(Self.words.count + 4) * spacing, height: H * 0.18))
        hills.fillColor = UIColor(red: 0.72, green: 0.90, blue: 0.74, alpha: 1); hills.strokeColor = .clear
        hills.position = CGPoint(x: -spacing * 2, y: groundY + houseW * 0.25); hills.zPosition = -50
        street.addChild(hills)
        let road = SKSpriteNode(color: UIColor(red: 0.98, green: 0.91, blue: 0.80, alpha: 1),
                                size: CGSize(width: CGFloat(Self.words.count + 6) * spacing, height: H * 0.5))
        road.anchorPoint = CGPoint(x: 0, y: 1)
        road.position = CGPoint(x: -spacing * 3, y: groundY); road.zPosition = -40
        street.addChild(road)
        let path = SKSpriteNode(color: UIColor(red: 0.93, green: 0.84, blue: 0.72, alpha: 1),
                                size: CGSize(width: road.size.width, height: 26))
        path.anchorPoint = CGPoint(x: 0, y: 0.5); path.position = CGPoint(x: -spacing * 3, y: groundY - 40); path.zPosition = -39
        street.addChild(path)

        for (i, w) in Self.words.enumerated() { houses.append(makeHouse(i, w)) }

        // Guide character (Panda from the supplied character sheet)
        if CharacterNode.available("panda") {
            let g = CharacterNode(character: "panda", height: min(H * 0.22, 260))
            g.position = CGPoint(x: -W * 0.27, y: -H * 0.5 + H * 0.05)
            g.zPosition = 200
            cam.addChild(g)
            guide = g
        }
        // Speech bubble with the target letter
        let bShape = SKShapeNode(rectOf: CGSize(width: 150, height: 130), cornerRadius: 40)
        bShape.fillColor = .white; bShape.strokeColor = UIColor(red: 0.62, green: 0.48, blue: 0.84, alpha: 1); bShape.lineWidth = 6
        bubble.addChild(bShape)
        bubbleLetter.fontSize = 96; bubbleLetter.fontColor = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
        bubbleLetter.verticalAlignmentMode = .center
        bubble.addChild(bubbleLetter)
        bubble.position = CGPoint(x: -W * 0.27 + 150, y: -H * 0.5 + H * 0.05 + min(H * 0.22, 260) + 40)
        bubble.zPosition = 210; bubble.setScale(0)
        cam.addChild(bubble)

        // Star jar (top centre)
        hud.position = CGPoint(x: 0, y: H * 0.5 - 70); hud.zPosition = 300
        cam.addChild(hud)
        for k in 0..<5 {
            let s = SKSpriteNode(texture: FXTexture.symbol("star.fill"))
            s.size = CGSize(width: 46, height: 46)
            s.position = CGPoint(x: CGFloat(k - 2) * 52, y: 0)
            s.color = UIColor(white: 1, alpha: 1); s.colorBlendFactor = 1; s.alpha = 0.55
            hud.addChild(s); jarStars.append(s)
        }
        cam.position = CGPoint(x: houses[0].node.position.x + spacing * 0.6, y: 0)
        run(.sequence([.wait(forDuration: 1.4), .run { [weak self] in self?.newQuest() }]))
    }

    private func makeHouse(_ i: Int, _ w: Word) -> House {
        let n = SKNode()
        n.position = CGPoint(x: CGFloat(i) * spacing, y: groundY)
        street.addChild(n)
        let bodyTex: SKTexture
        if let art = ArtLoader.texture("village_house_\(i % 6)") { bodyTex = art }       // supplied artwork, when available
        else { bodyTex = Self.houseTexture(wall: Self.houseColors[i % 6], roof: Self.roofColors[(i + 2) % 6]) }
        let body = SKSpriteNode(texture: bodyTex)
        body.size = CGSize(width: houseW, height: houseW * 1.25)
        body.anchorPoint = CGPoint(x: 0.5, y: 0)
        n.addChild(body)
        let door = SKSpriteNode(texture: Self.doorTexture())
        door.size = CGSize(width: houseW * 0.42, height: houseW * 0.5)
        door.anchorPoint = CGPoint(x: 0, y: 0)          // hinged on the left
        door.position = CGPoint(x: -houseW * 0.21, y: houseW * 0.02); door.zPosition = 2
        n.addChild(door)
        let l = SKLabelNode(fontNamed: "AvenirNext-Heavy")
        l.text = w.letter; l.fontSize = houseW * 0.3
        l.fontColor = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)
        l.verticalAlignmentMode = .center
        l.position = CGPoint(x: houseW * 0.21, y: houseW * 0.26); l.zPosition = 3
        door.addChild(l)
        let prize = SKSpriteNode(texture: FXTexture.cartoon(w.art, size: 240))
        prize.size = CGSize(width: houseW * 0.55, height: houseW * 0.55)
        prize.position = CGPoint(x: 0, y: houseW * 0.25); prize.zPosition = 1; prize.setScale(0.01); prize.alpha = 0
        n.addChild(prize)
        return House(index: i, body: body, door: door, letter: l, prize: prize)
    }

    // MARK: Quest

    private func newQuest() {
        let centre = Int(((cam.position.x) / spacing).rounded())
        let options = (max(0, centre - 3)...min(Self.words.count - 1, centre + 3)).filter { $0 != target }
        target = options.randomElement() ?? 0
        guard let tIdx = target else { return }
        let w = Self.words[tIdx]
        bubbleLetter.text = w.letter
        bubble.removeAllActions()
        bubble.run(.sequence([.scale(to: 1.15, duration: 0.2), .scale(to: 1, duration: 0.12)]))
        guide?.react(.wave, hold: 1.4)
        Sfx.say("Can you find the house for \(w.letter)? \(w.letter) says \(w.sound)!")
        lastHint = t
    }

    private func openHouse(_ h: House) {
        let w = Self.words[h.index]
        guide?.noteAttention()
        let isOpen = h.openUntil > t
        h.openUntil = t + 4
        if !isOpen {
            h.door.run(.sequence([.scaleX(to: 0.12, duration: 0.25), .wait(forDuration: 3.4), .scaleX(to: 1, duration: 0.3)]))
            h.prize.removeAllActions()
            h.prize.run(.sequence([
                .group([.fadeIn(withDuration: 0.15), .scale(to: 1.15, duration: 0.3), .moveBy(x: 0, y: houseW * 0.55, duration: 0.3)]),
                .scale(to: 1, duration: 0.12),
                .repeat(.sequence([.moveBy(x: 0, y: 12, duration: 0.3), .moveBy(x: 0, y: -12, duration: 0.3)]), count: 5),
                .group([.fadeOut(withDuration: 0.25), .scale(to: 0.01, duration: 0.25), .moveBy(x: 0, y: -houseW * 0.55, duration: 0.25)]),
            ]))
            Sfx.pop()
        }
        if let tIdx = target, tIdx == h.index {
            // Correct!
            Sfx.tada()
            Sfx.say("Yes! \(w.letter) is for \(w.word)! \(w.sound), \(w.sound), \(w.word)!")
            guide?.react(.laugh, hold: 1.6)
            Burst.emit(.stars, at: CGPoint(x: h.node.position.x, y: h.node.position.y + houseW * 0.9), in: street, count: 22)
            target = nil
            bubble.run(.scale(to: 0, duration: 0.2))
            flyStar(from: h)
        } else if target != nil {
            h.wiggleAt = t
            let tw = Self.words[target!]
            Sfx.say("That's \(w.letter). \(w.letter) is for \(w.word)! Now find \(tw.letter)!")
            guide?.react(.surprised, hold: 1.0)
        } else {
            Sfx.say("\(w.letter) is for \(w.word)! \(w.sound), \(w.word)!")
        }
    }

    private func flyStar(from h: House) {
        let star = SKSpriteNode(texture: FXTexture.symbol("star.fill"))
        star.color = Burst.pastel[0]; star.colorBlendFactor = 1
        star.size = CGSize(width: 70, height: 70)
        star.position = cam.convert(CGPoint(x: h.node.position.x, y: h.node.position.y + houseW), from: street)
        star.zPosition = 400
        cam.addChild(star)
        let slot = jarStars[min(stars, jarStars.count - 1)]
        star.run(.sequence([.group([.move(to: CGPoint(x: hud.position.x + slot.position.x, y: hud.position.y), duration: 0.8),
                                    .rotate(byAngle: .pi * 2, duration: 0.8), .scale(to: 0.66, duration: 0.8)]),
                            .removeFromParent()])) { [weak self] in
            guard let self else { return }
            slot.color = Burst.pastel[0]; slot.alpha = 1
            slot.run(.sequence([.scale(to: 1.4, duration: 0.12), .scale(to: 1, duration: 0.15)]))
            Sfx.chime(76 + self.stars * 2)
            self.stars += 1
            if self.stars >= 5 { self.celebrate() }
            else { self.run(.sequence([.wait(forDuration: 2.2), .run { [weak self] in self?.newQuest() }])) }
        }
    }

    private func celebrate() {
        Sfx.say("Hooray! You are a letter superstar!")
        guide?.react(.laugh, hold: 3)
        for k in 0..<8 {
            run(.sequence([.wait(forDuration: Double(k) * 0.25), .run { [weak self] in
                guard let self else { return }
                let p = CGPoint(x: CGFloat.random(in: -self.size.width * 0.4...self.size.width * 0.4), y: CGFloat.random(in: 0...self.size.height * 0.35))
                Burst.emit(k % 2 == 0 ? .stars : .sparkles, at: p, in: self.cam, count: 24)
                Sfx.pop()
            }]))
        }
        run(.sequence([.wait(forDuration: 4), .run { [weak self] in
            guard let self else { return }
            self.stars = 0
            for s in self.jarStars { s.color = .white; s.alpha = 0.55 }
            self.newQuest()
        }]))
    }

    // MARK: Frame

    override func tick(_ dt: TimeInterval) {
        guard built, !houses.isEmpty else { return }
        if panTouch == nil, abs(velocity) > 1 {
            cam.position.x -= velocity * CGFloat(dt)
            velocity *= 0.92
        }
        let minX = houses.first!.node.position.x, maxX = houses.last!.node.position.x
        cam.position.x = max(minX, min(maxX, cam.position.x))
        for h in houses {
            let wig = t - h.wiggleAt < 0.6 ? CGFloat(sin((t - h.wiggleAt) * 40) * exp(-(t - h.wiggleAt) * 5)) * 0.06 : 0
            h.node.zRotation = wig
            // the target house glows gently after a while to help little ones
            let isTarget = target == h.index && t - lastHint > 8
            h.body.colorBlendFactor = isTarget ? CGFloat(0.25 + 0.25 * sin(t * 5)) : 0
            h.body.color = .white
        }
        for c in cam.children where c.name == "cloud" {
            c.position.x -= CGFloat(dt) * 12
            if c.position.x < -size.width * 0.8 { c.position.x = size.width * 0.8 }
        }
        guide?.update(dt)
        if target != nil, t - lastHint > 14 {
            lastHint = t - 6
            let w = Self.words[target!]
            Sfx.say("Find \(w.letter)! \(w.sound)!")
        }
    }

    // MARK: Touch

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let touch = touches.first, panTouch == nil else { return }
        panTouch = touch
        panStart = touch.location(in: self.view)
        camStart = cam.position.x
        velocity = 0
        moved = false
    }

    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let p = panTouch, touches.contains(p) else { return }
        let now = p.location(in: self.view), prev = p.previousLocation(in: self.view)
        let dx = now.x - panStart.x
        if abs(dx) > 14 { moved = true }
        if moved {
            cam.position.x = camStart - dx
            velocity = (now.x - prev.x) / max(CGFloat(dt), 1.0 / 120)
        }
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard let p = panTouch, touches.contains(p) else { return }
        panTouch = nil
        guard !moved else { return }
        let sp = p.location(in: self)
        if let g = guide, g.contains(scenePoint: sp, in: self) { g.poke(); return }
        let local = p.location(in: street)
        if let h = houses.first(where: { abs($0.node.position.x - local.x) < houseW * 0.55 && local.y > groundY - 20 && local.y < groundY + houseW * 1.3 }) {
            openHouse(h)
        } else {
            Burst.emit(.sparkles, at: p.location(in: cam), in: cam, count: 6)
        }
    }

    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { panTouch = nil }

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
