import SpriteKit
import UIKit

// Reusable interactive-object engine shared by many games (letter-house interiors, Number Island,
// Animal Kingdom, Dinosaur Nursery, Ocean Paradise, Shape Factory, Colour Lab …).
// Objects can be dragged and flung with real physics, and each has a behaviour:
// creatures hop and react, flyers loop around, floaters drift up, swimmers wander, eaters eat food
// dropped at their mouth, eggs hatch after a few taps, tappers make an effect. Targets are drop zones
// (boats, blueprints, carriages, bowls) that accept matching objects and count them.

enum TapEffect { case drum, chime, glow, erupt, pop, honk }

enum PlayBehaviour {
    case toy            // drag / throw, rotates
    case ball           // extra bouncy
    case creature       // hops around, faces where it goes
    case eater          // creature that eats food dropped near its mouth
    case food           // can be eaten
    case flyer          // hovers; after a fling it flies a loop
    case floater        // drifts upward gently
    case swimmer        // wanders in zero gravity (ocean)
    case egg(taps: Int, hatchInto: String)
    case tapper(TapEffect)
    case fixed          // decoration you can tap but not move
}

final class PlayObject: SKSpriteNode {
    let word: String
    var art: String
    var behaviour: PlayBehaviour
    var tags: Set<String>
    var holder: UITouch?
    var holdStart: TimeInterval = 0
    var moved: CGFloat = 0
    var nextHop: TimeInterval = .random(in: 1...4)
    var flightStart: TimeInterval = -1
    var hover = CGPoint.zero
    var taps = 0
    var facing: CGFloat = 1
    var baseSize: CGFloat
    var wanderTarget = CGPoint.zero
    var reactAt: TimeInterval = -9
    /// Object-specific reaction (AlphabetLoop.Motion), blended into the per-frame update so it never fights
    /// physics, facing or squash.
    var motion: AlphabetLoop.Motion = .none
    var motionAt: TimeInterval = -9
    var motionBaseRotation: CGFloat = 0
    weak var inTarget: PlayTarget?
    /// Supplied animation frames (same canvas as the main sprite): obj_<word>_blink / _open.
    var baseTexture: SKTexture?
    var blinkTexture: SKTexture?
    var openTexture: SKTexture?
    var nextBlink: TimeInterval = .random(in: 2...5)
    /// Measured anchors from object_anchors.json (unit coords, top-left origin).
    var mouthAnchor: CGPoint?
    var feedRadius: CGFloat = 0.55

