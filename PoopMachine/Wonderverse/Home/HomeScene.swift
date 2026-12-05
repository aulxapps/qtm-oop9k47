import SpriteKit
import SwiftUI
import CoreMotion
import CoreImage

/// The approved "Magical Playroom" homepage, built from the supplied artwork:
/// repaired background + cut-out characters, with jelly idles, tap reactions, twinkling lights,
/// light beams, dust motes, a swinging balloon, tilt parallax and zoom-through doors.
final class HomeScene: WonderScene {
    var onEnterWorld: ((World) -> Void)?

    private let world = SKNode()
    private let plate = SKSpriteNode()
    private var nodes: [String: SKSpriteNode] = [:]
    private var shadows: [String: SKSpriteNode] = [:]
    private var offsets: [String: CGPoint] = [:]
    private var reactAt: [String: TimeInterval] = [:]
    private var bulbGlows: [SKSpriteNode] = []
    private var starGlows: [SKSpriteNode] = []
    private var beams: [SKSpriteNode] = []
    private var motes: [(node: SKSpriteNode, x: CGFloat, y: CGFloat, speed: CGFloat, phase: CGFloat)] = []
    private var doorGlow: [World: SKSpriteNode] = [:]
    private let ropes = SKShapeNode()
    private let holdRing = SKShapeNode()
    private let fade = SKSpriteNode(color: .white, size: .zero)
    private var holdStart: TimeInterval?
    private var holdTouch: UITouch?
    private var doorBoost: [World: TimeInterval] = [:]
    private var zooming = false

    private var tall = false
    private var ext: CGFloat = 0
    private var PH: CGFloat = HomeLayout.canvas.height
    private var s: CGFloat = 1
    private var basePos = CGPoint.zero

    private let motion = CMMotionManager()
    private var par = CGPoint.zero, parTarget = CGPoint.zero

    private struct Behaviour {
        var breathe: CGFloat, bf: Double, sway: CGFloat, sf: Double, ph: Double
        var jumpH: CGFloat, anchor: CGFloat, dur: Double
        var bob: (Double) -> CGFloat
        var shadow: (x: CGFloat, w: CGFloat)?
    }

    private let behaviour: [String: Behaviour] = [
        "poop": Behaviour(breathe: 0.018, bf: 2.6, sway: 0.03, sf: 1.5, ph: 0, jumpH: 140, anchor: 0.64, dur: 0.8,
                          bob: { t in CGFloat(sin(t * 1.7)) * 14 }, shadow: nil),
        "panda": Behaviour(breathe: 0.014, bf: 2.1, sway: 0.018, sf: 1.2, ph: 1, jumpH: 120, anchor: 1, dur: 0.75,
                           bob: { _ in 0 }, shadow: (0.5, 0.36)),
        "dino": Behaviour(breathe: 0.02, bf: 2.4, sway: 0.019, sf: 1.6, ph: 2, jumpH: 150, anchor: 1, dur: 0.75,
                          bob: { t in -abs(CGFloat(sin(t * 2.3))) * 8 }, shadow: (0.52, 0.42)),
        "monkey": Behaviour(breathe: 0.016, bf: 2.3, sway: 0.02, sf: 2.2, ph: 3, jumpH: 120, anchor: 1, dur: 0.75,
                            bob: { t in let b = (t * 2.2).truncatingRemainder(dividingBy: 1); return b < 0.18 ? -CGFloat(sin(b / 0.18 * .pi)) * 8 : 0 },
                            shadow: (0.45, 0.4)),
    ]
    private let characters = ["poop", "dino", "panda", "monkey"]
    /// Tap priority (front-most first).
    private let hitOrder = ["monkey", "panda", "dino", "poop", "grownups", "title", "basket", "balloon"]

