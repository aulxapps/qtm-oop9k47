import SpriteKit
import UIKit

/// Gentle, bounded world effects for the phase 1 game worlds (ChatGPT review): weather, stars, bubbles and a soft glow.
/// Drawn shapes in OOPSY pastels (no art files, no black or red), at most `cap` nodes per effect, every node removes itself.
/// Under Reduce Motion nothing falls or drifts: the band gets a brief soft tint instead.
enum WorldFX {
    enum Kind: String, CaseIterable { case rain, snow, sun, wind, stars, bubbles, hearts }

    static let cap = 18
    static let colours: [Kind: UIColor] = [
        .rain: UIColor(red: 0.60, green: 0.80, blue: 1.00, alpha: 0.9),
        .snow: UIColor(red: 1.00, green: 1.00, blue: 1.00, alpha: 0.95),
        .sun: UIColor(red: 1.00, green: 0.90, blue: 0.55, alpha: 0.55),
        .wind: UIColor(red: 0.93, green: 0.98, blue: 0.96, alpha: 0.9),
        .stars: UIColor(red: 1.00, green: 0.95, blue: 0.70, alpha: 0.95),
        .bubbles: UIColor(red: 0.78, green: 0.93, blue: 1.00, alpha: 0.8),
        .hearts: UIColor(red: 1.00, green: 0.78, blue: 0.86, alpha: 0.9),
    ]

    /// Plays `kind` over `band` in `node` for about `seconds`.
    static func play(_ kind: Kind, in node: SKNode, band: CGRect, seconds: TimeInterval = 1.6) {
        guard band.width > 20, band.height > 20 else { return }
        let c = colours[kind] ?? .white
        if CalmMotion.enabled {
            let tint = SKShapeNode(rect: band, cornerRadius: 24); tint.fillColor = c.withAlphaComponent(0.18); tint.strokeColor = .clear
            tint.alpha = 0; node.addChild(tint)
            tint.run(.sequence([.fadeIn(withDuration: 0.2), .wait(forDuration: 0.5), .fadeOut(withDuration: 0.3), .removeFromParent()]))
            return
        }
        let x = { CGFloat.random(in: band.minX...band.maxX) }, y = { CGFloat.random(in: band.minY...band.maxY) }
        switch kind {
        case .rain:
            for i in 0..<cap {
                let d = SKShapeNode(rectOf: CGSize(width: 4, height: 16), cornerRadius: 2); d.fillColor = c; d.strokeColor = .clear
                d.position = CGPoint(x: x(), y: band.maxY); d.alpha = 0; node.addChild(d)
                d.run(.sequence([.wait(forDuration: Double(i) * seconds / Double(cap) * 0.6), .fadeIn(withDuration: 0.08),
                                 .moveBy(x: -10, y: -band.height, duration: 0.7), .removeFromParent()]))
            }
        case .snow:
            for i in 0..<cap {
                let d = SKShapeNode(circleOfRadius: CGFloat.random(in: 3...6)); d.fillColor = c; d.strokeColor = .clear
                d.position = CGPoint(x: x(), y: band.maxY); d.alpha = 0; node.addChild(d)
                d.run(.sequence([.wait(forDuration: Double(i) * seconds / Double(cap) * 0.6), .fadeIn(withDuration: 0.2),
                                 .group([.moveBy(x: CGFloat.random(in: -24...24), y: -band.height, duration: 1.6),
                                         .sequence([.wait(forDuration: 1.2), .fadeOut(withDuration: 0.4)])]), .removeFromParent()]))
            }
        case .sun:
            let r = min(band.width, band.height) * 0.45
            let glow = SKShapeNode(circleOfRadius: r); glow.fillColor = c; glow.strokeColor = .clear; glow.glowWidth = 12
            glow.position = CGPoint(x: band.midX, y: band.midY); glow.alpha = 0; glow.setScale(0.6); node.addChild(glow)
            glow.run(.sequence([.group([.fadeIn(withDuration: 0.3), .scale(to: 1.05, duration: 0.6)]), .wait(forDuration: seconds - 0.9),
                                .fadeOut(withDuration: 0.4), .removeFromParent()]))
        case .wind:
            for i in 0..<6 {
                let p = CGMutablePath(); p.move(to: .zero); p.addCurve(to: CGPoint(x: 90, y: 0), control1: CGPoint(x: 30, y: 18), control2: CGPoint(x: 60, y: -18))
                let s = SKShapeNode(path: p); s.strokeColor = c; s.lineWidth = 5; s.lineCap = .round
                s.position = CGPoint(x: band.minX - 90, y: band.minY + band.height * CGFloat(i + 1) / 7); s.alpha = 0; node.addChild(s)
                s.run(.sequence([.wait(forDuration: Double(i) * 0.12), .fadeIn(withDuration: 0.1),
                                 .moveBy(x: band.width + 180, y: 0, duration: 1.1), .removeFromParent()]))
            }
        case .stars, .bubbles, .hearts:
            for i in 0..<12 {
                let d: SKShapeNode
                switch kind {
                case .stars: d = SKShapeNode(path: star(5)); d.fillColor = c
                case .hearts: d = SKShapeNode(path: heart(7)); d.fillColor = c
                default: d = SKShapeNode(circleOfRadius: CGFloat.random(in: 5...11)); d.fillColor = c.withAlphaComponent(0.35); d.strokeColor = c; d.lineWidth = 2
                }
                if kind != .bubbles { d.strokeColor = .clear }
                d.position = kind == .bubbles ? CGPoint(x: x(), y: band.minY) : CGPoint(x: x(), y: y()); d.alpha = 0; d.setScale(0.4); node.addChild(d)
                let move: SKAction = kind == .bubbles ? .moveBy(x: CGFloat.random(in: -16...16), y: band.height * 0.8, duration: 1.4) : .wait(forDuration: 0.6)
                d.run(.sequence([.wait(forDuration: Double(i) * 0.07), .group([.fadeIn(withDuration: 0.2), .scale(to: 1, duration: 0.3), move]),
                                 .fadeOut(withDuration: 0.4), .removeFromParent()]))
            }
        }
    }