    init(word: String, art: String, behaviour: PlayBehaviour, size: CGFloat, tags: Set<String> = []) {
        self.word = word; self.art = art; self.behaviour = behaviour; self.tags = tags; baseSize = size
        let tex = PlayObject.texture(word: word, art: art)
        let ar = tex.size().width / max(1, tex.size().height)
        super.init(texture: tex, color: .clear, size: CGSize(width: size * min(1.4, ar), height: size / max(1, ar)))
        baseTexture = tex
        blinkTexture = ArtLoader.texture(PlayObject.slug(word) + "_blink")
        openTexture = ArtLoader.texture(PlayObject.slug(word) + "_open")
        if let a = ObjectAnchors.shared[word] { mouthAnchor = a.mouth; feedRadius = a.feedRadius ?? feedRadius }
        configurePhysics()
    }
    /// Object with an explicit texture (letter blocks, shape pieces, marbles…).
    init(word: String, texture tex: SKTexture, behaviour: PlayBehaviour, size: CGFloat, tags: Set<String> = []) {
        self.word = word; self.art = word; self.behaviour = behaviour; self.tags = tags; baseSize = size
        super.init(texture: tex, color: .clear, size: CGSize(width: size, height: size))
        configurePhysics()
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    /// Supplied artwork is looked up by WORD: "obj_apple", "obj_ice_cream" (spaces → "_", apostrophes and
    /// hyphens removed). Falls back to the interim cartoon/emoji texture (development only).
    static func slug(_ word: String) -> String {
        "obj_" + word.lowercased().replacingOccurrences(of: " ", with: "_").replacingOccurrences(of: "'", with: "").replacingOccurrences(of: "-", with: "")
    }
    static func texture(word: String, art: String) -> SKTexture {
        ArtLoader.texture(slug(word)) ?? FXTexture.cartoon(art, size: 220)
    }
    static func texture(for art: String) -> SKTexture { FXTexture.cartoon(art, size: 220) }

    func configurePhysics() {
        let b = SKPhysicsBody(circleOfRadius: min(size.width, size.height) * 0.42)
        b.restitution = 0.35; b.friction = 0.6; b.linearDamping = 0.4; b.angularDamping = 1.2
        b.mass = 0.2
        switch behaviour {
        case .ball: b.restitution = 0.78; b.linearDamping = 0.15
        case .creature, .eater: b.allowsRotation = false; b.restitution = 0.15
        case .flyer, .floater, .swimmer: b.affectedByGravity = false; b.allowsRotation = false; b.linearDamping = 1.5
        case .fixed, .egg: b.isDynamic = false          // eggs stay in the nest until they hatch
        default: break
        }
        physicsBody = b
    }

    var isCreature: Bool { switch behaviour { case .creature, .eater, .swimmer: return true; default: return false } }
    var isFood: Bool { if case .food = behaviour { return true }; return false }
    var mouth: CGPoint { PlayRules.mouth(position: position, size: size, anchor: mouthAnchor, facing: facing) }
    var feedDistance: CGFloat { abs(size.width) * feedRadius }
}

/// A drop zone. `accepts` decides which objects count; contents are remembered in order.
final class PlayTarget: SKNode {
    let rect: CGRect
    var accepts: (PlayObject) -> Bool
    var capacity: Int
    private(set) var contents: [PlayObject] = []
    var snapPoints: [CGPoint] = []          // optional fixed slots (blueprints, carriages)

    init(rect: CGRect, capacity: Int = 99, accepts: @escaping (PlayObject) -> Bool = { _ in true }) {
        self.rect = rect; self.capacity = capacity; self.accepts = accepts
        super.init()
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    var isFull: Bool { contents.count >= capacity }
    func add(_ o: PlayObject) { if !contents.contains(o) { contents.append(o); o.inTarget = self } }
    func remove(_ o: PlayObject) { contents.removeAll { $0 === o }; if o.inTarget === self { o.inTarget = nil } }
    func clear() { contents.forEach { $0.inTarget = nil }; contents = [] }
}

protocol PlaygroundDelegate: AnyObject {
    func playgroundTapped(_ o: PlayObject)
    func playgroundDropped(_ o: PlayObject, into target: PlayTarget)
    func playgroundRemoved(_ o: PlayObject, from target: PlayTarget)
    func playgroundFed(_ food: PlayObject, to eater: PlayObject)
    func playgroundHatched(_ o: PlayObject)
}
extension PlaygroundDelegate {
    func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {}
    func playgroundRemoved(_ o: PlayObject, from target: PlayTarget) {}
    func playgroundFed(_ food: PlayObject, to eater: PlayObject) {}
    func playgroundHatched(_ o: PlayObject) {}
}

final class Playground: SKNode {
    let area: CGRect
    private(set) var objects: [PlayObject] = []
    private(set) var targets: [PlayTarget] = []
    weak var delegate: PlaygroundDelegate?
    var respawnFood = true
    var speaksWords = true
    var letter: Character?
    private var t: TimeInterval = 0

