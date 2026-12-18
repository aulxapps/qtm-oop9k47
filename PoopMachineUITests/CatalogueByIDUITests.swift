import XCTest

/// Navigation by STABLE ID for the consolidated native review. The id lists below are checked against
/// GameCatalog.swift / ApprovedCatalogue.swift by `python3 scripts/inventory.py` (they cannot drift silently).
final class CatalogueByIDUITests: XCTestCase {
    /// Built premium games (real route + scene), hidden from children until art is approved.
    static let builtPremium: [(id: String, world: String)] = [
        ("alphabetVillage", "learn"), ("numberIsland", "learn"), ("colourLab", "learn"), ("phonicsExpress", "learn"), ("shapeFactory", "learn"),
        ("writingGarden", "learn"), ("first500Words", "learn"), ("livingStorybooks", "learn"), ("littleSupermarket", "learn"), ("patternRailway", "learn"), ("carWash", "fun"), ("wonderMachine", "fun"), ("animalKingdom", "fun"), ("dinoNursery", "fun"),
        ("oceanParadise", "fun"), ("trainJourney", "fun"), ("littleBakery", "fun"), ("myLittleDragon", "fun"), ("bigSmallWorld", "learn"), ("numberConstruction", "learn"), ("constructionParadise", "fun"), ("themePark", "fun"), ("puzzleKingdom", "learn"), ("weatherScientist", "learn"), ("iceCreamFactory", "fun"), ("discoverUniverse", "learn"), ("animalSpa", "fun"), ("seedToFlower", "learn"), ("bubbleUniverse", "fun"), ("wildlifeDiscovery", "learn"), ("oceanLab", "learn"), ("feelingsVillage", "learn"), ("recyclingCentre", "learn"), ("shadowTheatre", "learn"), ("whatHappensNext", "learn"), ("oppositesAdventure", "learn"), ("aroundTheWorld", "learn"), ("roadSafetyTown", "learn"), ("memoryMansion", "learn"), ("musicalRainbow", "learn"), ("animalDoctor", "learn"), ("pottyAdventure", "learn"), ("healthyHabits", "learn"), ("animalOrchestra", "learn"), ("buildARobot", "learn"), ("squishyMonsterLand", "fun"), ("snowWonderland", "fun"), ("surpriseEggKingdom", "fun"), ("ultimatePoopMachine", "fun"), ("miniatureAirport", "fun"), ("interactiveDollhouse", "fun"), ("magicalBeach", "fun"), ("puppetTheatre", "fun"), ("animalFashionStudio", "fun"), ("robotWorkshop", "fun"), ("pirateIsland", "fun"), ("kineticSand", "fun"), ("spaceStation", "fun"), ("fantasyCastle", "fun"), ("happyFarm", "fun"), ("musicalWaterPark", "fun"), ("toyWorkshop", "fun"), ("paintStudio", "fun"),
    ]
    /// The release (owner, 11 Dec 2026): all 89 games. Mirrors ReleaseScope.swift (checked by check_release_scope.py).
    static let release: [(id: String, world: String)] = [
        ("alphabetVillage", "learn"), ("numberIsland", "learn"), ("colourLab", "learn"), ("phonicsExpress", "learn"),
        ("shapeFactory", "learn"), ("writingGarden", "learn"), ("first500Words", "learn"), ("livingStorybooks", "learn"),
        ("littleSupermarket", "learn"), ("patternRailway", "learn"), ("bigSmallWorld", "learn"), ("numberConstruction", "learn"),
        ("puzzleKingdom", "learn"), ("weatherScientist", "learn"), ("discoverUniverse", "learn"), ("seedToFlower", "learn"),
        ("wildlifeDiscovery", "learn"), ("oceanLab", "learn"), ("feelingsVillage", "learn"), ("recyclingCentre", "learn"),
        ("shadowTheatre", "learn"), ("whatHappensNext", "learn"), ("oppositesAdventure", "learn"), ("aroundTheWorld", "learn"),
        ("roadSafetyTown", "learn"), ("memoryMansion", "learn"), ("musicalRainbow", "learn"), ("animalDoctor", "learn"),
        ("pottyAdventure", "learn"), ("healthyHabits", "learn"), ("animalOrchestra", "learn"), ("buildARobot", "learn"),
        ("abc", "learn"), ("traceLetters", "learn"), ("counting", "learn"), ("colorsShapes", "learn"), ("colorSort", "learn"),
        ("shadowMatch", "learn"), ("bodyParts", "learn"), ("feelings", "learn"), ("animalSafari", "learn"),
        ("shapeCatcher", "learn"), ("carWash", "fun"), ("wonderMachine", "fun"), ("animalKingdom", "fun"),
        ("dinoNursery", "fun"), ("oceanParadise", "fun"), ("trainJourney", "fun"), ("littleBakery", "fun"),
        ("myLittleDragon", "fun"), ("constructionParadise", "fun"), ("themePark", "fun"), ("iceCreamFactory", "fun"),
        ("animalSpa", "fun"), ("bubbleUniverse", "fun"), ("squishyMonsterLand", "fun"), ("snowWonderland", "fun"),
        ("surpriseEggKingdom", "fun"), ("ultimatePoopMachine", "fun"), ("miniatureAirport", "fun"),
        ("interactiveDollhouse", "fun"), ("magicalBeach", "fun"), ("puppetTheatre", "fun"), ("animalFashionStudio", "fun"),
        ("robotWorkshop", "fun"), ("pirateIsland", "fun"), ("kineticSand", "fun"), ("spaceStation", "fun"),
        ("fantasyCastle", "fun"), ("happyFarm", "fun"), ("musicalWaterPark", "fun"), ("toyWorkshop", "fun"),
        ("paintStudio", "fun"), ("bubblePop", "fun"), ("flush", "fun"), ("bath", "fun"), ("dinoStomp", "fun"), ("piano", "fun"),
        ("soundboard", "fun"), ("fingerPaint", "fun"), ("balloon", "fun"), ("fireworks", "fun"), ("monster", "fun"),
        ("jelly", "fun"), ("peekaboo", "fun"), ("chainPop", "fun"), ("spaceZoom", "fun"), ("spinningWheel", "fun"),
        ("kaleidoscope", "fun"),
    ]
    /// The original 26 games (all kept in source; only those in `release` are shown in a Release build).
    static let legacy: [(id: String, world: String)] = [
        ("abc", "learn"), ("traceLetters", "learn"), ("counting", "learn"), ("colorsShapes", "learn"), ("colorSort", "learn"),
        ("shadowMatch", "learn"), ("bodyParts", "learn"), ("feelings", "learn"), ("animalSafari", "learn"), ("bubblePop", "fun"),
        ("flush", "fun"), ("bath", "fun"), ("dinoStomp", "fun"), ("piano", "fun"), ("soundboard", "fun"),
        ("fingerPaint", "fun"), ("balloon", "fun"), ("fireworks", "fun"), ("monster", "fun"), ("jelly", "fun"),
        ("peekaboo", "fun"), ("chainPop", "fun"), ("spaceZoom", "fun"), ("shapeCatcher", "learn"), ("spinningWheel", "fun"),
        ("kaleidoscope", "fun"),
    ]
    /// Approved tracker titles with no route yet (developer-only "In production" tiles, never playable).
    static let planned: [(id: String, world: String)] = [
    ]

