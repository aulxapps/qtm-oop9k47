import XCTest
@testable import PoopMachine

/// Phase 2 of the ChatGPT review: the 15 flagship games get a stronger feel and one clear "wow" beat
/// (art/review/chatgpt_game_review/phase2_flagships.txt; art/handoff/phase2_flagships.json; scripts/check_flagship_polish.py).
final class FlagshipPolishTests: XCTestCase {
    func testTheWonderMachineLightsOneLightPerMarbleAndPartiesAtTen() {
        XCTAssertEqual(WonderMachineLogic.lit(0), 0)
        for n in 1...WonderMachineLogic.goal { XCTAssertEqual(WonderMachineLogic.lit(n), n, "marble \(n) lights its own light") }
        XCTAssertEqual(WonderMachineLogic.lit(WonderMachineLogic.goal + 3), WonderMachineLogic.goal, "never more lights than the rim has")
        XCTAssertFalse(WonderMachineLogic.isParty(WonderMachineLogic.goal - 1))
        XCTAssertTrue(WonderMachineLogic.isParty(WonderMachineLogic.goal))
        XCTAssertEqual(WonderMachineLogic.revealHold, 2, accuracy: 0.01, "the reveal is held long enough to enjoy")
        XCTAssertTrue(WonderMachineLogic.prizeShare > 0.15 && WonderMachineLogic.prizeShare < 0.3)
    }
}