    init(area: CGRect) {
        self.area = area
        super.init()
        physicsBody = SKPhysicsBody(edgeLoopFrom: area)
        physicsBody?.friction = 0.6
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    @discardableResult
    func add(_ o: PlayObject, at p: CGPoint) -> PlayObject {
        o.position = p
        o.hover = p
        o.wanderTarget = p
        o.zPosition = 10 + CGFloat(objects.count)
        addChild(o); objects.append(o)
        o.setScale(0.01)
        o.run(.sequence([.scale(to: 1.15, duration: 0.18), .scale(to: 1, duration: 0.1)]))
        return o
    }

    func remove(_ o: PlayObject) {
        targets.forEach { $0.remove(o) }
        objects.removeAll { $0 === o }
        o.removeFromParent()
    }

    func addTarget(_ tg: PlayTarget) { targets.append(tg); addChild(tg) }

    /// Takes an object out of play but leaves it in the scene, so the caller can animate it away (eaten, flushed).
    func release(_ o: PlayObject) {
        targets.forEach { $0.remove(o) }
        objects.removeAll { $0 === o }
        o.holder = nil
    }

    // MARK: Touch (points in this node's coordinate space)

    func touchBegan(_ touch: UITouch, at p: CGPoint) -> Bool {
        guard let o = objects.reversed().first(where: { obj in
            if obj.holder != nil { return false }
            return hypot(obj.position.x - p.x, obj.position.y - p.y) < max(obj.size.width, obj.size.height) * 0.6
        }) else { return false }
        o.holder = touch; o.holdStart = t; o.moved = 0
        o.zPosition = 100
        if case .fixed = o.behaviour {} else {
            // shared tactile pick-up: a quick squash-and-stretch pop, then held a little bigger
            o.run(CalmMotion.enabled ? .scale(to: 1.12, duration: 0.1)
                  : .sequence([.scaleX(to: 1.22, y: 0.94, duration: 0.06), .scaleX(to: 1.08, y: 1.18, duration: 0.07), .scale(to: 1.12, duration: 0.08)]), withKey: "grab")
        }
        Haptics.tap()
        return true
    }

    func touchMoved(_ touch: UITouch, at p: CGPoint) {
        guard let o = objects.first(where: { $0.holder === touch }) else { return }
        o.moved += 1
        if case .fixed = o.behaviour { return }
        let d = CGVector(dx: p.x - o.position.x, dy: p.y - o.position.y)
        o.physicsBody?.velocity = CGVector(dx: d.dx * 14, dy: d.dy * 14)
        if abs(d.dx) > 2 { o.facing = d.dx > 0 ? 1 : -1 }
        // shared tactile drag: the object leans into the direction it is pulled (gentle, capped), like a real toy
        if !CalmMotion.enabled { o.zRotation += (max(-0.28, min(0.28, -d.dx * 0.012)) - o.zRotation) * 0.35 }
    }

    func touchEnded(_ touch: UITouch, at p: CGPoint) {
        guard let o = objects.first(where: { $0.holder === touch }) else { return }
        o.holder = nil
        o.removeAction(forKey: "grab")
        // shared tactile let-go: a soft landing squash; creatures straighten up (toys keep their physics spin)
        o.run(CalmMotion.enabled ? .scale(to: 1, duration: 0.12)
              : .sequence([.scaleX(to: 1.12, y: 0.9, duration: 0.07), .scaleX(to: 0.97, y: 1.04, duration: 0.07), .scale(to: 1, duration: 0.08)]))
        switch o.behaviour {
        case .creature, .eater, .swimmer: o.run(.rotate(toAngle: 0, duration: 0.15, shortestUnitArc: true))   // animals stand upright again
        default: break                                                    // toys/food keep their physics spin; decorations keep their pose
        }
        o.zPosition = 10
        let wasTap = PlayRules.isTap(moves: o.moved, heldFor: t - o.holdStart)
        if wasTap { tap(o); return }
        o.hover = o.position
        if case .flyer = o.behaviour { o.flightStart = t; SoundEngine.shared.play(.whoosh) }
        // dropped on a food-eater?
        if o.isFood, let eater = objects.first(where: { if case .eater = $0.behaviour { return PlayRules.canFeed(food: o.position, mouth: $0.mouth, feedDistance: $0.feedDistance) }; return false }) {
            feed(o, to: eater); return
        }
        // dropped into / out of a target?
        if let old = o.inTarget, !old.rect.contains(o.position) { old.remove(o); delegate?.playgroundRemoved(o, from: old) }
        if let tg = targets.first(where: { $0.rect.contains(o.position) && $0.accepts(o) && !$0.isFull && o.inTarget !== $0 }) {
            tg.add(o)
            if tg.snapPoints.count >= tg.contents.count {
                let sp = tg.snapPoints[tg.contents.count - 1]
                o.physicsBody?.isDynamic = false
                o.run(.move(to: sp, duration: 0.15))
                Sfx.place()
            }
            delegate?.playgroundDropped(o, into: tg)
        }
    }

    /// The same result as a finger dropping `o` into `tg` (VoiceOver actions and switch control use this): it moves
    /// there, snaps if the target has a free snap point, and the scene hears playgroundDropped. False when refused.
    @discardableResult
    func place(_ o: PlayObject, into tg: PlayTarget) -> Bool {
        guard objects.contains(where: { $0 === o }), o.holder == nil, tg.accepts(o), !tg.isFull, o.inTarget !== tg else { return false }
        if let old = o.inTarget { old.remove(o); delegate?.playgroundRemoved(o, from: old) }
        let centre = CGPoint(x: tg.rect.midX, y: tg.rect.midY)
        o.position = centre; o.hover = centre; o.physicsBody?.velocity = .zero
        tg.add(o)
        if tg.snapPoints.count >= tg.contents.count {
            o.physicsBody?.isDynamic = false
            o.run(.move(to: tg.snapPoints[tg.contents.count - 1], duration: 0.15))
            Sfx.place()
        }
        delegate?.playgroundDropped(o, into: tg)
        return true
    }

    /// A cancelled touch (incoming call, Control Centre, notification, system gesture) releases the object exactly
    /// like a normal let-go, minus the tap/feed/drop: back to normal size and layer, resting where it is.
    func touchCancelled(_ touch: UITouch) {
        guard let o = objects.first(where: { $0.holder === touch }) else { return }
        o.holder = nil
        o.removeAction(forKey: "grab")
        o.run(.scale(to: 1, duration: 0.12))
        o.zPosition = 10
        o.hover = o.position
        o.physicsBody?.velocity = .zero
    }

    /// Releases everything (room closing, app going to the background).
    func cancelAllTouches() { for o in objects where o.holder != nil { if let h = o.holder { touchCancelled(h) } } }

    // MARK: Behaviours

    func tap(_ o: PlayObject) {
        o.reactAt = t
        switch o.behaviour {
        case .creature, .eater, .swimmer:
            o.physicsBody?.applyImpulse(CGVector(dx: 0, dy: 60 * (o.physicsBody?.mass ?? 0.2) * 9))
            Sfx.giggle()
        case .flyer:
            o.flightStart = t; o.hover = o.position; SoundEngine.shared.play(.whoosh)
        case .floater:
            o.physicsBody?.applyImpulse(CGVector(dx: CGFloat.random(in: -20...20), dy: 30))
            Sfx.fx(.bubbles)
        case .egg(let n, let into):
            o.taps += 1
            o.run(.sequence([.rotate(toAngle: 0.25, duration: 0.06), .rotate(toAngle: -0.25, duration: 0.08), .rotate(toAngle: 0, duration: 0.06)]))
            if o.taps >= n { hatch(o, into: into) } else {
                Sfx.fx(.eggTap)
                // shared egg stages: the shell cracks on the last tap before hatching (obj_<word>_cracked, if bundled)
                if o.taps == n - 1, let cracked = ArtLoader.texture("obj_\(o.word)_cracked") { o.texture = cracked; o.baseTexture = cracked }
                Burst.emit(.sparkles, at: o.position, in: self, count: CalmMotion.enabled ? 0 : 4)
            }
            return
        case .tapper(let fx):
            switch fx {
            case .drum: Sfx.drum(); Burst.emit(.notes, at: o.position, in: self, count: 8)
            case .chime: Sfx.chime(Int.random(in: 72...88)); Burst.emit(.sparkles, at: o.position, in: self, count: 10)
            case .glow: Sfx.sparkle(); Burst.emit(.sparkles, at: o.position, in: self, count: 16)
            case .erupt: Sfx.boing(); Burst.emit(.stars, at: CGPoint(x: o.position.x, y: o.position.y + o.size.height * 0.4), in: self, count: 22)
            case .pop: Sfx.pop(); Burst.emit(.bubbles, at: o.position, in: self, count: 10)
            case .honk: Sfx.toot()
            }
        default:
            o.physicsBody?.applyImpulse(CGVector(dx: CGFloat.random(in: -15...15), dy: 25))
            Sfx.boing()
        }
        if speaksWords {
            if let l = letter { Phonics.shared.word(o.word, letter: l) } else { Phonics.shared.say(o.word) }
        }
        delegate?.playgroundTapped(o)
    }

    /// Starts an object-specific reaction (see AlphabetLoop.reactions).
    func react(_ o: PlayObject, _ requested: AlphabetLoop.Motion) {
        let m = CalmMotion.adjust(requested)
        o.motionBaseRotation = PlayRules.restRotation(activeMotion: o.motion, motionActive: o.motion != .none && t - o.motionAt < 0.6,
                                                     currentRotation: o.zRotation, previousRest: o.motionBaseRotation)
        o.motion = m; o.motionAt = t
    }

    func feed(_ food: PlayObject, to eater: PlayObject) {
        food.physicsBody = nil
        food.holder = nil
        targets.forEach { $0.remove(food) }
        objects.removeAll { $0 === food }
        eater.reactAt = t
        food.run(.sequence([.group([.move(to: eater.mouth, duration: 0.18), .scale(to: 0.2, duration: 0.18)]), .removeFromParent()]))
        eater.run(.sequence([.scaleY(to: 0.85, duration: 0.08), .scaleY(to: 1.1, duration: 0.1), .scaleY(to: 1, duration: 0.08),
                             .scaleY(to: 0.9, duration: 0.08), .scaleY(to: 1, duration: 0.08)]))
        SoundEngine.shared.play(.chomp)
        Burst.emit(.hearts, at: eater.position, in: self, count: 8)
        delegate?.playgroundFed(food, to: eater)
        if respawnFood {
            let word = food.word, art = food.art, sz = food.baseSize, tags = food.tags
            run(.sequence([.wait(forDuration: 1.6), .run { [weak self] in
                guard let self else { return }
                let p = CGPoint(x: CGFloat.random(in: self.area.minX + sz...self.area.maxX - sz), y: self.area.maxY - sz)
                self.add(PlayObject(word: word, art: art, behaviour: .food, size: sz, tags: tags), at: p)
            }]))
        }
    }

    /// Stand-in → bundled baby art. Dinosaur babies were showing emoji stand-ins although obj_baby_* art is bundled.
    static let hatchWords: [String: String] = ["🐥": "chick", "🦕": "baby_longneck", "🦖": "baby_trex"]
    private func hatch(_ o: PlayObject, into art: String) {
        Sfx.fx(.eggHatch)
        Burst.emit(.stars, at: o.position, in: self, count: 20)
        o.art = art
        // supplied baby art by name (the E-room egg hatches into "obj_chick"); interim cartoon only in development
        o.texture = ArtLoader.texture(PlayObject.slug(Self.hatchWords[art] ?? art)) ?? PlayObject.texture(for: art)
        o.baseTexture = o.texture; o.blinkTexture = nil; o.openTexture = nil
        o.behaviour = .eater          // babies are hungry!
        o.configurePhysics()
        o.run(.sequence([.scale(to: 1.3, duration: 0.15), .scale(to: 1, duration: 0.15)]))
        delegate?.playgroundHatched(o)
    }

    // MARK: Frame

    func update(_ dt: TimeInterval) {
        t += dt
        let foods = objects.filter(\.isFood)
        for o in objects {
            if let open = o.openTexture, case .eater = o.behaviour {
                let near = foods.contains { $0.holder != nil && PlayRules.canFeed(food: $0.position, mouth: o.mouth, feedDistance: o.feedDistance * PlayRules.openMouthFactor) }
                o.texture = near ? open : o.baseTexture
            }
            if let blink = o.blinkTexture, o.texture === o.baseTexture, t > o.nextBlink {
                o.texture = blink
                o.nextBlink = t + .random(in: 2.5...5.5)
                o.run(.sequence([.wait(forDuration: 0.14), .run { [weak o] in if o?.texture === blink { o?.texture = o?.baseTexture } }]))
            }
        }
        for o in objects where o.holder == nil {
            guard let b = o.physicsBody else { continue }
            if let back = PlayRules.rescue(position: o.position, area: area, halfSize: min(abs(o.size.width), abs(o.size.height)) / 2) {
                o.position = back; o.hover = back; b.velocity = .zero; b.angularVelocity = 0
                o.run(.sequence([.scale(to: 1.15, duration: 0.1), .scale(to: 1, duration: 0.12)]))
            }
            switch o.behaviour {
            case .creature, .eater:
                if t > o.nextHop, b.isDynamic {
                    o.nextHop = t + .random(in: 2...5)
                    if Bool.random() { o.facing *= -1 }
                    b.applyImpulse(CGVector(dx: o.facing * 22 * b.mass * 9, dy: 40 * b.mass * 9))
                }
                o.xScale = abs(o.xScale) * (o.facing >= 0 ? 1 : -1)
            case .flyer:
                if o.flightStart >= 0, t - o.flightStart < 3.5 {
                    let k = t - o.flightStart
                    let c = CGPoint(x: area.midX, y: area.midY + area.height * 0.1)
                    let goal = CGPoint(x: c.x + CGFloat(sin(k * 1.8)) * area.width * 0.36, y: c.y + CGFloat(sin(k * 3.6)) * area.height * 0.18)
                    b.velocity = CGVector(dx: (goal.x - o.position.x) * 4, dy: (goal.y - o.position.y) * 4)
                    o.hover = goal
                } else {
                    o.flightStart = -1
                    let goal = CGPoint(x: o.hover.x, y: o.hover.y + CGFloat(sin(t * 2)) * 8)
                    b.velocity = CGVector(dx: (goal.x - o.position.x) * 3, dy: (goal.y - o.position.y) * 3)
                }
                o.zRotation = max(-0.5, min(0.5, b.velocity.dx / 1200)) * (o.facing >= 0 ? 1 : -1) * 0.6
                if abs(b.velocity.dx) > 20 { o.facing = b.velocity.dx > 0 ? 1 : -1 }
                o.xScale = abs(o.xScale) * (o.facing >= 0 ? 1 : -1)
            case .floater:
                b.applyForce(CGVector(dx: CGFloat(sin(t + Double(o.hash % 7))) * 2, dy: 6))
            case .swimmer:
                if hypot(o.wanderTarget.x - o.position.x, o.wanderTarget.y - o.position.y) < 30 || Int.random(in: 0..<240) == 0 {
                    o.wanderTarget = CGPoint(x: .random(in: area.minX + 60...area.maxX - 60), y: .random(in: area.minY + 60...area.maxY - 60))
                }
                let d = CGVector(dx: o.wanderTarget.x - o.position.x, dy: o.wanderTarget.y - o.position.y)
                let len = max(1, hypot(d.dx, d.dy))
                b.velocity = CGVector(dx: b.velocity.dx * 0.95 + d.dx / len * 6, dy: b.velocity.dy * 0.95 + d.dy / len * 6)
                if abs(b.velocity.dx) > 8 { o.facing = b.velocity.dx > 0 ? 1 : -1 }
                o.xScale = abs(o.xScale) * (o.facing >= 0 ? 1 : -1)
                o.position.y += CGFloat(sin(t * 3 + Double(o.hash % 5))) * 0.3
            default: break
            }
            // squash on reaction, combined with the object's own reaction motion
            let squashing = t - o.reactAt < 1.2
            var ys: CGFloat = squashing ? 1 + Reaction.at((t - o.reactAt) / 0.7).squash : 1
            let mk = CGFloat((t - o.motionAt) / 0.6)
            if o.motion != .none {
                let sign: CGFloat = o.xScale < 0 ? -1 : 1
                if mk < 1 {
                    let bump = sin(.pi * mk)
                    switch o.motion {
                    case .hop: ys *= 1 + 0.25 * bump
                    case .stretch: ys *= 1 + 0.28 * bump; o.xScale = sign * (1 - 0.1 * bump)
                    case .wiggle: o.zRotation = o.motionBaseRotation + 0.22 * sin(mk * 4 * .pi) * (1 - mk)
                    case .shake: o.zRotation = o.motionBaseRotation + 0.08 * sin(mk * 12 * .pi) * (1 - mk)
                    case .spin: o.zRotation = o.motionBaseRotation + 2 * .pi * (1 - pow(1 - mk, 3))
                    case .flip: o.xScale = abs(o.xScale) > 0 ? cos(2 * .pi * mk) * (o.facing >= 0 ? 1 : -1) : o.xScale
                    case .snap: o.xScale = sign * (1 + 0.12 * sin(mk * 6 * .pi) * (1 - mk))
                    case .none: break
                    }
                    o.yScale = ys
                } else {
                    o.xScale = (o.facing >= 0 ? 1 : -1); o.yScale = ys
                    if [.wiggle, .shake, .spin].contains(o.motion) { o.zRotation = o.motionBaseRotation }
                    o.motion = .none
                }
            } else if squashing { o.yScale = ys }
            else if o.isCreature, !CalmMotion.enabled { o.yScale = PlayRules.breath(t: t, seed: o.hash) }   // gentle idle breathing
        }
    }
}

/// Base scene for games built on a Playground filling the screen (minus a top/bottom band).
class PlaygroundScene: WonderScene, PlaygroundDelegate {
    /// This game's own signature sound for its main action (see RouteSound); the choice and steps kits play it.
    var routeSound: RouteSound { .none }
    var playground: Playground!
    var built = false
    private var owned: [UITouch: Bool] = [:]

