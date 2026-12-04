import XCTest

/// Native QA for `constructionParadise` (developer switch only): the house plan, then the common checks.
final class ConstructionParadiseUITests: GameUITestCase {
    override var gameID: String { "constructionParadise" }
    override var world: String { "fun" }
    func testBuildTheHouse() { snap("site"); playSteps([3, -3, 2, -2]) }                 // reviewer: house fully visible, then the tower plan
    func testInterruptionRotationAndReturnToFun() { trayPoints(3)[0].press(forDuration: 0.3, thenDragTo: at(0.2, 0.6)); interruptRotateAndReturn() }
}
