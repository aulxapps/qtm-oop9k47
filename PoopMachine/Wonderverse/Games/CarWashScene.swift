import SpriteKit
import UIKit
import CoreImage

/// FUN · Ultimate Car Wash
/// A muddy vehicle rolls in. Pick a tool and use your finger:
///   Soap → foam where you rub · Brush → a spinning brush scrubs mud out of the foam ·
///   Water → rinse foam and mud away · Dryer → blow the drips off until it sparkles ·
///   Paint → choose a new colour, tap to add star stickers · Honk & drive away → next vehicle.
/// Every tool really changes the car's state; the car bounces on its suspension as you scrub.
final class CarWashScene: WonderScene {
    enum Tool: Int, CaseIterable { case soap, brush, water, dryer, polish, paint
        var icon: String { ["bubbles.and.sparkles.fill", "paintbrush.pointed.fill", "drop.fill", "wind", "sparkles", "paintpalette.fill"][rawValue] }
        var spoken: String { ["Soap!", "Scrub scrub!", "Water!", "Dry it!", "Polish!", "Paint!"][rawValue] }
    }

    private final class Spot {      // one patch of mud / foam / water on the car body (car-local coords)
        let p: CGPoint
        var mud: CGFloat = 1, foam: CGFloat = 0, wet: CGFloat = 0, polish: CGFloat = 0
        var isWheel = false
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
    /// Supplied workshop backplate (1024×1536). Its own layer behind car, foam and tools; never flattened.
    private var backplate: SKSpriteNode?
    private var lamps: [SKSpriteNode] = []
    /// Soft blurred extension of the backplate for windows wider than the art (never more than 40% of the width).
    private let backplateBlur = SKEffectNode()
    private let backplateBlurSprite = SKSpriteNode()
    private var designCarW: CGFloat = 300          // car internals (mud grid, wheels) stay in these units
    private var guideBaseHeight: CGFloat = 1
    /// Scene y of the floor line the wheels stand on (= source row 1180 of the backplate).
    private var groundY: CGFloat = 0
    static let backplateGroundRow: CGFloat = 1180, backplateHeight: CGFloat = 1536

    enum State { case arriving, washing, leaving }

    // premium touches
    private let garage = SKNode()
    private var garageOpen = false
    private let shine = SKSpriteNode(texture: FXTexture.beam)
    private var drips: [SKSpriteNode] = []
    private var rollers: [SKSpriteNode] = []
    private var tapStart: [UITouch: (CGPoint, TimeInterval)] = [:]

    private static let bodyColors: [UIColor] = [
        UIColor(red: 0.62, green: 0.82, blue: 1.0, alpha: 1), UIColor(red: 0.70, green: 0.92, blue: 0.76, alpha: 1),
        UIColor(red: 1.0, green: 0.86, blue: 0.62, alpha: 1), UIColor(red: 0.84, green: 0.76, blue: 1.0, alpha: 1),
        UIColor(red: 1.0, green: 0.78, blue: 0.86, alpha: 1), UIColor(red: 0.93, green: 0.94, blue: 0.96, alpha: 1),
    ]

    override var ambience: AmbientLoop? { .garageTone }

    /// Tool sound that lasts exactly as long as a finger is working on the car.
    private var toolLoop: AmbientLoop?
    private func updateToolLoop() {
        let want: AmbientLoop? = (fingers.isEmpty || state != .washing) ? nil : {
            switch tool { case .water: return .waterSpray; case .brush, .soap: return .scrub; case .dryer: return .dryerAir; default: return nil }
        }()
        guard want != toolLoop else { return }
        if let old = toolLoop { SoundEngine.shared.stopLoop(old) }
        if let new = want { SoundEngine.shared.startLoop(new) }
        toolLoop = want
    }

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        backgroundColor = UIColor(red: 0.88, green: 0.95, blue: 1.0, alpha: 1)
        if !built { build(); built = true; markLaidOut() }
    }

    override func didChangeSize(_ oldSize: CGSize) {
        // Live reflow: move and scale the existing nodes. Nothing is rebuilt, so mud, foam, paint, the current
        // tool and the audio loops carry on exactly as they were.
        if built { layoutUI() }
    }