    override func didMove(to view: SKView) {
        super.didMove(to: view)
        anchorPoint = CGPoint(x: 0.5, y: 0.5)
        if !built, size.width > 10 { rebuild() }
    }

    override func didChangeSize(_ oldSize: CGSize) { if built { refitForWindowChange() } }

    // MARK: VoiceOver (default for free-play playground games; kit and custom scenes override)
    /// The things on screen, once each, in a stable order, so VoiceOver can name and play with every one of them.
    var accessibleObjects: [PlayObject] {
        var seen = Set<String>()
        return (playground?.objects ?? []).filter { seen.insert($0.word).inserted }.sorted { $0.word < $1.word }
    }
    override var accessibilitySummary: String {
        let names = accessibleObjects.map(\.word)
        return names.isEmpty ? "Play area" : "Play area with " + names.joined(separator: ", ") + "."
    }
    override var accessibilityActionNames: [String] { accessibleObjects.map { "Play with " + $0.word } }
    override func performAccessibilityAction(_ name: String) {
        guard name.hasPrefix("Play with "), let o = accessibleObjects.first(where: { "Play with " + $0.word == name }) else { return }
        playground.tap(o)                                    // the same reaction as a finger tap (sound, wiggle, game rules)
    }

    private func rebuild() {
        removeAllChildren(); removeAllActions(); physicsWorld.removeAllJoints()
        physicsWorld.gravity = CGVector(dx: 0, dy: -6)
        let b = CGRect(x: -size.width / 2, y: -size.height / 2 + 20, width: size.width, height: size.height - 110)
        playground = Playground(area: b)
        playground.delegate = self
        playground.zPosition = 10
        addChild(playground)          // at the scene origin, so scene and playground coordinates are the same
        setUp()
        built = true
        markLaidOut()
        afterSetUp()
        GamePropsWelcome.present(in: self)       // the game's two props say hello once, then leave
    }