    static func star(_ r: CGFloat) -> CGPath {
        let p = CGMutablePath()
        for k in 0..<10 {
            let a = CGFloat(k) * .pi / 5 + .pi / 2, rr = k % 2 == 0 ? r : r * 0.45
            let pt = CGPoint(x: cos(a) * rr, y: sin(a) * rr); if k == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
        }
        p.closeSubpath(); return p
    }
    static func heart(_ r: CGFloat) -> CGPath {
        let p = CGMutablePath(); p.move(to: CGPoint(x: 0, y: -r))
        p.addCurve(to: CGPoint(x: 0, y: r * 0.6), control1: CGPoint(x: r * 1.6, y: 0), control2: CGPoint(x: r * 0.6, y: r * 1.3))
        p.addCurve(to: CGPoint(x: 0, y: -r), control1: CGPoint(x: -r * 0.6, y: r * 1.3), control2: CGPoint(x: -r * 1.6, y: 0))
        p.closeSubpath(); return p
    }

    // MARK: A shelf of collected things (the trip's answers stay visible)

    /// Centres of `count` slots stacked bottom-up in a column (the trip's collected answers).
    static func shelfSlots(in r: CGRect, count: Int) -> [CGPoint] {
        guard count > 0 else { return [] }
        let h = r.height / CGFloat(count)
        return (0..<count).map { CGPoint(x: r.midX, y: r.minY + h * (CGFloat($0) + 0.5)) }
    }
    static func shelfSide(in r: CGRect, count: Int) -> CGFloat { max(0, min(r.width * 0.8, r.height / CGFloat(max(1, count)) * 0.82, 110)) }
}