    override func setUp() {
        continueAfterFailure = true
        // The whole-catalogue tests visit every game: far longer than an ordinary test's allowance.
        if name.contains("testManyVisitsInOneSessionStayStable") || name.contains("testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary")
            || name.contains("testEveryLegacyGameStillOpensPlaysAndReturns") {
            executionTimeAllowance = 1800
        }
    }

    private func launch(_ args: [String]) -> XCUIApplication {
        let app = XCUIApplication.oopsy()
        app.launchArguments = ["-skipWelcome", "YES", "-unlockAll", "YES"] + args
        app.launch()
        return app
    }
    private func el(_ app: XCUIApplication, _ id: String) -> XCUIElement { app.descendants(matching: .any)[id] }
    private func snap(_ app: XCUIApplication, _ name: String) {
        let a = XCTAttachment(screenshot: app.screenshot()); a.name = name; a.lifetime = .keepAlways; add(a)
    }
    /// Library grids are lazy (up to 47 tiles): scroll down, then back up, until the tile is on screen and tappable.
    private func find(_ app: XCUIApplication, _ id: String, swipes: Int = 28) -> Bool {
        let tile = el(app, id)
        let scroll = app.scrollViews.firstMatch
        guard scroll.waitForExistence(timeout: 5) else { return tile.exists && tile.isHittable }
        if tile.exists && tile.isHittable { return true }
        // After a swipe the grid is still gliding: a tap then only stops the scroll and the game does not open
        // ("jelly: did not reopen from its tile", native run 50228649828). Let it settle before saying it is found.
        func settled() -> Bool { guard tile.exists && tile.isHittable else { return false }; sleep(1); return tile.exists && tile.isHittable }
        for _ in 0..<swipes { scroll.swipeUp(); if settled() { return true } }
        for _ in 0..<swipes { scroll.swipeDown(); if settled() { return true } }
        return false
    }