    /// Subclasses add backgrounds, objects and targets here (playground is ready, not yet in the scene).
    func setUp() {}
    func afterSetUp() {}
    // Delegate hooks (implemented here so subclasses can override them).
    func playgroundTapped(_ o: PlayObject) {}
    func playgroundDropped(_ o: PlayObject, into target: PlayTarget) {}
    func playgroundRemoved(_ o: PlayObject, from target: PlayTarget) {}
    func playgroundFed(_ food: PlayObject, to eater: PlayObject) {}
    func playgroundHatched(_ o: PlayObject) {}

    override func tick(_ dt: TimeInterval) {
        playground?.update(dt); step(dt)
        if reactsOnQuietPlay, playsSinceLine >= 12, CACurrentMediaTime() - lastPlayAt > 2.5 { playsSinceLine = 0; RouteAudio.shared.react() }   // a run of play, then quiet
    }
    /// RouteAudio: after a good run of play (12 touches), once the child pauses, the game may say one of its own rare
    /// reaction lines (RouteAudio decides: cap, spacing, never over another voice). The Choice/Steps kits turn this off
    /// and speak the game's reaction at a finished trip / finished make instead.
    var reactsOnQuietPlay: Bool { true }
    private var playsSinceLine = 0
    private var lastPlayAt: TimeInterval = 0
    /// Counts touches a scene handles itself (without passing them to super.touchesBegan) towards the run of play.
    final func notePlay(_ n: Int = 1) { playsSinceLine += n; lastPlayAt = CACurrentMediaTime() }
    func step(_ dt: TimeInterval) {}

