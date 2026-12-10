import XCTest
import CoreGraphics
@testable import PoopMachine

/// Phase 1 of the ChatGPT per-game review: in the ten learning games that felt like the same picture quiz, every right
/// answer visibly changes the game world (docs/CHATGPT_GAME_REVIEW.md; scripts/check_game_worlds.py).
final class GameWorldTests: XCTestCase {
    func testWorldColumnsSitBesideThePictureOnEveryWindow() {
        for (w, h) in [(320.0, 260.0), (390.0, 330.0), (844.0, 180.0), (1024.0, 600.0), (1366.0, 420.0), (300.0, 300.0)] {
            let prompt = CGRect(x: 10, y: 400, width: w, height: h)
            let pic = WorldSides.standardPicture(prompt)
            let s = WorldSides.compute(prompt: prompt, picture: pic)
            let picRect = CGRect(x: prompt.midX - pic / 2, y: prompt.minY, width: pic, height: prompt.height)
            XCTAssertFalse(s.left.intersects(picRect), "\(w)x\(h): left column over the picture")
            XCTAssertFalse(s.right.intersects(picRect), "\(w)x\(h): right column over the picture")
            XCTAssertTrue(prompt.contains(s.left) || s.left.width == 0)
            XCTAssertTrue(prompt.contains(s.right) || s.right.width == 0)
            XCTAssertEqual(s.left.width, s.right.width, accuracy: 0.001)
            XCTAssertLessThanOrEqual(WorldSides.item(in: s.left), s.left.width)
        }
    }

    func testSeedGrowsWithEveryRightAnswer() {
        for total in [3, 5, 8] {
            var last = SeedGame.growth(0, of: total)
            XCTAssertEqual(last.art, "seed")
            for k in 1...total {
                let g = SeedGame.growth(k, of: total)
                XCTAssertTrue(g.art != last.art || g.scale > last.scale, "total \(total): answer \(k) changed nothing")
                XCTAssertTrue(SeedGame.arts[g.art] != nil, g.art)
                last = g
            }
            XCTAssertEqual(last.art, "flower", "the last right answer finishes the flower")
            XCTAssertTrue(SeedGame.beeVisits(total, of: total))
            XCTAssertFalse(SeedGame.beeVisits(total - 1, of: total), "the bee only visits a finished flower")
        }
    }
}

extension GameWorldTests {
    func testEveryWeatherHappensWhenTheRightThingIsChosen() {
        for prompt in Set(WeatherGame.rounds.map(\.prompt)) {
            let fx = WeatherGame.effect[prompt].flatMap(WorldFX.Kind.init(rawValue:))
            XCTAssertNotNil(fx, "\(prompt) has no weather effect")
        }
        XCTAssertEqual(Set(WeatherGame.effect.values).count, 4, "sun, rain, snow and wind each look different")
    }

    func testTheShelfHoldsAWholeTripWithoutOverlap() {
        for (w, h) in [(60.0, 120.0), (90.0, 300.0), (200.0, 420.0)] {
            let r = CGRect(x: 0, y: 0, width: w, height: h)
            for n in [3, 4, 5] {
                let slots = WorldFX.shelfSlots(in: r, count: n), side = WorldFX.shelfSide(in: r, count: n)
                XCTAssertEqual(slots.count, n)
                for (a, b) in zip(slots, slots.dropFirst()) { XCTAssertGreaterThanOrEqual(b.y - a.y, side, "\(w)x\(h) n\(n): items overlap") }
                for p in slots { XCTAssertTrue(r.insetBy(dx: -0.5, dy: -0.5).contains(p)) }
            }
        }
    }
}

extension GameWorldTests {
    func testTheRocketPathHasAStopForEveryAnswer() {
        let r = CGRect(x: 0, y: 0, width: 90, height: 320)
        for total in [4, 5] {
            let path = WorldFX.shelfSlots(in: r, count: total + 1)
            XCTAssertEqual(path.count, total + 1, "a start plus one stop per right answer")
            XCTAssertEqual(Set(path.map(\.y)).count, path.count, "every answer moves the rocket")
            XCTAssertTrue(zip(path, path.dropFirst()).allSatisfy { $0.y < $1.y }, "the rocket only climbs")
        }
        XCTAssertEqual(Set(UniverseGame.rounds.map { $0.choices[$0.answer] }).subtracting(UniverseGame.arts.keys), [], "every find has its own art")
    }
}

