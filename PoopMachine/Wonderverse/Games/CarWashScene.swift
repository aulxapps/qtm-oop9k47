import SpriteKit
import UIKit

/// FUN · Ultimate Car Wash
/// A muddy vehicle rolls in. Pick a tool and use your finger:
///   Soap → foam where you rub · Brush → a spinning brush scrubs mud out of the foam ·
///   Water → rinse foam and mud away · Dryer → blow the drips off until it sparkles ·
///   Paint → choose a new colour, tap to add star stickers · Honk & drive away → next vehicle.
/// Every tool really changes the car's state; the car bounces on its suspension as you scrub.
final class CarWashScene: WonderScene {
    enum Tool: Int, CaseIterable { case soap, brush, water, dryer, paint
        var icon: String { ["bubbles.and.sparkles.fill", "paintbrush.pointed.fill", "drop.fill", "wind", "paintpalette.fill"][rawValue] }
        var spoken: String { ["Soap!", "Scrub scrub!", "Water!", "Dry it!", "Paint!"][rawValue] }
    }

    private final class Spot {      // one patch of mud / foam / water on the car body (car-local coords)
        let p: CGPoint
        var mud: CGFloat = 1, foam: CGFloat = 0, wet: CGFloat = 0
        let mudNode: SKSpriteNode, foamNode: SKSpriteNode, wetNode: SKSpriteNode
        init(p: CGPoint, r: CGFloat) {
            self.p = p
            mudNode = SKSpriteNode.glow(color: UIColor(red: 0.68, green: 0.52, blue: 0.38, alpha: 1), radius: r)
            mudNode.blendMode = .alpha
            foamNode = SKSpriteNode(texture: FXTexture.bubble); foamNode.size = CGSize(width: r * 1.6, height: r * 1.6)
            wetNode = SKSpriteNode.glow(color: UIColor(red: 0.7, green: 0.88, blue: 1, alpha: 1), radius: r * 0.6)
            for (n, z) in [(mudNode, 3.0), (foamNode, 5.0), (wetNode, 4.0)] { n.position = p; n.zPosition = CGFloat(z) }
        }
    }

    private let car = SKNode()
    private var body = SKSpriteNode()
    private var wheels: [SKSpriteNode] = []
    private var spots: [Spot] = []
    private var stickers: [SKSpriteNode] = []
    private var tool: Tool = .soap
    private var toolButtons: [SKNode] = []
    private var paintPots: [SKSpriteNode] = []
    private let brush = SKSpriteNode()
    private let nozzle = SKEmitterNode()
    private var fingers: [UITouch: CGPoint] = [:]
    private var bounceAt: TimeInterval = -9
    private var carW: CGFloat = 300
    private var vehicleIndex = 0
    private var state: State = .arriving
    private var lastSqueak: TimeInterval = 0
    private var guide: CharacterNode?
    private var built = false
    private var cleanAnnounced = false
    private var driveButton = SKNode()

    enum State { case arriving, washing, leaving }