    /// Subclasses may claim a touch first (buttons, tools); return true to stop it reaching objects.
    func handleTap(at p: CGPoint) -> Bool { false }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        notePlay(touches.count)
        for touch in touches {
            let sp = touch.location(in: self)
            if handleTap(at: sp) { continue }
            owned[touch] = playground.touchBegan(touch, at: touch.location(in: playground))
            if owned[touch] == false { emptyTap(at: sp) }
        }
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches where owned[touch] == true { playground.touchMoved(touch, at: touch.location(in: playground)) }
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches { if owned[touch] == true { playground.touchEnded(touch, at: touch.location(in: playground)) }; owned[touch] = nil }
    }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        for touch in touches { playground.touchCancelled(touch); owned[touch] = nil }
    }

    func emptyTap(at p: CGPoint) { Burst.emit(.sparkles, at: p, in: self, count: 5); Sfx.pop() }

    // Helpers
    func backdrop(_ name: String, top: UIColor, bottom: UIColor) {
        if let tex = ArtLoader.texture(name) {
            let n = SKSpriteNode(texture: tex)
            let k = max(size.width / tex.size().width, size.height / tex.size().height)
            n.size = CGSize(width: tex.size().width * k, height: tex.size().height * k); n.zPosition = -100
            addChild(n)
        } else {
            let n = SKSpriteNode(texture: AlphabetVillageScene.gradient([bottom, top], size: CGSize(width: 8, height: 256)))
            n.size = size; n.zPosition = -100
            addChild(n)
        }
    }

