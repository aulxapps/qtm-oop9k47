import SpriteKit
import UIKit

/// Plays a Phase 5 reaction (Logic/Phase5Polish.swift) on the node the child just acted on. The node always comes
/// back exactly to where it was; a newer reaction replaces an older one (never stacks). Reduce Motion: nothing moves,
/// a soft highlight fades in and out round the node instead. Never blocks touches (actions only).
extension SKNode {
    func phase5React(_ gameID: String?) {
        guard let id = gameID, let r = Phase5Polish.reactions[id] else { return }
        Phase5Reactions.play(r, on: self)
    }
}

enum Phase5Reactions {
    private static var gate = Phase5Polish.EffectGate()
    private static let key = "phase5"

    static func play(_ r: Phase5Polish.Reaction, on node: SKNode) {
        if CalmMotion.enabled { glow(r, round: node); return }
        // settle any earlier reaction first, so the base pose is the resting one
        if let base = node.userData?["phase5Base"] as? [CGFloat], base.count == 5 {
            node.removeAction(forKey: key)
            if node.physicsBody?.isDynamic != true { node.position = CGPoint(x: base[0], y: base[1]) }
            node.zRotation = base[2]; node.xScale = base[3]; node.yScale = base[4]
        }
        let base = (p: node.position, rot: node.zRotation, sx: node.xScale, sy: node.yScale)
        // a moving physics thing (a swimming fish) reacts in place: tilt and squash only, so it never snaps back
        let inPlace = node.physicsBody?.isDynamic == true
        if node.userData == nil { node.userData = [:] }
        node.userData?["phase5Base"] = [base.p.x, base.p.y, base.rot, base.sx, base.sy]
        let flipTime = r.extra == .flip ? 0.22 : 0
        let move = SKAction.customAction(withDuration: r.duration + flipTime) { n, e in
            let t = Double(e)
            var flip: CGFloat = 1
            if flipTime > 0, t < flipTime { flip = max(0.05, abs(CGFloat(cos(t / flipTime * .pi)))) }   // 100 % → 5 % → 100 %
            let q = Phase5Polish.pose(r, at: t - flipTime)
            if !inPlace { n.position = CGPoint(x: base.p.x + q.dx, y: base.p.y + q.dy) }
            n.zRotation = base.rot + CGFloat(q.rot)
            n.xScale = base.sx * q.sx * flip
            n.yScale = base.sy * q.sy
        }
        let settle = SKAction.run {
            if !inPlace { node.position = base.p }
            node.zRotation = base.rot; node.xScale = base.sx; node.yScale = base.sy
            node.userData?["phase5Base"] = nil
        }
        node.run(.sequence([move, settle]), withKey: key)
        switch r.extra {
        case .bubbles: puffs(from: node, count: 3, rise: 26, fall: false, length: r.duration)
        case .droplets: puffs(from: node, count: 3, rise: 18, fall: true, length: r.duration)
        case .none, .flip: break
        }
    }

    /// Three little round bubbles (or water drops that rise 18 pt and fall back), capped by the effects gate.
    private static func puffs(from node: SKNode, count: Int, rise: CGFloat, fall: Bool, length: Double) {
        guard let scene = node.scene, let parent = node.parent,
              gate.allow(at: CACurrentMediaTime(), length: length) else { return }       // dropped, never queued
        let f = node.calculateAccumulatedFrame()
        let top = parent.convert(CGPoint(x: f.midX, y: f.maxY), to: scene)
        for k in 0..<count {
            let d = SKShapeNode(circleOfRadius: 5 + CGFloat(k))
            d.fillColor = UIColor(red: 0.78, green: 0.92, blue: 1, alpha: 0.85); d.strokeColor = .white; d.lineWidth = 1.5
            d.position = CGPoint(x: top.x + CGFloat(k - 1) * 14, y: top.y - 6); d.zPosition = 90; d.alpha = 0
            scene.addChild(d)
            let up = SKAction.moveBy(x: 0, y: rise, duration: length / (fall ? 2 : 1))
            let path: SKAction = fall ? .sequence([up, up.reversed()]) : up
            d.run(.sequence([.wait(forDuration: 0.05 * Double(k)), .fadeIn(withDuration: 0.05), .group([path, .sequence([.wait(forDuration: length * 0.6), .fadeOut(withDuration: length * 0.4)])]), .removeFromParent()]))
        }
    }

    /// Calm: a soft white highlight round the node fades in and out (calmFade each way); nothing moves.
    private static func glow(_ r: Phase5Polish.Reaction, round node: SKNode) {
        guard let parent = node.parent else { return }
        parent.childNode(withName: "phase5Glow")?.removeFromParent()
        let f = node.calculateAccumulatedFrame()
        guard f.width > 1, f.height > 1 else { return }
        let ring = SKShapeNode(rect: f.insetBy(dx: -6, dy: -6), cornerRadius: min(f.width, f.height) * 0.2)
        ring.name = "phase5Glow"; ring.strokeColor = UIColor.white.withAlphaComponent(0.9); ring.lineWidth = 4
        ring.fillColor = UIColor.white.withAlphaComponent(0.12); ring.zPosition = node.zPosition - 0.5; ring.alpha = 0
        parent.addChild(ring)
        ring.run(.sequence([.fadeIn(withDuration: r.calmFade), .fadeOut(withDuration: r.calmFade), .removeFromParent()]))
    }
}
