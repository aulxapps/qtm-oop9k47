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

extension FlagshipPolishTests {
    func testTheDragonMovesTheWayEachCareFeelsAndCelebratesTheDay() {
        XCTAssertEqual(DragonCare.motion(.feed), .munch)
        XCTAssertEqual(DragonCare.motion(.play), .jump)
        XCTAssertEqual(DragonCare.motion(.tidy), .nod)
        XCTAssertEqual(DragonCare.motion(.rest), .none, "the nap has its own breathing, not a care move")
        let cares = Set(DragonCare.Care.allCases.filter { $0 != .rest }.map(DragonCare.motion))
        XCTAssertEqual(cares.count, 3, "feeding, playing and tidying each look different")
        for day in 0..<4 {
            XCTAssertEqual(DragonCare.order(day: day)[2], .tidy)
            XCTAssertEqual(DragonCare.order(day: day)[3], .rest)
        }
        XCTAssertFalse(DragonCare.isDayWow(step: 2)); XCTAssertTrue(DragonCare.isDayWow(step: 3), "the wow comes with the third heart, before the nap")
        XCTAssertEqual(DragonCare.breath, 1.02, accuracy: 0.001)
    }
}

extension FlagshipPolishTests {
    func testTheBakeryShowsOffTheTreatAndSteamsOnlyNearTheEnd() {
        XCTAssertFalse(BakeryGame.Polish.steams(bake: 0.5), "no steam early in the bake")
        XCTAssertTrue(BakeryGame.Polish.steams(bake: 0.8))
        XCTAssertFalse(BakeryGame.Polish.steams(bake: 1.0), "the steam stops when the treat is done")
        XCTAssertEqual(BakeryGame.Polish.hold, 2, accuracy: 0.01)
        XCTAssertEqual(BakeryGame.Polish.revealShare, 0.35, accuracy: 0.001)
        XCTAssertLessThanOrEqual(BakeryGame.Polish.glide, 0.5, "ingredients glide in quickly")
    }
}

extension FlagshipPolishTests {
    func testAFinishedMakeIsShownOffInsideTheFinishPause() {
        XCTAssertLessThanOrEqual(StepsGame.showcaseHold, StepsGame.finishPause, "the showcase never delays the next plan")
        XCTAssertGreaterThanOrEqual(StepsGame.showcaseHold, 1.5, "long enough to enjoy")
    }
}

extension FlagshipPolishTests {
    func testTheTrainPuffsFasterWhenItGoesFasterAndNeverWhenStopped() {
        XCTAssertNil(TrainPolish.puffInterval(speed: 0), "no steam from a stopped train")
        let slow = TrainPolish.puffInterval(speed: 0.4)!, fast = TrainPolish.puffInterval(speed: 1.1)!
        XCTAssertGreaterThan(slow, fast, "a faster train chuffs more often")
        XCTAssertGreaterThanOrEqual(fast, 0.4, "never a flood of steam")
        XCTAssertEqual(TrainPolish.tapPuffs, 3)
        XCTAssertEqual(TrainPolish.arrivalHold, 2, accuracy: 0.01)
    }
}

extension FlagshipPolishTests {
    func testTheStoryHeroIsOnEveryPageAndTheEndIsCelebrated() {
        for story in StoryBook.stories {
            for page in story.pages { XCTAssertTrue(page.cast.contains { $0.word == StoryBook.hero }, "\(story.id): the hero is on every page to react") }
            XCTAssertEqual(story.pages.last?.goal, .theEnd)
        }
        XCTAssertEqual(StoryBook.hintPulses, 2)
        XCTAssertEqual(StoryBook.endBounces, 2)
        XCTAssertEqual(StoryBook.heroReaction.first, .hop)
    }
}
