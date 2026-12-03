import SpriteKit

/// Reusable character built from a supplied ChatGPT character sheet (one cut-out image per pose).
/// Gives every scene the same behaviour engine: breathing idle, jelly reactions, expression swaps,
/// falls asleep when ignored, wakes up when tapped, and hops toward points of interest.
final class CharacterNode: SKNode {
    enum Pose: String, CaseIterable {
        case front, threequarter, side, back, side2, front2, wave, laugh, surprised, sleepy, shy
    }

    let name_: String
    private let body: SKSpriteNode
    private var textures: [Pose: SKTexture] = [:]
    private(set) var pose: Pose = .front
    private var reactStart: TimeInterval = -9
    private var lastAttention: TimeInterval = 0
    private var time: TimeInterval = 0
    private var restingPose: Pose = .front
    var height: CGFloat { didSet { applySize() } }

    /// `character` is the asset prefix, e.g. "panda" → panda_front.png, panda_laugh.png …
    init(character: String, height: CGFloat) {
        name_ = character
        self.height = height
        for p in Pose.allCases { if let t = ArtLoader.texture("\(character)_\(p.rawValue)") { textures[p] = t } }
        body = SKSpriteNode(texture: textures[.front])
        body.anchorPoint = CGPoint(x: 0.5, y: 0)
        super.init()
        let shadow = SKSpriteNode.glow(color: UIColor(red: 0.45, green: 0.3, blue: 0.4, alpha: 1), radius: 10)
        shadow.blendMode = .alpha
        shadow.alpha = 0.22
        shadow.name = "shadow"
        shadow.zPosition = -1
        addChild(shadow)
        addChild(body)
        applySize()
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    static func available(_ character: String) -> Bool { ArtLoader.exists("\(character)_front") }

    private func applySize() {
        guard let t = body.texture else { return }
        let s = t.size()
        body.size = CGSize(width: s.width / s.height * height, height: height)
        if let sh = childNode(withName: "shadow") as? SKSpriteNode {
            sh.size = CGSize(width: body.size.width * 0.8, height: height * 0.08)
        }
    }

    func set(_ p: Pose) {
        guard p != pose, let t = textures[p] ?? textures[.front] else { return }
        pose = p
        body.texture = t
        applySize()
    }

    /// Play a reaction: swap expression, hop, then settle back to the resting pose.
    func react(_ p: Pose, hold: TimeInterval = 1.2) {
        lastAttention = time
        reactStart = time
        set(p)
        removeAction(forKey: "settle")
        run(.sequence([.wait(forDuration: hold), .run { [weak self] in
            guard let self else { return }
            self.set(self.restingPose)
        }]), withKey: "settle")
    }

    /// Any tap on the character: wake up if sleeping, otherwise giggle.
    func poke() {
        if pose == .sleepy { react(.surprised, hold: 0.9); Sfx.boing(); return }
        react([.laugh, .wave, .shy].randomElement()!, hold: 1.1)
        Sfx.giggle()
    }

    func noteAttention() { lastAttention = time }

    func contains(scenePoint p: CGPoint, in scene: SKScene) -> Bool {
        body.contains(scene.convert(p, to: self))
    }

    func update(_ dt: TimeInterval) {
        time += dt
        let rx = Reaction.at((time - reactStart) / 0.75)
        let breathe = 0.016 * CGFloat(sin(time * 2.2))
        let sway = 0.018 * CGFloat(sin(time * 1.3))
        body.position = CGPoint(x: 0, y: rx.jump * height * 0.22)
        JellyWarp.apply(to: body, squash: rx.squash + breathe, sway: sway)
        if let sh = childNode(withName: "shadow") { sh.setScale(1 - 0.3 * rx.jump); sh.alpha = 0.22 * (1 - 0.5 * rx.jump) }
        // Gets sleepy after 25 s of being ignored.
        if pose != .sleepy, time - lastAttention > 25, action(forKey: "settle") == nil { set(.sleepy) }
    }
}
