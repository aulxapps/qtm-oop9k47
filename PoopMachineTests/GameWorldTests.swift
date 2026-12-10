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