    func label(_ text: String, size fs: CGFloat, at p: CGPoint, color: UIColor = UIColor(red: 0.45, green: 0.33, blue: 0.70, alpha: 1)) -> SKLabelNode {
        let l = SKLabelNode(fontNamed: "AvenirNext-Heavy")
        l.text = text; l.fontSize = fs; l.fontColor = color
        l.verticalAlignmentMode = .center; l.position = p; l.zPosition = 200
        addChild(l)
        return l
    }

    func zone(_ r: CGRect, color: UIColor, corner: CGFloat = 30) -> SKShapeNode {
        let s = SKShapeNode(rect: r, cornerRadius: corner)
        s.fillColor = color; s.strokeColor = .white; s.lineWidth = 6; s.zPosition = 2
        playground.addChild(s)
        return s
    }
}

/// Per-object anchors measured on the supplied cut-outs (PoopMachine/Art/Objects/object_anchors.json).
final class ObjectAnchors {
    struct Entry: Decodable { let mouth: [CGFloat]?; let feedRadius: CGFloat? }
    struct Anchor { let mouth: CGPoint?; let feedRadius: CGFloat? }
    static let shared = ObjectAnchors()
    private var table: [String: Anchor] = [:]
    private init() {
        guard let p = Bundle.main.path(forResource: "object_anchors", ofType: "json"),
              let d = FileManager.default.contents(atPath: p),
              let raw = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return }
        for (k, v) in raw where !k.hasPrefix("_") {
            guard let obj = try? JSONSerialization.data(withJSONObject: v),
                  let e = try? JSONDecoder().decode(Entry.self, from: obj) else { continue }
            let m = e.mouth.flatMap { $0.count == 2 ? CGPoint(x: $0[0], y: $0[1]) : nil }
            table[k] = Anchor(mouth: m, feedRadius: e.feedRadius)
        }
    }
    subscript(word: String) -> Anchor? { table[word.lowercased()] }
}
