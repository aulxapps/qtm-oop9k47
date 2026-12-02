import SwiftUI

/// Shown every few cards once the free trial is over (and nothing is purchased): a fun "more games
/// are waiting" card. The locked games orbit a big wobbly padlock. Toddlers can still tap for sparkles
/// and notes; a bouncing hand points grown-ups to the parent lock. No purchase UI here: buying only
/// happens behind the parental gate.
final class LockedTeaserGame: MiniGame {
    private let orbiters = ["🦖", "🚀", "🎆", "🐳", "🎹", "🦁", "🔤", "🔢", "🧸", "🎈", "👾", "🐙"]
    private var spoke = false

    override var wantsMusic: Bool { false }
    override var funnyWords: [String] { [] }
    override var idleHintPoint: CGPoint { CGPoint(x: width - 60, y: 80) }

    override func update(_ dt: Double) {
        if !spoke, time > 0.8 {
            spoke = true
            FunnyVoice.shared.teach("More games are waiting! Ask a grown-up!")
        }
    }

    override func touchBegan(id: Int, at p: CGPoint) {
        sparkles(at: p, count: 10, color: .yellow, spread: 220)
    }

    override func draw(_ ctx: GraphicsContext) {
        let c = CGPoint(x: width / 2, y: height * 0.46)
        let R = min(width, height) * 0.36
        for (k, e) in orbiters.enumerated() {
            let a = time * 0.5 + Double(k) / Double(orbiters.count) * 2 * .pi
            let p = CGPoint(x: c.x + CGFloat(cos(a)) * R, y: c.y + CGFloat(sin(a)) * R * 0.75)
            ctx.fill(Paths.circle(p, 34), with: .color(.white.opacity(0.85)))
            ctx.emoji(e, at: p, size: 44, rotation: sin(time * 2 + Double(k)) * 0.2)
        }
        // Padlock
        let wob = sin(time * 3) * 0.08
        var l = ctx
        l.translateBy(x: c.x, y: c.y)
        l.rotate(by: .radians(wob))
        let body = CGRect(x: -70, y: -20, width: 140, height: 110)
        var shackle = Path()
        shackle.addArc(center: CGPoint(x: 0, y: -20), radius: 46, startAngle: .degrees(180), endAngle: .degrees(0), clockwise: false)
        l.stroke(shackle, with: .color(Color(white: 0.75)), style: StrokeStyle(lineWidth: 18, lineCap: .round))
        l.fill(Path(roundedRect: body, cornerRadius: 22), with: .linearGradient(Gradient(colors: [Color.yellow, Color.orange]),
                                                                                startPoint: CGPoint(x: 0, y: body.minY), endPoint: CGPoint(x: 0, y: body.maxY)))
        l.stroke(Path(roundedRect: body, cornerRadius: 22), with: .color(.white), lineWidth: 5)
        l.cuteFace(at: CGPoint(x: 0, y: 36), radius: 40, laughing: false, blink: time.truncatingRemainder(dividingBy: 3) < 0.15)

        ctx.bubbleText("More games!", at: CGPoint(x: width / 2, y: height * 0.17), size: 42, color: .yellow, rotation: sin(time * 2) * 0.05)
        // Point at the parent lock in the top corner
        let bob = CGFloat(sin(time * 6)) * 10
        ctx.emoji("👆", at: CGPoint(x: width - 60, y: 130 + bob), size: 54)
    }
}