extension GameWorldTests {
    func testEveryAnimalGoesHomeInItsOwnWay() {
        for r in WildlifeGame.rounds {
            XCTAssertNotNil(WildlifeGame.move[r.prompt], "\(r.prompt) has no way of going home")
            XCTAssertNotNil(WildlifeGame.arts[r.choices[r.answer]], "\(r.prompt)'s home has no art")
        }
        XCTAssertEqual(WildlifeGame.move["kangaroo"], .hop)
        XCTAssertEqual(WildlifeGame.move["wombat"], .dig)
        XCTAssertEqual(WildlifeGame.move["kookaburra"], .fly)
    }

    func testTheTankShowsFloatingAndSinking() {
        let both = Set(OceanLabGame.rounds.map(OceanLabGame.floats))
        XCTAssertEqual(both, [true, false], "a trip shows things floating and sinking")
        for r in OceanLabGame.rounds { XCTAssertEqual(OceanLabGame.floats(r), r.choices[r.answer] == "float", r.prompt) }
        XCTAssertTrue(OceanLabGame.surface > 0.3 && OceanLabGame.surface < 0.9)
    }
}

extension GameWorldTests {
    func testEveryFeelingGetsAKindResponse() {
        for r in FeelingsVillageGame.rounds {
            let face = r.choices[r.answer]
            XCTAssertNotNil(FeelingsVillageGame.response[face].flatMap(WorldFX.Kind.init(rawValue:)), "\(face) gets no response")
        }
        XCTAssertTrue(FeelingsVillageGame.comforted.contains("sad"), "a sad friend always gets a hug")
        XCTAssertFalse(FeelingsVillageGame.comforted.contains("happy"))
    }

    func testEveryPlaceAndEveryStoryHasArtForTheWorld() {
        for r in WorldGame.rounds {
            XCTAssertNotNil(WorldGame.arts[r.prompt], "\(r.prompt): no stamp art")
            XCTAssertNotNil(WorldGame.standIns[r.choices[r.answer]], "\(r.prompt): its animal has no picture entry")
        }
        for r in NextGame.rounds {
            XCTAssertNotNil(NextGame.arts[r.prompt], "\(r.prompt): no before picture")
            XCTAssertNotNil(NextGame.arts[r.choices[r.answer]], "\(r.prompt): no after picture")
        }
        XCTAssertEqual(NextGame.stripRows(5), 5, "the whole trip's story stays in view")
    }
}

extension GameWorldTests {
    func testOppositesActOutOppositeWays() {
        for r in OppositesGame.rounds {
            let (a, b) = OppositesGame.acts(r.prompt, r.choices[r.answer])
            XCTAssertNotEqual(a, b, "\(r.prompt) and \(r.choices[r.answer]) should not act the same")
            XCTAssertNotNil(OppositesGame.act[r.prompt], r.prompt); XCTAssertNotNil(OppositesGame.act[r.choices[r.answer]], r.choices[r.answer])
        }
        XCTAssertEqual(OppositesGame.acts("up", "down").0, .rise); XCTAssertEqual(OppositesGame.acts("up", "down").1, .sink)
    }

    func testBigThingsGrowAndSmallThingsShrink() {
        for r in BigSmallGame.rounds {
            let big = r.ask == .big || r.ask == .biggest
            XCTAssertEqual(BigSmallGame.demo(r.ask) > 1, big, "\(r.ask): the demonstration shows the size asked for")
            XCTAssertEqual(BigSmallGame.ladderScale(r.ask) == 1, big)
        }
        XCTAssertGreaterThan(BigSmallGame.ladderScale(.big) / BigSmallGame.ladderScale(.small), 1.5, "big and small stay plainly different on the ladder")
    }
}