    // MARK: Build

    private func build() {
        let W = size.width, H = size.height
        guard W > 10 else { return }
        anchorPoint = CGPoint(x: 0.5, y: 0.5)
        // Layout follows the window shape only: wide windows get a side tool column and a height-limited car.
        let wide = W / H > 1.15
        carW = min(W * (wide ? 0.58 : 0.82), 560, H * 0.8)
        designCarW = carW
        let hasBackplate = ArtLoader.exists("carwash_bg")
        groundY = hasBackplate ? (wide ? -H * 0.30 : -H * 0.22) : -H * 0.06

        // Wash bay backdrop (supplied artwork "carwash_bg" when available)
        if let bg = ArtLoader.texture("carwash_bg") {
            let n = SKSpriteNode(texture: bg)
            n.size = bg.size(); n.zPosition = -100
            addChild(n); backplate = n
            // the two painted ceiling lamps glow when the bay is tapped (source pixels → sprite-local points)
            let sz = bg.size()
            for x in [255.0, 767.0] as [CGFloat] {
                let g = SKSpriteNode.glow(color: UIColor(red: 1, green: 0.93, blue: 0.70, alpha: 1), radius: 150)
                g.position = CGPoint(x: (x / 1024 - 0.5) * sz.width, y: (0.5 - 170 / 1536) * sz.height)
                g.blendMode = .add; g.alpha = 0.25; g.zPosition = 1
                n.addChild(g); lamps.append(g)
            }
            backplateBlur.filter = CIFilter(name: "CIGaussianBlur", parameters: [kCIInputRadiusKey: 22])
            backplateBlur.zPosition = -110
            backplateBlurSprite.texture = bg; backplateBlurSprite.size = bg.size()
            backplateBlurSprite.color = UIColor(red: 1, green: 0.96, blue: 0.93, alpha: 1); backplateBlurSprite.colorBlendFactor = 0.15
            backplateBlur.addChild(backplateBlurSprite)
            addChild(backplateBlur)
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
        car.position = CGPoint(x: 0, y: groundY)
        car.zPosition = 10
        addChild(car)

        // Tool bar
        let barY = -H / 2 + 92
        let n = CGFloat(Tool.allCases.count)
        let gap = wide ? min((H - 60) / n, 120) : min(W / n, 120)
        for t in Tool.allCases {
            let b = SKNode()
            let i = CGFloat(t.rawValue) - (n - 1) / 2
            b.position = wide ? CGPoint(x: W / 2 - 62, y: -i * gap) : CGPoint(x: i * gap, y: barY)
            b.zPosition = 300; b.name = "tool\(t.rawValue)"
            let disc = SKShapeNode(circleOfRadius: 44)      // scaled per window in layoutUI()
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
            p.position = wide ? CGPoint(x: -W / 2 + 62, y: (2.5 - CGFloat(k)) * min((H - 60) / 6, 80))
                              : CGPoint(x: (CGFloat(k) - 2.5) * min(W / 6.5, 80), y: barY + 80)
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
        driveButton.position = CGPoint(x: 0, y: wide ? H / 2 - 60 : H / 2 - 150); driveButton.zPosition = 300; driveButton.setScale(0)
        addChild(driveButton)

        // Roller garage door at the back of the bay (tap it to open / close). The supplied backplate already
        // paints the door and the striped brushes, so the drawn placeholders are only used without it.
        if !hasBackplate {
        garage.zPosition = -60
        garage.position = CGPoint(x: 0, y: H * 0.18)
        let frameN = SKShapeNode(rect: CGRect(x: -W * 0.42, y: -H * 0.2, width: W * 0.84, height: H * 0.34), cornerRadius: 24)
        frameN.fillColor = UIColor(red: 0.93, green: 0.95, blue: 0.98, alpha: 1); frameN.strokeColor = .white; frameN.lineWidth = 10
        garage.addChild(frameN)
        let door = SKCropNode()
        let mask = SKSpriteNode(color: .white, size: CGSize(width: W * 0.8, height: H * 0.32)); mask.position = CGPoint(x: 0, y: -H * 0.03)
        door.maskNode = mask
        let slats = SKNode(); slats.name = "slats"
        for k in 0..<9 {
            let slat = SKSpriteNode(color: k % 2 == 0 ? UIColor(red: 0.85, green: 0.90, blue: 0.97, alpha: 1) : UIColor(red: 0.80, green: 0.87, blue: 0.95, alpha: 1),
                                    size: CGSize(width: W * 0.8, height: H * 0.036))
            slat.position = CGPoint(x: 0, y: -H * 0.17 + CGFloat(k) * H * 0.036)
            slats.addChild(slat)
        }
        door.addChild(slats)
        garage.addChild(door)
        addChild(garage)
        // spinning side brushes
        for side in [-1.0, 1.0] as [CGFloat] {
            let r = SKSpriteNode(texture: Self.brushTexture())
            r.size = CGSize(width: carW * 0.42, height: carW * 0.42)
            r.position = CGPoint(x: side * (carW * 0.5 + carW * 0.1), y: -H * 0.06 + carW * 0.22)
            r.zPosition = 30; r.alpha = 0
            addChild(r); rollers.append(r)
        }
        }
        shine.size = CGSize(width: carW * 0.25, height: carW * 0.9)
        shine.color = .white; shine.colorBlendFactor = 1; shine.blendMode = .add; shine.zRotation = -0.6
        shine.alpha = 0; shine.zPosition = 8

        if CharacterNode.available("panda") {
            guideBaseHeight = min(H * 0.16, 200)
            let g = CharacterNode(character: "panda", height: guideBaseHeight)
            g.position = wide ? CGPoint(x: W / 2 - 170, y: groundY + 10) : CGPoint(x: W / 2 - 70, y: groundY - H * 0.02 - 10)
            g.zPosition = 20
            addChild(g); guide = g
        }
        selectTool(.soap, speak: false)
        newVehicle()
        layoutUI()
    }

    /// Places everything for the current window shape (window size only; no device checks). Called once after
    /// building and again on every live size change (Split View, Stage Manager, rotation, iPhone Duo fold).
    private func layoutUI() {
        let W = size.width, H = size.height
        guard W > 10, H > 10 else { return }
        let wide = W / H > 1.15
        let hasBackplate = backplate != nil
        groundY = hasBackplate ? (wide ? -H * 0.30 : -H * 0.22) : -H * 0.06
        let wantCarW = min(W * (wide ? 0.58 : 0.82), 560, H * 0.8)
        car.setScale(wantCarW / designCarW)
        car.position.y = groundY
        if state != .arriving && state != .leaving { car.position.x = 0 }
        carW = designCarW                                  // car-space maths (spots, wheels) is unscaled

        let n = CGFloat(toolButtons.count)
        let gap = wide ? min((H - 60) / n, 120) : min(W / n, 120)
        let k = min(1, gap * 0.42 / 44)
        let barY = -H / 2 + 92
        for (j, b) in toolButtons.enumerated() {
            let i = CGFloat(j) - (n - 1) / 2
            b.position = wide ? CGPoint(x: W / 2 - 62, y: -i * gap) : CGPoint(x: i * gap, y: barY)
            b.setScale(k)
        }
        for (j, p) in paintPots.enumerated() {
            p.position = wide ? CGPoint(x: -W / 2 + 62, y: (2.5 - CGFloat(j)) * min((H - 60) / 6, 80))
                              : CGPoint(x: (CGFloat(j) - 2.5) * min(W / 6.5, 80), y: barY + 80)
        }
        driveButton.position = CGPoint(x: 0, y: wide ? H / 2 - 60 : H / 2 - 150)
        if let g = guide {
            g.setScale(min(H * 0.16, 200) / guideBaseHeight)
            g.position = wide ? CGPoint(x: W / 2 - 170, y: groundY + 10) : CGPoint(x: W / 2 - 70, y: groundY - H * 0.02 - 10)
        }
        layoutBackplate(visible: CGRect(x: -W / 2, y: -H / 2, width: W, height: H))
    }

    /// Layered vehicle produced by art/tools/process_incoming.py from a supplied side-view image:
    /// vehicle_<n>_body.png (wheel wells filled), vehicle_<n>_wheel.png, vehicle_<n>_paint.png (shading of the
    /// repaintable bodywork only) and vehicle_<n>.json (body size, ground line, wheel centres/radii in body pixels).
    struct VehicleMeta: Decodable {
        struct Wheel: Decodable { let x: CGFloat; let y: CGFloat; let r: CGFloat }
        let size: [CGFloat]
        let ground_y: CGFloat
        let wheels: [Wheel]
    }
    private var paintLayer: SKSpriteNode?
    private var layeredBody: String?                 // art name of the current layered body (for its alpha mask)
    private var mudClip: SKCropNode?                 // keeps mud and water sheen inside the car silhouette
    private var layeredCount: Int {
        (0..<8).filter { ArtLoader.exists("vehicle_\($0)_body") }.count
    }

    private static func meta(_ n: Int) -> VehicleMeta? {
        guard let p = Bundle.main.path(forResource: "vehicle_\(n)", ofType: "json"),
              let d = FileManager.default.contents(atPath: p) else { return nil }
        return try? JSONDecoder().decode(VehicleMeta.self, from: d)
    }

    /// Returns true when a layered premium vehicle was built.
    private func buildLayeredVehicle() -> Bool {
        let count = layeredCount
        guard count > 0 else { return false }
        let n = vehicleIndex % count
        guard let tex = ArtLoader.texture("vehicle_\(n)_body"), let m = Self.meta(n) else { return false }
        let k = carW / m.size[0]                          // body pixels → points
        body = SKSpriteNode(texture: tex)
        body.size = CGSize(width: carW, height: m.size[1] * k)
        body.anchorPoint = CGPoint(x: 0.5, y: (m.size[1] - m.ground_y) / m.size[1])   // ground line sits on the floor
        body.colorBlendFactor = 0
        car.addChild(body)
        if let pt = ArtLoader.texture("vehicle_\(n)_paint") {
            let paint = SKSpriteNode(texture: pt)
            paint.size = body.size; paint.anchorPoint = body.anchorPoint
            paint.color = .white; paint.colorBlendFactor = 1; paint.alpha = 0; paint.zPosition = 0.5
            body.addChild(paint); paintLayer = paint
        }
        layeredBody = "vehicle_\(n)_body"
        let clip = SKCropNode()
        let maskSprite = SKSpriteNode(texture: tex); maskSprite.size = body.size; maskSprite.anchorPoint = body.anchorPoint
        clip.maskNode = maskSprite
        clip.zPosition = 3                           // drawn as one group: above wheels (2), below foam (5)
        car.addChild(clip); mudClip = clip
        let real = ArtLoader.texture("vehicle_\(n)_wheel")
        let wt = real ?? Self.wheelTexture()
        for w in m.wheels {
            let node = SKSpriteNode(texture: wt)
            // supplied wheel sprites are cropped exactly at the tyre edge (+2 px); procedural ones need a margin
            let side = real.map { $0.size().width * k } ?? w.r * 2.08 * k
            node.size = CGSize(width: side, height: side)
            node.position = CGPoint(x: (w.x - m.size[0] / 2) * k, y: (m.ground_y - w.y) * k)
            node.zPosition = 2
            car.addChild(node); wheels.append(node)
        }
        return true
    }

    /// Repaint: layered vehicles recolour only the bodywork shading layer (windows, lights and face keep their colours).
    private func paint(_ c: UIColor) {
        if let p = paintLayer { p.color = c; p.run(.fadeAlpha(to: 1, duration: 0.25)) }
        else { body.color = c; body.colorBlendFactor = 0.85 }
    }

    private func newVehicle() {
        car.removeAllChildren(); spots = []; stickers = []; wheels = []; paintLayer = nil; layeredBody = nil; mudClip = nil
        cleanAnnounced = false
        if buildLayeredVehicle() { addMud(); arrive(); return }
        let tex = ArtLoader.texture("vehicle_\(vehicleIndex % 4)") ?? Self.carTexture(kind: vehicleIndex % 3)
        body = SKSpriteNode(texture: tex)
        body.size = CGSize(width: carW, height: carW * tex.size().height / tex.size().width)
        body.anchorPoint = CGPoint(x: 0.5, y: 0)
        body.color = Self.bodyColors[vehicleIndex % Self.bodyColors.count]
        body.colorBlendFactor = ArtLoader.exists("vehicle_\(vehicleIndex % 4)") ? 0 : 0.85
        car.addChild(body)
        if !ArtLoader.exists("vehicle_\(vehicleIndex % 4)") {
            for x in [-0.3, 0.3] as [CGFloat] {
                let w = SKSpriteNode(texture: Self.wheelTexture())
                w.size = CGSize(width: carW * 0.24, height: carW * 0.24)
                w.position = CGPoint(x: carW * x, y: carW * 0.06); w.zPosition = 2
                car.addChild(w); wheels.append(w)
            }
        }
        addMud()
        arrive()
    }

    private func addMud() {
        // dense, overlapping mud so it disappears progressively as you clean
        let bh = body.size.height
        let base = -body.anchorPoint.y * bh               // body bottom in car coordinates
        let mask = layeredBody.flatMap { ArtLoader.mask($0) }
        let wheelDiscs = wheels.map { ($0.position, $0.size.width * 0.5) }
        /// Mud only lands on solid bodywork: never in see-through gaps (under the roof handle) or on the tyres.
        func onBody(_ p: CGPoint) -> Bool {
            guard let mask else { return true }
            let u = p.x / carW + 0.5, v = 1 - (p.y - base) / bh
            return mask.isOpaque(u: u, v: v, threshold: 200) && !wheelDiscs.contains { hypot(p.x - $0.0.x, p.y - $0.0.y) < $0.1 }
        }
        var placed = 0, tries = 0
        while placed < 44 && tries < 600 {
            tries += 1
            let p = CGPoint(x: CGFloat.random(in: -0.42...0.42) * carW, y: base + CGFloat.random(in: 0.22...0.85) * bh)
            guard onBody(p) else { continue }
            let s = Spot(p: p, r: carW * CGFloat.random(in: 0.05...0.09))
            s.mud = CGFloat.random(in: 0.6...1)
            s.mudNode.alpha = 0.85; s.foamNode.alpha = 0; s.wetNode.alpha = 0
            (mudClip ?? car).addChild(s.mudNode); car.addChild(s.foamNode); (mudClip ?? car).addChild(s.wetNode)
            spots.append(s); placed += 1
        }
        // muddy wheels (need their own scrub) — on the real wheel positions when the vehicle is layered
        let wheelCentres = wheels.isEmpty ? [CGPoint(x: -0.3 * carW, y: carW * 0.06), CGPoint(x: 0.3 * carW, y: carW * 0.06)] : wheels.map(\.position)
        for c in wheelCentres {
            for _ in 0..<4 {
                let s = Spot(p: CGPoint(x: c.x + .random(in: -12...12), y: c.y + .random(in: -12...12)), r: carW * 0.06)
                s.isWheel = true
                (mudClip ?? car).addChild(s.mudNode); car.addChild(s.foamNode); (mudClip ?? car).addChild(s.wetNode)
                spots.append(s)
            }
        }
        shine.removeFromParent(); shine.position = CGPoint(x: -carW * 0.3, y: base + bh * 0.55); car.addChild(shine)
    }

    private func arrive() {
        // drive in
        state = .arriving
        car.position.x = -size.width
        Sfx.toot()
        setGarage(open: true)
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
            case .polish: if s.mud < 0.1, s.foam < 0.1, s.wet < 0.2 { s.polish = min(1, s.polish + k * 2.5) }
            case .paint: break
            }
        }
        if touched && (tool == .brush || tool == .soap) { bounceAt = t - 0.2 }
        if tool == .soap, Int.random(in: 0..<6) == 0 { Burst.emit(.foam, at: scenePoint, in: self, count: 3, scale: 0.8) }
        if tool == .dryer, Int.random(in: 0..<4) == 0 { Burst.emit(.sparkles, at: scenePoint, in: self, count: 2, scale: 0.6) }
        if tool == .polish, touched, Int.random(in: 0..<3) == 0 { Burst.emit(.sparkles, at: scenePoint, in: self, count: 3, scale: 0.7) }
        if tool == .water, touched, drips.count < 40, Int.random(in: 0..<2) == 0 {
            let d = SKSpriteNode.glow(color: UIColor(red: 0.75, green: 0.9, blue: 1, alpha: 1), radius: .random(in: 6...11))
            d.blendMode = .alpha; d.alpha = 0.9; d.zPosition = 7
            d.position = CGPoint(x: p.x + .random(in: -30...30), y: p.y + .random(in: -20...20))
            car.addChild(d); drips.append(d)
        }
        if t - lastSqueak > 0.22 {
            lastSqueak = t
            switch tool {
            case .soap, .brush: Sfx.squeak()
            case .water: if Int.random(in: 0..<4) == 0 { Sfx.splash() }     // accents over the spray loop
            case .dryer: break                                                 // dryerAir loop
            case .polish: Sfx.squeak()
            case .paint: break
            }
        }
    }