    // MARK: Setup

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        backgroundColor = UIColor(red: 0.98, green: 0.93, blue: 0.90, alpha: 1)
        if world.parent == nil { build() }
        relayout()
        if motion.isDeviceMotionAvailable {
            motion.deviceMotionUpdateInterval = 1.0 / 30
            motion.startDeviceMotionUpdates()
        }
    }

    override func willMove(from view: SKView) {
        super.willMove(from: view)
        motion.stopDeviceMotionUpdates()
    }

    override func didChangeSize(_ oldSize: CGSize) {
        if world.parent != nil { relayout() }
    }

    /// Blurred extension of the plate, shown only where a window shape leaves margins around the approved art
    /// (landscape, iPad / iPhone Duo inner display, narrow Split View). Not part of `world`, so it never parallaxes.
    private let backdrop = SKEffectNode()
    private let backdropPlate = SKSpriteNode()

    private func build() {
        backdrop.filter = CIFilter(name: "CIGaussianBlur", parameters: [kCIInputRadiusKey: 28])
        backdrop.shouldEnableEffects = true
        backdrop.zPosition = -10
        backdropPlate.anchorPoint = CGPoint(x: 0.5, y: 0.5)
        backdropPlate.color = UIColor(red: 1, green: 0.97, blue: 0.93, alpha: 1); backdropPlate.colorBlendFactor = 0.18
        backdrop.addChild(backdropPlate)
        addChild(backdrop)
        addChild(world)
        plate.anchorPoint = .zero
        plate.zPosition = 0
        world.addChild(plate)

        let z: [String: CGFloat] = ["balloon": 10, "basket": 9, "title": 20, "grownups": 21, "poop": 30, "dino": 40, "panda": 41, "monkey": 42]
        for (name, rect) in HomeLayout.sprites {
            guard let tex = ArtLoader.texture("home_\(name)") else { continue }
            let n = SKSpriteNode(texture: tex, size: rect.size)
            switch name {
            case "title", "grownups": n.anchorPoint = CGPoint(x: 0.5, y: 0.5)
            case "balloon": n.anchorPoint = CGPoint(x: 0.5, y: 0.95)
            case "basket": n.anchorPoint = CGPoint(x: 0.5, y: 1)
            default: n.anchorPoint = .zero
            }
            n.zPosition = z[name] ?? 15
            world.addChild(n)
            nodes[name] = n
        }
        for name in ["panda", "dino", "monkey"] {
            let sh = SKSpriteNode(texture: FXTexture.glow)
            sh.color = UIColor(red: 0.48, green: 0.31, blue: 0.42, alpha: 1)
            sh.colorBlendFactor = 1
            sh.zPosition = 35
            world.addChild(sh)
            shadows[name] = sh
        }
        // Lights
        for b in HomeLayout.bulbs {
            let g = SKSpriteNode.glow(color: UIColor(red: 1, green: 0.89, blue: 0.59, alpha: 1), radius: 28)
            g.position = CGPoint(x: b[0], y: 0); g.zPosition = 5
            world.addChild(g); bulbGlows.append(g)
        }
        for st in HomeLayout.stars {
            let g = SKSpriteNode.glow(color: UIColor(red: 1, green: 0.93, blue: 0.63, alpha: 1), radius: st[2] * 1.3)
            g.zPosition = 6
            world.addChild(g); starGlows.append(g)
        }
        for (x, w) in [(110.0, 140.0), (200.0, 110.0), (300.0, 80.0)] {
            let b = SKSpriteNode(texture: FXTexture.beam)
            b.size = CGSize(width: w, height: 1400)
            b.anchorPoint = CGPoint(x: 0.5, y: 1)
            b.color = UIColor(red: 1, green: 0.96, blue: 0.84, alpha: 1); b.colorBlendFactor = 1
            b.blendMode = .add; b.zPosition = 4; b.zRotation = 0.42
            b.userData = NSMutableDictionary(dictionary: ["x": x])
            world.addChild(b); beams.append(b)
        }
        for w in World.allCases {
            let g = SKSpriteNode.glow(color: w == .learn ? UIColor(red: 1, green: 0.84, blue: 0.55, alpha: 1)
                                                         : UIColor(red: 1, green: 0.75, blue: 0.86, alpha: 1), radius: 520)
            g.zPosition = 7
            world.addChild(g); doorGlow[w] = g
        }
        for _ in 0..<46 {
            let m = SKSpriteNode.glow(color: UIColor(red: 1, green: 0.97, blue: 0.88, alpha: 1), radius: CGFloat.random(in: 3...7))
            m.zPosition = 60
            world.addChild(m)
            motes.append((m, .random(in: 0...1), .random(in: 0...1), .random(in: 0.15...0.65), .random(in: 0...7)))
        }
        ropes.strokeColor = UIColor(red: 0.59, green: 0.41, blue: 0.27, alpha: 0.9)
        ropes.lineWidth = 4; ropes.zPosition = 9
        world.addChild(ropes)
        holdRing.strokeColor = UIColor(red: 0.61, green: 0.48, blue: 0.84, alpha: 1)
        holdRing.lineWidth = 14; holdRing.lineCap = .round; holdRing.zPosition = 25
        world.addChild(holdRing)
        fade.anchorPoint = .zero; fade.alpha = 0; fade.zPosition = 1000
        addChild(fade)
    }

    /// Picks the background for the screen shape, fits it, and keeps edge sprites on screen.
    private func relayout() {
        let W = size.width, H = size.height
        guard W > 0, H > 0 else { return }
        tall = W / H < 0.58
        ext = tall ? HomeLayout.tallExtension : 0
        PH = HomeLayout.canvas.height + 2 * ext
        plate.texture = ArtLoader.texture(tall ? "home_plate_tall" : "home_plate")
        plate.size = CGSize(width: HomeLayout.canvas.width, height: PH)

        let PW = HomeLayout.canvas.width
        // One rule for every window shape (no device checks): cover the window, but never crop away more than
        // 28% of the art's width or 20% of its height. Wide or very narrow windows therefore show the whole
        // composition with a soft blurred extension of the plate in the margins.
        let cover = max(W / PW, H / PH), fit = min(W / PW, H / PH)
        s = max(fit, min(cover, W / (PW * 0.72), H / (PH * 0.80)))
        if s >= cover * 0.999 { s *= 1.03 }                 // 3% overscan for parallax when the plate fills the window
        let margins = PW * s < W - 1 || PH * s < H - 1
        backdrop.isHidden = !margins
        if margins {
            backdropPlate.texture = plate.texture
            backdropPlate.size = CGSize(width: PW * cover * 1.08, height: PH * cover * 1.08)
            backdrop.position = CGPoint(x: W / 2, y: H / 2)
            backdrop.shouldRasterize = false; backdrop.shouldRasterize = true   // re-render once per layout, not per frame
        }
        let ox = (W - PW * s) / 2
        let oyTop = (H - PH * s) * (tall || PW * s < W ? 0.5 : 0.3)   // wide windows crop top and bottom evenly
        basePos = CGPoint(x: ox, y: H - oyTop - PH * s)
        world.setScale(s)
        world.position = basePos
        fade.size = size

        let visL = -ox / s, visR = (W - ox) / s, visT = -oyTop / s - ext, visB = (H - oyTop) / s - ext
        offsets = [:]
        let pad: CGFloat = 20
        func clampX(_ keys: [String]) {
            let rects = keys.compactMap { HomeLayout.sprites[$0] }
            guard let l = rects.map(\.minX).min(), let r = rects.map(\.maxX).max() else { return }
            var d: CGFloat = 0
            if l < visL + pad { d = visL + pad - l } else if r > visR - pad { d = visR - pad - r }
            for k in keys { offsets[k, default: .zero].x = d }
        }
        clampX(["panda"]); clampX(["monkey"]); clampX(["grownups"]); clampX(["balloon", "basket"]); clampX(["title"])
        for k in ["title", "grownups"] {
            if let r = HomeLayout.sprites[k], r.minY < visT + pad { offsets[k, default: .zero].y = visT + pad - r.minY }
        }
        let bottom = ["panda", "dino", "monkey"].compactMap { HomeLayout.sprites[$0]?.maxY }.max() ?? 0
        if bottom > visB - 12 { for k in ["panda", "dino", "monkey"] { offsets[k, default: .zero].y = visB - 12 - bottom } }
    }

    /// Artwork coordinates (top-left origin, original canvas) → world node coordinates.
    private func P(_ x: CGFloat, _ yTop: CGFloat) -> CGPoint { CGPoint(x: x, y: PH - (yTop + ext)) }
    private func off(_ k: String) -> CGPoint { offsets[k] ?? .zero }

    // MARK: Frame

    override func tick(_ dt: TimeInterval) {
        if let a = motion.deviceMotion?.attitude {
            parTarget = CGPoint(x: max(-1, min(1, a.roll / 0.45)), y: max(-1, min(1, (a.pitch - 0.7) / 0.45)))
        }
        let calm = UIAccessibility.isReduceMotionEnabled          // Reduce Motion: no tilt parallax or drifting motes
        if calm { parTarget = .zero }
        for m in motes { m.node.isHidden = calm }
        par.x += (parTarget.x - par.x) * 0.06
        par.y += (parTarget.y - par.y) * 0.06
        if !zooming { world.position = CGPoint(x: basePos.x - par.x * 5, y: basePos.y + par.y * 4) }

        for name in characters { updateCharacter(name) }
        updateTitleAndButton()
        updateBalloon()
        updateLights()
    }

    private func updateCharacter(_ name: String) {
        guard let n = nodes[name], let r = HomeLayout.sprites[name], let b = behaviour[name] else { return }
        let o = off(name)
        let rx = Reaction.at((t - (reactAt[name] ?? -9)) / b.dur)
        let breathe = b.breathe * CGFloat(sin(t * b.bf + b.ph))
        let sway = b.sway * CGFloat(sin(t * b.sf + b.ph))
        let lift = rx.jump * b.jumpH - b.bob(t)
        var p = P(r.minX + o.x, r.maxY + o.y)
        p.x += par.x * 18; p.y += lift - par.y * 10
        n.position = p
        JellyWarp.apply(to: n, squash: rx.squash + breathe, sway: sway, anchorFromTop: b.anchor)
        if let sh = shadows[name], let spec = b.shadow {
            sh.position = P(r.minX + o.x + r.width * spec.x + par.x * 18, r.maxY + o.y - r.height * 0.03)
            sh.size = CGSize(width: r.width * spec.w * 2 * (1 - 0.25 * rx.jump), height: r.height * 0.09)
            sh.alpha = 0.22 * (1 - 0.55 * rx.jump)
        }
    }

    private func updateTitleAndButton() {
        if let n = nodes["title"], let r = HomeLayout.sprites["title"] {
            let p = (t - (reactAt["title"] ?? -9)) / 1.1
            let wob = (p >= 0 && p < 1.2) ? CGFloat(exp(-p * 3.2) * sin(p * 24)) * 0.06 : 0
            let o = off("title")
            n.position = P(r.midX + o.x + par.x * 22, r.midY + o.y - CGFloat(sin(t * 1.1)) * 8 + par.y * 12)
            n.xScale = 1 - wob * 0.8; n.yScale = 1 + wob
        }
        if let n = nodes["grownups"], let r = HomeLayout.sprites["grownups"] {
            let o = off("grownups")
            n.position = P(r.midX + o.x + par.x * 24, r.midY + o.y + CGFloat(sin(t * 1.3 + 1)) * 6 + par.y * 12)
            if let h = holdStart {
                let k = min(1, (t - h) / 3)
                let path = CGMutablePath()
                path.addArc(center: CGPoint(x: n.position.x, y: n.position.y + r.height * 0.08), radius: 104,
                            startAngle: .pi / 2, endAngle: .pi / 2 - CGFloat(k) * .pi * 2, clockwise: true)
                holdRing.path = path
                if k >= 1 {
                    holdStart = nil; holdTouch = nil; holdRing.path = nil
                    Haptics.success()
                    NotificationCenter.default.post(name: .wonderOpenParentGate, object: nil)
                }
            }
        }
    }

    private func rot(_ v: CGPoint, _ a: CGFloat) -> CGPoint { CGPoint(x: v.x * cos(a) - v.y * sin(a), y: v.x * sin(a) + v.y * cos(a)) }

    private func updateBalloon() {
        guard let b = nodes["balloon"], let k = nodes["basket"], let br = HomeLayout.sprites["balloon"], let kr = HomeLayout.sprites["basket"] else { return }
        let o = off("balloon")
        let p = (t - (reactAt["balloon"] ?? -9)) / 2.2
        let lift = (p >= 0 && p < 1) ? CGFloat(sin(p * .pi)) * 120 : 0
        let ang = CGFloat(sin(t * 0.8)) * 0.045
        let dy = CGFloat(sin(t * 0.6)) * 18 + lift
        var pivot = P(br.midX + o.x + par.x * 26, br.minY + br.height * 0.05)
        pivot.y += dy - par.y * 14
        b.position = pivot; b.zRotation = ang
        let hang = CGPoint(x: pivot.x + rot(CGPoint(x: 0, y: -br.height * 0.9), ang).x,
                           y: pivot.y + rot(CGPoint(x: 0, y: -br.height * 0.9), ang).y)
        let lag = CGFloat(sin(t * 0.8 - 0.6)) * 0.05
        let gap = CGPoint(x: kr.midX - br.midX, y: -(kr.minY - (br.minY + br.height * 0.95)))
        let g = rot(gap, lag)
        k.position = CGPoint(x: hang.x + g.x, y: hang.y + g.y); k.zRotation = lag
        let path = CGMutablePath()
        for side in [-1.0, 1.0] as [CGFloat] {
            let a = rot(CGPoint(x: side * br.width * 0.12, y: 0), ang)
            let c = rot(CGPoint(x: side * kr.width * 0.38, y: -kr.height * 0.12), lag)
            path.move(to: CGPoint(x: hang.x + a.x, y: hang.y + a.y))
            path.addLine(to: CGPoint(x: k.position.x + c.x, y: k.position.y + c.y))
        }
        ropes.path = path
    }

    private func updateLights() {
        let fb = max(0, 1 - (t - (doorBoost[.fun] ?? -9)) / 1.4)
        let lb = max(0, 1 - (t - (doorBoost[.learn] ?? -9)) / 1.4)
        for (i, g) in bulbGlows.enumerated() {
            let b = HomeLayout.bulbs[i]
            let ph = CGFloat((sin(t * 3.2 - Double(i) * 0.55) + 1) / 2)
            g.position = P(b[0], b[1])
            g.alpha = 0.10 + 0.30 * ph * ph + CGFloat(fb) * 0.5
            g.setScale(0.7 + 0.4 * ph + CGFloat(fb) * 0.6)
        }
        for (i, g) in starGlows.enumerated() {
            let st = HomeLayout.stars[i]
            let ph = CGFloat((sin(t * 1.9 + Double(i) * 1.7) + 1) / 2)
            g.position = P(st[0], st[1])
            g.alpha = 0.16 + 0.32 * ph
            g.setScale(1.1 + 0.5 * ph)
        }
        let ba = 0.10 + 0.05 * CGFloat(sin(t * 0.7))
        for bm in beams {
            let x = (bm.userData?["x"] as? Double) ?? 100
            bm.position = P(CGFloat(x), 180)
            bm.alpha = ba
        }
        doorGlow[.learn]?.position = P(HomeLayout.learnFocus.x, HomeLayout.learnFocus.y)
        doorGlow[.learn]?.alpha = 0.06 + 0.04 * CGFloat(sin(t * 1.3)) + CGFloat(lb) * 0.35
        doorGlow[.fun]?.position = P(HomeLayout.funFocus.x, HomeLayout.funFocus.y)
        doorGlow[.fun]?.alpha = 0.05 + 0.04 * CGFloat(sin(t * 1.5 + 1)) + CGFloat(fb) * 0.35
        let W = HomeLayout.canvas.width, Hh = HomeLayout.canvas.height * 0.78
        for m in motes {
            let x = (m.x * W + CGFloat(sin(t * Double(m.speed) + Double(m.phase))) * 60).truncatingRemainder(dividingBy: W)
            var yy = (m.y - CGFloat(t) * m.speed * 0.012).truncatingRemainder(dividingBy: 1)
            if yy < 0 { yy += 1 }
            m.node.position = P(x, yy * Hh)
            m.node.alpha = 0.25 + 0.25 * CGFloat(sin(t * 2 + Double(m.phase)))
        }
    }

    // MARK: Touch

    /// Touch → artwork coordinates (top-left origin of the original canvas).
    private func art(_ touch: UITouch) -> CGPoint {
        let p = touch.location(in: world)
        return CGPoint(x: p.x, y: PH - p.y - ext)
    }

    private func hit(_ name: String, _ a: CGPoint) -> Bool {
        guard let r = HomeLayout.sprites[name] else { return false }
        let o = name == "basket" ? off("balloon") : off(name)
        let rr = r.offsetBy(dx: o.x, dy: o.y)
        guard rr.contains(a) else { return false }
        guard let m = ArtLoader.mask("home_\(name)") else { return true }
        return m.isOpaque(u: (a.x - rr.minX) / rr.width, v: (a.y - rr.minY) / rr.height)
    }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        guard !zooming else { return }
        for touch in touches {
            let a = art(touch)
            let wp = touch.location(in: world)
            let bs = 1 / max(s, 0.01)
            guard let name = hitOrder.first(where: { hit($0, a) }) else {
                if HomeLayout.learnDoor.contains(a) { enter(.learn); return }
                if HomeLayout.funDoor.contains(a) { enter(.fun); return }
                Burst.emit(.sparkles, at: wp, in: world, count: 6, scale: bs)
                Sfx.pop()
                continue
            }
            switch name {
            case "poop": reactAt[name] = t; Sfx.boing(); run(.sequence([.wait(forDuration: 0.25), .run { Sfx.giggle() }])); Burst.emit(.stars, at: wp, in: world, count: 16, scale: bs)
            case "panda": reactAt[name] = t; Sfx.boing(); Burst.emit(.hearts, at: wp, in: world, count: 12, scale: bs)
            case "dino": reactAt[name] = t; Sfx.toot(); Burst.emit(.bubbles, at: wp, in: world, count: 12, scale: bs)
            case "monkey": reactAt[name] = t; Sfx.drum(); Burst.emit(.notes, at: wp, in: world, count: 10, scale: bs)
            case "title": reactAt[name] = t; Sfx.chime(); Burst.emit(.stars, at: wp, in: world, count: 18, scale: bs)
            case "balloon", "basket": reactAt["balloon"] = t; Sfx.whoosh()
            case "grownups": holdStart = t; holdTouch = touch; Sfx.click()
            default: break
            }
        }
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) { endHold(touches) }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { endHold(touches) }
    private func endHold(_ touches: Set<UITouch>) {
        if let h = holdTouch, touches.contains(h) { holdTouch = nil; holdStart = nil; holdRing.path = nil }
    }

    /// Glow, chime, then fly through the doorway and hand over to the library.
    private func enter(_ w: World) {
        zooming = true
        doorBoost[w] = t
        Sfx.chime(); Haptics.tap()
        Sfx.say(w.spoken)
        let f = w == .learn ? HomeLayout.learnFocus : HomeLayout.funFocus
        let fw = P(f.x, f.y)
        let focusOnScreen = CGPoint(x: world.position.x + fw.x * s, y: world.position.y + fw.y * s)
        let s2 = s * 3.4
        let target = CGPoint(x: focusOnScreen.x - fw.x * s2, y: focusOnScreen.y - fw.y * s2)
        let zoom = SKAction.group([.scale(to: s2, duration: 1.0), .move(to: target, duration: 1.0)])
        zoom.timingMode = .easeIn
        run(.sequence([.wait(forDuration: 0.25), .run { Sfx.whoosh() }]))
        fade.color = w == .learn ? UIColor(red: 1, green: 0.94, blue: 0.80, alpha: 1) : UIColor(red: 1, green: 0.88, blue: 0.93, alpha: 1)
        fade.run(.sequence([.wait(forDuration: 0.55), .fadeAlpha(to: 1, duration: 0.45)]))
        world.run(zoom) { [weak self] in self?.onEnterWorld?(w) }
    }
}