    private static let bodyColors: [UIColor] = [
        UIColor(red: 0.62, green: 0.82, blue: 1.0, alpha: 1), UIColor(red: 0.70, green: 0.92, blue: 0.76, alpha: 1),
        UIColor(red: 1.0, green: 0.86, blue: 0.62, alpha: 1), UIColor(red: 0.84, green: 0.76, blue: 1.0, alpha: 1),
        UIColor(red: 1.0, green: 0.78, blue: 0.86, alpha: 1), UIColor(red: 0.93, green: 0.94, blue: 0.96, alpha: 1),
    ]

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        backgroundColor = UIColor(red: 0.88, green: 0.95, blue: 1.0, alpha: 1)
        if !built { build(); built = true }
    }

    override func didChangeSize(_ oldSize: CGSize) {
        if built { removeAllChildren(); toolButtons = []; paintPots = []; spots = []; stickers = []; wheels = []; build() }
    }

    // MARK: Build

    private func build() {
        let W = size.width, H = size.height
        guard W > 10 else { return }
        anchorPoint = CGPoint(x: 0.5, y: 0.5)
        carW = min(W * 0.82, 560)

        // Wash bay backdrop (supplied artwork "carwash_bg" when available)
        if let bg = ArtLoader.texture("carwash_bg") {
            let n = SKSpriteNode(texture: bg); n.size = CGSize(width: max(W, H * bg.size().width / bg.size().height), height: H); n.zPosition = -100
            addChild(n)
        } else {
            let wall = SKSpriteNode(texture: AlphabetVillageScene.gradient([UIColor(red: 0.80, green: 0.92, blue: 1, alpha: 1), UIColor(red: 0.98, green: 0.97, blue: 1, alpha: 1)], size: CGSize(width: 8, height: 256)))
            wall.size = CGSize(width: W, height: H); wall.zPosition = -100
            addChild(wall)
            for k in 0..<7 {         // bubbly tiles
                let b = SKSpriteNode(texture: FXTexture.bubble)
                let r = CGFloat.random(in: 30...80)
                b.size = CGSize(width: r, height: r); b.alpha = 0.6; b.zPosition = -90
                b.position = CGPoint(x: CGFloat.random(in: -W / 2...W / 2), y: CGFloat.random(in: 0...H / 2))
                b.run(.repeatForever(.sequence([.moveBy(x: 0, y: 30, duration: 2 + Double(k) * 0.3), .moveBy(x: 0, y: -30, duration: 2 + Double(k) * 0.3)])))
                addChild(b)
            }
            let floor = SKSpriteNode(color: UIColor(red: 0.85, green: 0.90, blue: 0.95, alpha: 1), size: CGSize(width: W, height: H * 0.36))
            floor.anchorPoint = CGPoint(x: 0.5, y: 1); floor.position = CGPoint(x: 0, y: -H * 0.08); floor.zPosition = -80
            addChild(floor)
            let stripe = SKSpriteNode(color: UIColor(red: 0.72, green: 0.86, blue: 0.97, alpha: 1), size: CGSize(width: W, height: 16))
            stripe.position = CGPoint(x: 0, y: -H * 0.08); stripe.zPosition = -79
            addChild(stripe)
        }
        car.position = CGPoint(x: 0, y: -H * 0.06)
        car.zPosition = 10
        addChild(car)

        // Tool bar
        let barY = -H / 2 + 92
        let n = CGFloat(Tool.allCases.count)
        let gap = min(W / n, 120)
        for t in Tool.allCases {
            let b = SKNode()
            b.position = CGPoint(x: (CGFloat(t.rawValue) - (n - 1) / 2) * gap, y: barY)
            b.zPosition = 300; b.name = "tool\(t.rawValue)"
            let disc = SKShapeNode(circleOfRadius: min(44, gap * 0.42))
            disc.fillColor = .white; disc.strokeColor = UIColor(red: 0.62, green: 0.82, blue: 1, alpha: 1); disc.lineWidth = 6
            disc.name = "disc"
            b.addChild(disc)
            let ic = SKSpriteNode(texture: FXTexture.symbol(t.icon))
            ic.size = CGSize(width: 46, height: 46); ic.color = UIColor(red: 0.42, green: 0.55, blue: 0.85, alpha: 1); ic.colorBlendFactor = 1
            b.addChild(ic)
            addChild(b); toolButtons.append(b)
        }
        // Paint pots (shown with the paint tool)
        for (k, c) in Self.bodyColors.enumerated() {
            let p = SKSpriteNode.glow(color: c, radius: 34)
            p.blendMode = .alpha
            let dot = SKShapeNode(circleOfRadius: 26); dot.fillColor = c; dot.strokeColor = .white; dot.lineWidth = 5
            p.addChild(dot)
            p.position = CGPoint(x: (CGFloat(k) - 2.5) * min(W / 6.5, 80), y: barY + 100)
            p.zPosition = 300; p.alpha = 0
            addChild(p); paintPots.append(p)
        }
        // Brush (follows the finger and spins)
        brush.texture = Self.brushTexture()
        brush.size = CGSize(width: 150, height: 150); brush.zPosition = 50; brush.alpha = 0
        addChild(brush)
        // Water spray
        nozzle.particleTexture = FXTexture.glow
        nozzle.particleColor = UIColor(red: 0.62, green: 0.84, blue: 1, alpha: 1); nozzle.particleColorBlendFactor = 1
        nozzle.particleBirthRate = 0; nozzle.particleLifetime = 0.5
        nozzle.emissionAngle = -.pi / 2; nozzle.emissionAngleRange = 0.5
        nozzle.particleSpeed = 500; nozzle.particleSpeedRange = 120; nozzle.yAcceleration = -900
        nozzle.particleScale = 0.18; nozzle.particleScaleRange = 0.08; nozzle.particleAlphaSpeed = -1.5
        nozzle.zPosition = 60; nozzle.targetNode = self
        addChild(nozzle)
        // Drive-away button (appears when sparkling clean)
        let db = SKShapeNode(rectOf: CGSize(width: 210, height: 80), cornerRadius: 40)
        db.fillColor = UIColor(red: 0.70, green: 0.92, blue: 0.76, alpha: 1); db.strokeColor = .white; db.lineWidth = 6
        let dl = SKLabelNode(fontNamed: "AvenirNext-Heavy"); dl.text = "Beep beep!"; dl.fontSize = 30
        dl.fontColor = UIColor(red: 0.25, green: 0.45, blue: 0.35, alpha: 1); dl.verticalAlignmentMode = .center
        db.addChild(dl)
        driveButton = db
        driveButton.position = CGPoint(x: 0, y: H / 2 - 150); driveButton.zPosition = 300; driveButton.setScale(0)
        addChild(driveButton)

        if CharacterNode.available("panda") {
            let g = CharacterNode(character: "panda", height: min(H * 0.16, 200))
            g.position = CGPoint(x: W / 2 - 70, y: -H * 0.08 - 10)
            g.zPosition = 20
            addChild(g); guide = g
        }
        selectTool(.soap, speak: false)
        newVehicle()
    }

    private func newVehicle() {
        car.removeAllChildren(); spots = []; stickers = []; wheels = []
        cleanAnnounced = false
        let tex = ArtLoader.texture("vehicle_\(vehicleIndex % 4)") ?? Self.carTexture(kind: vehicleIndex % 3)
        body = SKSpriteNode(texture: tex)
        body.size = CGSize(width: carW, height: carW * tex.size().height / tex.size().width)
        body.anchorPoint = CGPoint(x: 0.5, y: 0)
        body.color = Self.bodyColors[vehicleIndex % Self.bodyColors.count]
        body.colorBlendFactor = ArtLoader.exists("vehicle_\(vehicleIndex % 4)") ? 0 : 0.55
        car.addChild(body)
        if !ArtLoader.exists("vehicle_\(vehicleIndex % 4)") {
            for x in [-0.3, 0.3] as [CGFloat] {
                let w = SKSpriteNode(texture: Self.wheelTexture())
                w.size = CGSize(width: carW * 0.24, height: carW * 0.24)
                w.position = CGPoint(x: carW * x, y: carW * 0.06); w.zPosition = 2
                car.addChild(w); wheels.append(w)
            }
        }
        // mud spots spread over the body
        let bh = body.size.height
        for _ in 0..<14 {
            let p = CGPoint(x: CGFloat.random(in: -0.4...0.4) * carW, y: CGFloat.random(in: 0.25...0.8) * bh)
            let s = Spot(p: p, r: carW * CGFloat.random(in: 0.08...0.13))
            s.mudNode.alpha = 0.85; s.foamNode.alpha = 0; s.wetNode.alpha = 0
            car.addChild(s.mudNode); car.addChild(s.foamNode); car.addChild(s.wetNode)
            spots.append(s)
        }
        // drive in
        state = .arriving
        car.position.x = -size.width
        Sfx.toot()
        car.run(.sequence([.moveTo(x: 0, duration: 1.4), .run { [weak self] in
            guard let self else { return }
            self.state = .washing
            self.bounceAt = self.t
            Sfx.say("Oh no, it's so muddy! Let's wash it!")
            self.guide?.react(.surprised, hold: 1.2)
        }]))
        driveButton.run(.scale(to: 0, duration: 0.2))
    }

    // MARK: Tools

    private func selectTool(_ t: Tool, speak: Bool = true) {
        tool = t
        for (i, b) in toolButtons.enumerated() {
            (b.childNode(withName: "disc") as? SKShapeNode)?.fillColor = i == t.rawValue ? UIColor(red: 1, green: 0.96, blue: 0.78, alpha: 1) : .white
            b.run(.scale(to: i == t.rawValue ? 1.15 : 1, duration: 0.15))
        }
        for p in paintPots { p.run(.fadeAlpha(to: t == .paint ? 1 : 0, duration: 0.2)) }
        if speak { Sfx.click(); Sfx.say(t.spoken) }
    }

    private func apply(at scenePoint: CGPoint, dt: CGFloat) {
        guard state == .washing else { return }
        let p = car.convert(scenePoint, from: self)
        let r = carW * 0.2
        var touched = false
        for s in spots {
            let d = hypot(s.p.x - p.x, s.p.y - p.y)
            guard d < r else { continue }
            touched = true
            let k = (1 - d / r) * dt
            switch tool {
            case .soap: s.foam = min(1, s.foam + k * 3)
            case .brush: if s.foam > 0.2 { s.mud = max(0, s.mud - k * 2.2) } else { s.mud = max(0, s.mud - k * 0.5) }
            case .water: s.foam = max(0, s.foam - k * 3); s.mud = max(0, s.mud - k * 0.9); s.wet = min(1, s.wet + k * 3)
            case .dryer: s.wet = max(0, s.wet - k * 2.5)
            case .paint: break
            }
        }
        if touched && (tool == .brush || tool == .soap) { bounceAt = t - 0.2 }
        if tool == .soap, Int.random(in: 0..<6) == 0 { Burst.emit(.foam, at: scenePoint, in: self, count: 3, scale: 0.8) }
        if tool == .dryer, Int.random(in: 0..<4) == 0 { Burst.emit(.sparkles, at: scenePoint, in: self, count: 2, scale: 0.6) }
        if t - lastSqueak > 0.22 {
            lastSqueak = t
            switch tool {
            case .soap, .brush: Sfx.squeak()
            case .water: Sfx.splash()
            case .dryer: Sfx.whoosh()
            case .paint: break
            }
        }
    }

    private var isClean: Bool { spots.allSatisfy { $0.mud < 0.08 && $0.foam < 0.08 && $0.wet < 0.1 } }

    // MARK: Frame

    override func tick(_ dt: TimeInterval) {
        guard built else { return }
        let d = CGFloat(dt)
        for (_, p) in fingers { apply(at: p, dt: d) }
        for s in spots {
            s.mudNode.alpha = 0.85 * s.mud
            s.foamNode.alpha = s.foam
            s.foamNode.setScale(1 + 0.05 * CGFloat(sin(t * 6 + Double(s.p.x))))
            s.wetNode.alpha = 0.7 * s.wet
            if s.foam > 0, tool != .water { s.foam = max(0, s.foam - d * 0.01) }
        }
        // suspension bounce + jelly on the body
        let rx = Reaction.at((t - bounceAt) / 0.7)
        JellyWarp.apply(to: body, squash: rx.squash * 0.6 + 0.008 * CGFloat(sin(t * 3)), sway: 0)
        // wheels roll while driving
        if state != .washing { for w in wheels { w.zRotation -= d * 9 } }
        // brush & water follow the finger
        if let p = fingers.values.first {
            brush.position = p
            brush.alpha = tool == .brush ? 1 : 0
            brush.zRotation += d * 14
            nozzle.position = CGPoint(x: p.x, y: p.y + 160)
            nozzle.particleBirthRate = tool == .water ? 260 : 0
        } else {
            brush.alpha = 0; nozzle.particleBirthRate = 0
        }
        guide?.update(dt)
        if state == .washing, isClean, !cleanAnnounced {
            cleanAnnounced = true
            Sfx.tada()
            Sfx.say("Sparkly clean! Pick a colour, or say beep beep!")
            guide?.react(.laugh, hold: 2)
            Burst.emit(.sparkles, at: CGPoint(x: car.position.x, y: car.position.y + body.size.height * 0.5), in: self, count: 30)
            driveButton.run(.sequence([.scale(to: 1.15, duration: 0.2), .scale(to: 1, duration: 0.1)]))
            selectTool(.paint, speak: false)
        }
    }

    // MARK: Touch

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches {
            let p = touch.location(in: self)
            if let i = toolButtons.firstIndex(where: { hypot($0.position.x - p.x, $0.position.y - p.y) < 56 }) {
                selectTool(Tool(rawValue: i)!); continue
            }
            if driveButton.xScale > 0.5, driveButton.contains(p) { driveAway(); continue }
            if tool == .paint, let k = paintPots.firstIndex(where: { hypot($0.position.x - p.x, $0.position.y - p.y) < 44 }) {
                body.color = Self.bodyColors[k]; body.colorBlendFactor = 0.55
                bounceAt = t; Sfx.pop(); Sfx.say("Ooh, pretty!")
                Burst.emit(.sparkles, at: CGPoint(x: car.position.x, y: car.position.y + body.size.height * 0.5), in: self, count: 14)
                continue
            }
            if let g = guide, g.contains(scenePoint: p, in: self) { g.poke(); continue }
            if tool == .paint, state == .washing, body.contains(car.convert(p, from: self)) {
                let s = SKSpriteNode(texture: FXTexture.symbol(["star.fill", "heart.fill", "sparkle"].randomElement()!))
                s.color = Burst.pastel.randomElement()!; s.colorBlendFactor = 1
                s.size = CGSize(width: 54, height: 54); s.position = car.convert(p, from: self); s.zPosition = 6
                s.setScale(0.1); s.run(.scale(to: 1, duration: 0.2))
                car.addChild(s); stickers.append(s)
                Sfx.pop(); bounceAt = t
                continue
            }
            fingers[touch] = p
            guide?.noteAttention()
        }
    }

    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches where fingers[touch] != nil { fingers[touch] = touch.location(in: self) }
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) { for t in touches { fingers[t] = nil } }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { for t in touches { fingers[t] = nil } }

    private func driveAway() {
        guard state == .washing else { return }
        state = .leaving
        Sfx.toot(); Sfx.say("Beep beep! Bye bye!")
        guide?.react(.wave, hold: 1.5)
        driveButton.run(.scale(to: 0, duration: 0.2))
        car.run(.sequence([.moveBy(x: 0, y: 20, duration: 0.15), .moveBy(x: 0, y: -20, duration: 0.15),
                           .moveTo(x: size.width * 1.2, duration: 1.2), .run { [weak self] in
            guard let self else { return }
            self.vehicleIndex += 1
            self.newVehicle()
        }]))
    }

    // MARK: Interim procedural art (replaced by supplied "vehicle_N" / "carwash_bg" artwork)

    static func carTexture(kind: Int) -> SKTexture {
        let s = CGSize(width: 600, height: kind == 1 ? 380 : 320)
        let img = UIGraphicsImageRenderer(size: s).image { ctx in
            let c = ctx.cgContext
            c.setShadow(offset: CGSize(width: 0, height: 8), blur: 14, color: UIColor(white: 0.3, alpha: 0.25).cgColor)
            UIColor(white: 0.97, alpha: 1).setFill()
            let bodyPath: UIBezierPath
            switch kind {
            case 1: // van
                bodyPath = UIBezierPath(roundedRect: CGRect(x: 30, y: 60, width: 540, height: 250), cornerRadius: 70)
            case 2: // round bubble car
                bodyPath = UIBezierPath(ovalIn: CGRect(x: 40, y: 40, width: 520, height: 260))
            default: // classic car
                bodyPath = UIBezierPath()
                bodyPath.move(to: CGPoint(x: 40, y: 250)); bodyPath.addLine(to: CGPoint(x: 40, y: 170))
                bodyPath.addQuadCurve(to: CGPoint(x: 150, y: 140), controlPoint: CGPoint(x: 50, y: 140))
                bodyPath.addQuadCurve(to: CGPoint(x: 300, y: 40), controlPoint: CGPoint(x: 200, y: 40))
                bodyPath.addQuadCurve(to: CGPoint(x: 460, y: 140), controlPoint: CGPoint(x: 420, y: 40))
                bodyPath.addQuadCurve(to: CGPoint(x: 560, y: 175), controlPoint: CGPoint(x: 550, y: 140))
                bodyPath.addLine(to: CGPoint(x: 560, y: 250))
                bodyPath.addQuadCurve(to: CGPoint(x: 40, y: 250), controlPoint: CGPoint(x: 300, y: 300))
            }
            bodyPath.fill()
            c.setShadow(offset: .zero, blur: 0)
            // windows
            UIColor(red: 0.85, green: 0.95, blue: 1, alpha: 1).setFill()
            let win = kind == 0 ? CGRect(x: 175, y: 70, width: 250, height: 80) : CGRect(x: 120, y: 90, width: 360, height: 90)
            UIBezierPath(roundedRect: win, cornerRadius: 34).fill()
            UIColor.white.withAlphaComponent(0.8).setFill()
            UIBezierPath(roundedRect: CGRect(x: win.minX + 20, y: win.minY + 12, width: 60, height: 16), cornerRadius: 8).fill()
            // cheerful face: headlight eyes + smile
            UIColor.white.setFill()
            UIBezierPath(ovalIn: CGRect(x: 500, y: 175, width: 42, height: 42)).fill()
            UIColor(red: 0.35, green: 0.3, blue: 0.45, alpha: 1).setFill()
            UIBezierPath(ovalIn: CGRect(x: 514, y: 186, width: 18, height: 20)).fill()
            let smile = UIBezierPath(); smile.move(to: CGPoint(x: 470, y: 232)); smile.addQuadCurve(to: CGPoint(x: 540, y: 232), controlPoint: CGPoint(x: 505, y: 262))
            UIColor(red: 0.35, green: 0.3, blue: 0.45, alpha: 1).setStroke(); smile.lineWidth = 7; smile.lineCapStyle = .round; smile.stroke()
            // shine
            UIColor.white.withAlphaComponent(0.6).setFill()
            UIBezierPath(roundedRect: CGRect(x: 80, y: 190, width: 140, height: 18), cornerRadius: 9).fill()
        }
        return SKTexture(image: img)
    }

    static func wheelTexture() -> SKTexture {
        let s = CGSize(width: 160, height: 160)
        let img = UIGraphicsImageRenderer(size: s).image { _ in
            UIColor(red: 0.55, green: 0.56, blue: 0.66, alpha: 1).setFill()
            UIBezierPath(ovalIn: CGRect(origin: .zero, size: s).insetBy(dx: 4, dy: 4)).fill()
            UIColor(white: 0.95, alpha: 1).setFill()
            UIBezierPath(ovalIn: CGRect(origin: .zero, size: s).insetBy(dx: 40, dy: 40)).fill()
            UIColor(red: 1, green: 0.85, blue: 0.5, alpha: 1).setFill()
            for k in 0..<5 {
                let a = Double(k) / 5 * 2 * .pi
                UIBezierPath(ovalIn: CGRect(x: 80 + cos(a) * 22 - 7, y: 80 + sin(a) * 22 - 7, width: 14, height: 14)).fill()
            }
        }
        return SKTexture(image: img)
    }

    static func brushTexture() -> SKTexture {
        let s = CGSize(width: 200, height: 200)
        let img = UIGraphicsImageRenderer(size: s).image { _ in
            for k in 0..<24 {
                let a = Double(k) / 24 * 2 * .pi
                let p = UIBezierPath(); p.move(to: CGPoint(x: 100, y: 100)); p.addLine(to: CGPoint(x: 100 + cos(a) * 92, y: 100 + sin(a) * 92))
                (k % 2 == 0 ? UIColor(red: 0.62, green: 0.82, blue: 1, alpha: 1) : UIColor(red: 1, green: 0.75, blue: 0.86, alpha: 1)).setStroke()
                p.lineWidth = 16; p.lineCapStyle = .round; p.stroke()
            }
            UIColor.white.setFill(); UIBezierPath(ovalIn: CGRect(x: 70, y: 70, width: 60, height: 60)).fill()
        }
        return SKTexture(image: img)
    }
}