    private var isClean: Bool { spots.allSatisfy { $0.mud < 0.08 && $0.foam < 0.08 && $0.wet < 0.1 } && drips.isEmpty }

    private func setGarage(open: Bool) {
        garageOpen = open
        guard let slats = garage.childNode(withName: "//slats") else { return }
        slats.removeAllActions()
        slats.run(.moveTo(y: open ? size.height * 0.3 : 0, duration: 0.9))
        SoundEngine.shared.play(.wobble(open ? 2 : 0))
    }

    /// The backplate's floor row (1180 of 1536) always sits exactly on the car's ground line, and the art always
    /// fills the window top to bottom. Wide windows keep the arch and door in view instead of zooming into the floor;
    /// the sides are then filled by a blurred copy of the same art (at most 40% of the width).
    private func layoutBackplate(visible v: CGRect) {
        guard let bp = backplate, let tex = bp.texture else { return }
        let tw = tex.size().width, th = tex.size().height
        let gy = th * Self.backplateGroundRow / Self.backplateHeight        // floor row in texture points (top origin)
        let archTop = th * 330 / Self.backplateHeight
        let vertical = max((v.maxY - groundY) / gy, (groundY - v.minY) / (th - gy))
        let cover = max(v.width / tw, vertical)
        let keepArch = max((v.maxY - groundY) / (gy - archTop), 0.6 * v.width / tw)
        let sc = max(vertical, min(cover, keepArch)) * 1.005
        bp.setScale(sc)
        bp.position = CGPoint(x: v.midX, y: groundY + (gy - th / 2) * sc)
        let margins = tw * sc < v.width - 1
        backplateBlur.isHidden = !margins
        if margins {
            let cs = cover * 1.02
            backplateBlurSprite.setScale(cs)
            backplateBlurSprite.position = CGPoint(x: v.midX, y: groundY + (gy - th / 2) * cs)
            backplateBlur.shouldRasterize = false; backplateBlur.shouldRasterize = true
        }
    }