/// SwiftUI host for the homepage.
struct HomeView: View {
    @State private var scene: HomeScene = {
        let s = HomeScene(size: CGSize(width: 390, height: 844))
        s.scaleMode = .resizeFill
        return s
    }()

    var body: some View {
        SpriteView(scene: scene, preferredFramesPerSecond: 60, options: [.ignoresSiblingOrder])
            .ignoresSafeArea()
            .onAppear {
                scene.onEnterWorld = { w in AppNav.shared.open(w) }
            }
            .accessibilityLabel("OOPSY home. Oops! I’m Learning! Tap LEARN or FUN.")
            .accessibilityIdentifier("home")
            // The doors are drawn in SpriteKit, so VoiceOver gets explicit LEARN and FUN buttons.
            .overlay(alignment: .bottom) {
                HStack(spacing: 40) {
                    ForEach(World.allCases) { w in
                        Color.clear.frame(width: 44, height: 44)
                            .accessibilityElement()
                            .accessibilityLabel("\(w.title). \(w.subtitle)")
                            .accessibilityAddTraits(.isButton)
                            .accessibilityIdentifier("home.\(w.rawValue)")
                            .accessibilityAction { AppNav.shared.open(w) }
                    }
                }
                .allowsHitTesting(false)          // touch still goes to the artwork
                .padding(.bottom, 120)
            }
    }
}
