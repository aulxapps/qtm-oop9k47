import SpriteKit
import UIKit

/// LEARN · `buildARobot` · Build a Robot. Plans in Logic/BuildARobotGame.swift; steps, tray, big button, pacing, progress
/// and VoiceOver come from StepsGameScene. Follow the plan: bring the parts, tighten the bolts, switch the robot on.
final class BuildARobotScene: StepsGameScene {
    override var routeSound: RouteSound { .robot }   // buildARobot: its own sound for its main action
    override var plans: [[MakeStep]] { BuildARobotGame.plans }
    override var standIns: [String: String] { BuildARobotGame.standIns }
    override var tripsKey: String { "buildARobot.rounds" }
    override var backdropArt: String { "robot_bg" }
    override var welcomeLine: String { "Let's build a robot!" }
    override var doneLine: String { "Beep boop! Hello, friend!" }
    override var heroArt: [(art: String, standIn: String)] { [("robot_walker", "🤖"), ("robot_roller", "🤖"), ("robot_helper", "🤖")] }
    override func line(for step: MakeStep) -> String { BuildARobotGame.lines[step.id] ?? "" }
    override func actionIcon(for step: MakeStep, side: CGFloat) -> SKNode {
        guard let key = BuildARobotGame.tools[step.id] else { return super.actionIcon(for: step, side: side) }
        return PlayArt.sprite("robot_\(key)", standIn: BuildARobotGame.toolStandIns[key] ?? "⭐", side: side)
    }
    /// The robot is a faint outline (the plan) until it is switched on.
    override func buildHero(_ node: SKNode, in rect: CGRect) {
        super.buildHero(node, in: rect)
        node.childNode(withName: "main")?.alpha = game.finished ? 1 : 0.22
    }
}
