import XCTest
@testable import PoopMachine

/// `littleBakery` (LittleBakeryScene): native twin of scripts/check_bakery.py.
final class BakeryGameTests: XCTestCase {
    private func mixed(_ recipe: Int = 0) -> BakeryGame {
        var g = BakeryGame(); XCTAssertTrue(g.choose(recipe))
        for x in BakeryGame.recipes[recipe].ingredients { XCTAssertTrue(g.add(x)) }
        return g
    }

    func testFullLoopForEveryRecipe() {
        var g = BakeryGame()
        for i in BakeryGame.recipes.indices {
            XCTAssertTrue(g.choose(i)); XCTAssertFalse(g.choose(i))
            XCTAssertFalse(g.stir(by: 50)); XCTAssertFalse(g.startOven()); XCTAssertFalse(g.addTopping()); XCTAssertFalse(g.serve())
            for x in BakeryGame.recipes[i].ingredients.reversed() { XCTAssertTrue(g.add(x)); XCTAssertFalse(g.add(x)) }
            XCTAssertEqual(g.stage, .mix)
            var moves = 0; while !g.stir(by: 12) { moves += 1; XCTAssertLessThan(moves, 400) }
            XCTAssertEqual(g.stage, .bake); XCTAssertFalse(g.tick(1.0 / 60)); XCTAssertEqual(g.bake, 0)
            XCTAssertTrue(g.startOven()); XCTAssertFalse(g.startOven())
            var frames = 0; while !g.tick(1.0 / 60) { frames += 1; XCTAssertLessThan(frames, 600) }
            XCTAssertEqual(g.stage, .decorate)
            XCTAssertEqual((0..<12).filter { _ in g.addTopping() }.count, BakeryGame.maxToppings)
            XCTAssertTrue(g.serve()); XCTAssertFalse(g.addTopping())
            g.finishServing()
            XCTAssertEqual(g.stage, .choose); XCTAssertEqual(g.served, i + 1); XCTAssertNil(g.recipe)
        }
    }

    func testOnlyTheRecipesOwnIngredientsGoIn() {
        var g = BakeryGame(); g.choose(0)                       // cupcakes: no milk, no honey
        XCTAssertFalse(g.add("milk")); XCTAssertFalse(g.add("honey")); XCTAssertEqual(g.remaining.count, 4)
    }

    func testInterruptedPlayKeepsProgressAndJumpsAreCapped() {
        var g = mixed()
        while g.stirred < 0.5 { g.stir(by: 12) }
        let half = g.stirred
        g.stir(by: 5000)                                        // resize / second finger: one small move at most
        XCTAssertEqual(g.stirred, half + 120 / BakeryGame.stirDistance, accuracy: 1e-6); XCTAssertEqual(g.stage, .mix)
        while !g.stir(by: 12) {}
        g.startOven(); for _ in 0..<60 { g.tick(1.0 / 60) }
        let b = g.bake
        g.tick(30)                                              // back from the background: never an instant bake
        XCTAssertEqual(g.bake, b + 0.1 / BakeryGame.bakeSeconds, accuracy: 1e-9); XCTAssertEqual(g.stage, .bake)
    }

    func testServingNeedsNoToppingsAndStartAgainKeepsStars() {
        var g = mixed(2); while !g.stir(by: 100) {}; g.startOven(); while !g.tick(0.1) {}
        XCTAssertTrue(g.serve()); g.finishServing(); XCTAssertEqual(g.served, 1)
        g.choose(1); g.add("flour"); g.startAgain()
        XCTAssertEqual(g.stage, .choose); XCTAssertEqual(g.served, 1); XCTAssertTrue(g.added.isEmpty)
    }

    func testManifestMatchesTheGame() {
        var need: Set<String> = ["cover_littleBakery", "bakery_bg", "bakery_bowl", "bakery_bowl_batter", "bakery_oven", "bakery_spoon"]
        for r in BakeryGame.recipes { need.insert(r.art); r.ingredients.forEach { need.insert(PlayObject.slug($0)) } }
        BakeryGame.toppings.forEach { need.insert(PlayObject.slug($0)) }
        XCTAssertEqual(Set(AssetManifest.required["littleBakery"] ?? []), need)
    }

    func testLayoutPortraitLandscapeAndSafeAreas() {
        let windows: [(CGFloat, CGFloat, BakeryLayout.Insets, Bool)] = [
            (402, 874, .init(top: 62, bottom: 34, left: 0, right: 0), false), (874, 402, .init(top: 0, bottom: 21, left: 62, right: 62), true),
            (667, 375, .init(top: 0, bottom: 0, left: 0, right: 0), true), (320, 1032, .init(top: 24, bottom: 20, left: 0, right: 0), false),
            (1376, 1032, .init(top: 24, bottom: 20, left: 0, right: 0), true), (900, 860, .init(top: 24, bottom: 20, left: 24, right: 0), false),
        ]
        for (W, H, ins, wide) in windows {
            let L = BakeryLayout.compute(width: W, height: H, insets: ins)
            XCTAssertEqual(L.wide, wide, "\(W)×\(H)")
            let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom).insetBy(dx: -1, dy: -1)
            let action = CGRect(x: L.action.x - 44, y: L.action.y - 44, width: 88, height: 88)
            for r in [L.bowl, L.shelf, action] { XCTAssertTrue(safe.contains(r)); XCTAssertFalse(r.intersects(L.backButton)) }
            XCTAssertFalse(action.intersects(L.bowl)); XCTAssertFalse(action.intersects(L.shelf)); XCTAssertFalse(L.bowl.intersects(L.shelf))
            XCTAssertGreaterThanOrEqual(L.itemSize, 72); XCTAssertGreaterThanOrEqual(L.bowl.width, 150)
            for (i, p) in L.spots.enumerated() { XCTAssertEqual(L.spotIndex(at: p), i) }
        }
    }
}