    /// Open each game by id, play a touch, hold Back, and land in ITS OWN library.
    private func openPlayAndReturn(_ games: [(id: String, world: String)], extra: [String]) {
        for g in games {
            let app = launch(extra + ["-unlockAll", "YES", "-startScreen", "game:\(g.id)"])
            let back = el(app, "back")
            XCTAssertTrue(back.waitForExistence(timeout: 10), "\(g.id): game did not open")
            sleep(1)
            app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.6)).tap()
            app.coordinate(withNormalizedOffset: CGVector(dx: 0.35, dy: 0.55))
                .press(forDuration: 0.1, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.65, dy: 0.6)))
            XCTAssertEqual(app.state, .runningForeground, "\(g.id): crashed on touch")
            snap(app, "game-\(g.id)")
            // rotate / resize mid-play, touch again, come back upright
            XCUIDevice.shared.orientation = .landscapeLeft; sleep(1)
            app.coordinate(withNormalizedOffset: CGVector(dx: 0.45, dy: 0.5)).tap()
            XCTAssertEqual(app.state, .runningForeground, "\(g.id): crashed after rotating")
            snap(app, "game-\(g.id)-landscape")
            XCUIDevice.shared.orientation = .portrait; sleep(1)
            XCTAssertTrue(back.waitForExistence(timeout: 5), "\(g.id): exit control lost after rotation")
            back.press(forDuration: 1.2)
            // own library, not the other one
            XCTAssertTrue(el(app, "library.\(g.world)").waitForExistence(timeout: 5), "\(g.id): did not return to the \(g.world) library")
            XCTAssertFalse(el(app, "library.\(g.world == "learn" ? "fun" : "learn")").exists, "\(g.id): returned to the wrong library")
            // reopen from its own library tile (second entry exercises the audio/lifecycle reset)
            if find(app, "game.\(g.id)") {
                el(app, "game.\(g.id)").tap()
                XCTAssertTrue(back.waitForExistence(timeout: 10), "\(g.id): did not reopen from its tile")
                XCTAssertEqual(app.state, .runningForeground, "\(g.id): crashed on reopen")
                back.press(forDuration: 1.2)
            } else {
                XCTFail("\(g.id): tile not found in its library to reopen")
            }
            app.terminate()
        }
    }

    /// One long session: open and exit many games back-to-back from the library without relaunching, the way a
    /// child would. Catches leaks of scenes, audio or timers that only show up after many visits.
    func testManyVisitsInOneSessionStayStable() {
        let games = Self.release                                   // catalogue order, all 89
        for world in ["learn", "fun"] {
            let app = launch(["-devGames", "YES", "-startScreen", world])
            let back = el(app, "back")
            var visits = 0
            for g in games where g.world == world {
                guard find(app, "game.\(g.id)") else { XCTFail("\(g.id): tile missing"); continue }
                el(app, "game.\(g.id)").tap()
                guard back.waitForExistence(timeout: 10) else { XCTFail("\(g.id): did not open"); continue }
                app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.6)).tap()
                back.press(forDuration: 1.2)
                visits += 1
                XCTAssertEqual(app.state, .runningForeground, "crashed after \(visits) visits (last: \(g.id))")
            }
            snap(app, "after-\(visits)-visits-\(world)")
            app.terminate()
        }
    }

    func testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary() {
        openPlayAndReturn(Self.builtPremium, extra: ["-devGames", "YES"])
    }

    /// All 26 originals stay in source and still work (developer switch lifts the release list in DEBUG builds).
    func testEveryLegacyGameStillOpensPlaysAndReturns() {
        openPlayAndReturn(Self.legacy, extra: ["-devGames", "YES"])
    }

    /// Children see only release games: the release originals are listed; the other originals are not.
    /// (Release premium games appear once their art is approved, or in OOPSY_INTERNAL builds.)
    func testChildLibrariesShowOnlyReleaseGames() {
        let releaseIDs = Set(Self.release.map(\.id))
        for world in ["learn", "fun"] {
            let app = launch(["-startScreen", world])
            XCTAssertTrue(el(app, "Home").waitForExistence(timeout: 10) || app.buttons["Home"].waitForExistence(timeout: 10))
            for g in Self.legacy where g.world == world && releaseIDs.contains(g.id) {
                XCTAssertTrue(find(app, "game.\(g.id)"), "\(g.id) missing from the \(world) library")
            }
            app.terminate()
            let again = launch(["-startScreen", world])
            for _ in 0..<8 {
                for g in Self.legacy + Self.builtPremium where !releaseIDs.contains(g.id) {
                    XCTAssertFalse(el(again, "game.\(g.id)").exists, "\(g.id) is outside the release but visible in \(world)")
                }
                again.swipeUp()
            }
            again.terminate()
        }
    }

    /// A direct route to something a child may not open never opens it: an unknown id, and a premium game still waiting
    /// for the owner's App Store approval (all 26 originals are release games since 11 Dec 2026, so they do open).
    func testDirectRouteOutsideTheReleaseNeverOpens() {
        for id in ["notAGame", "numberIsland", "alphabetVillage"] {
            let app = launch(["-unlockAll", "YES", "-startScreen", "game:\(id)"])
            XCTAssertFalse(el(app, "back").waitForExistence(timeout: 4), "\(id) opened outside the release")
            app.terminate()
        }
    }

    /// Children never see unfinished premium games or roadmap tiles.
    func testChildLibrariesShowNoUnfinishedOrPlannedTiles() {
        for world in ["learn", "fun"] {
            let app = launch(["-startScreen", world])
            XCTAssertTrue(app.buttons["Home"].waitForExistence(timeout: 10))
            let roadmap = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'planned.'"))
            for _ in 0..<8 {
                XCTAssertEqual(roadmap.count, 0, "roadmap tile visible to a child in \(world)")
                for g in Self.builtPremium where g.world == world { XCTAssertFalse(el(app, "game.\(g.id)").exists, "\(g.id) visible to a child") }
                app.swipeUp()
            }
            app.terminate()
        }
    }

    /// Developer switch: every planned title is listed, and none of them can be opened.
    func testPlannedTitlesAreListedForReviewButNeverPlayable() {
        for world in ["learn", "fun"] {
            let app = launch(["-devGames", "YES", "-startScreen", world])
            for g in Self.planned where g.world == world {
                XCTAssertTrue(find(app, "planned.\(g.id)"), "\(g.id) missing from the developer roadmap")
                let tile = el(app, "planned.\(g.id)")
                if tile.isHittable { tile.tap() }
                XCTAssertFalse(el(app, "back").waitForExistence(timeout: 1.2), "\(g.id): a planned tile opened a game")
            }
            snap(app, "roadmap-\(world)")
            app.terminate()
        }
        // a planned id is not a route: asking for it lands on the homepage (nothing to check while nothing is planned)
        guard let firstPlanned = Self.planned.first else { return }
        let app = launch(["-devGames", "YES", "-startScreen", "game:\(firstPlanned.id)"])
        XCTAssertTrue(el(app, "oopsy.door.learning").waitForExistence(timeout: 10))   // the Oopsy home
        XCTAssertFalse(el(app, "back").exists)
    }
}