    private func flashLamps() {
        Sfx.chime(Int.random(in: 76...84))
        for l in lamps { l.removeAllActions(); l.run(.sequence([.fadeAlpha(to: 0.95, duration: 0.12), .fadeAlpha(to: 0.25, duration: 0.9)])) }
        if let bp = backplate {     // a few bubbles drift up from the painted arch
            let arch = bp.convert(CGPoint(x: 0, y: (0.5 - 360 / 1536) * (bp.texture?.size().height ?? 1536)), to: self)
            Burst.emit(.bubbles, at: arch, in: self, count: 8)
        }
    }

    // MARK: Frame

    override func tick(_ dt: TimeInterval) {
        guard built else { return }
        let d = CGFloat(dt)
        for (_, p) in fingers { apply(at: p, dt: d) }
        updateToolLoop()
        for s in spots {
            s.mudNode.alpha = 0.85 * s.mud
            s.foamNode.alpha = s.foam
            s.foamNode.setScale(1 + 0.05 * CGFloat(sin(t * 6 + Double(s.p.x))))
            s.wetNode.alpha = 0.7 * s.wet
            if s.foam > 0, tool != .water { s.foam = max(0, s.foam - d * 0.01) }
        }
        // drips run down and fall off; the dryer blows them away
        for d in drips {
            d.position.y -= CGFloat(dt) * (tool == .dryer && !fingers.isEmpty ? 160 : 26)
            if tool == .dryer, let f = fingers.values.first, hypot(car.convert(f, from: self).x - d.position.x, car.convert(f, from: self).y - d.position.y) < carW * 0.25 {
                d.alpha -= CGFloat(dt) * 3
            }
            if d.position.y < 0 { d.alpha -= CGFloat(dt) * 2 }
        }
        drips.filter { $0.alpha <= 0.02 }.forEach { $0.removeFromParent() }
        drips.removeAll { $0.alpha <= 0.02 }
        // wet / polished reflection sweeps across the body
        let wet = spots.map(\.wet).reduce(0, +) / CGFloat(max(1, spots.count))
        let pol = spots.map(\.polish).reduce(0, +) / CGFloat(max(1, spots.count))
        shine.alpha = min(0.75, wet * 0.6 + pol * 0.7)
        shine.position.x = -carW * 0.45 + CGFloat((t * 0.35).truncatingRemainder(dividingBy: 1)) * carW * 0.9
        // side brushes spin while scrubbing
        for (i, r) in rollers.enumerated() {
            let on = tool == .brush && !fingers.isEmpty && state == .washing
            r.alpha += ((on ? 1 : 0) - r.alpha) * 0.2
            r.zRotation += CGFloat(dt) * (i == 0 ? 12 : -12) * r.alpha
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
            let hitR = toolButtons.count > 1 ? hypot(toolButtons[1].position.x - toolButtons[0].position.x,
                                                      toolButtons[1].position.y - toolButtons[0].position.y) / 2 : 50
            if let i = toolButtons.firstIndex(where: { hypot($0.position.x - p.x, $0.position.y - p.y) < hitR }) {
                selectTool(Tool(rawValue: i)!); continue
            }
            if driveButton.xScale > 0.5, driveButton.contains(p) { driveAway(); continue }
            if tool == .paint, let k = paintPots.firstIndex(where: { hypot($0.position.x - p.x, $0.position.y - p.y) < 44 }) {
                paint(Self.bodyColors[k])
                bounceAt = t; Sfx.pop(); Sfx.say("Ooh, pretty!")
                Burst.emit(.sparkles, at: CGPoint(x: car.position.x, y: car.position.y + body.size.height * 0.5), in: self, count: 14)
                continue
            }
            if let g = guide, g.contains(scenePoint: p, in: self) { g.poke(); continue }
            if p.y > size.height * 0.02, abs(p.x) < size.width * 0.4, !body.contains(car.convert(p, from: self)) {
                if backplate != nil { flashLamps() } else { setGarage(open: !garageOpen) }
                continue
            }
            tapStart[touch] = (p, t)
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
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches {
            // a quick, still tap on the car makes it honk / giggle / burp
            if let st = tapStart[touch], t - st.1 < 0.3, hypot(touch.location(in: self).x - st.0.x, touch.location(in: self).y - st.0.y) < 10,
               body.contains(car.convert(st.0, from: self)), state == .washing {
                bounceAt = t
                let funny: [() -> Void] = [{ Sfx.toot() }, { SoundEngine.shared.play(.burp) }, { Sfx.giggle() }, { Sfx.boing() }]
                funny.randomElement()?()
            }
            tapStart[touch] = nil
            fingers[touch] = nil
        }
    }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { for t in touches { fingers[t] = nil } }

    private func driveAway() {
        guard state == .washing else { return }
        state = .leaving
        Sfx.toot(); Sfx.say("Beep beep! Bye bye!")
        guide?.react(.wave, hold: 1.5)
        driveButton.run(.scale(to: 0, duration: 0.2))
        drips.forEach { $0.removeFromParent() }; drips = []
        car.run(.sequence([.moveBy(x: 0, y: 20, duration: 0.15), .moveBy(x: 0, y: -20, duration: 0.15),
                           .moveTo(x: size.width * 1.2, duration: 1.2), .run { [weak self] in
            guard let self else { return }
            self.setGarage(open: false)
        }, .wait(forDuration: 1.0), .run { [weak self] in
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
