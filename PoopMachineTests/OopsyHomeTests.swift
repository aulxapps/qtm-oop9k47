import XCTest
import CoreGraphics
@testable import PoopMachine

/// Developer-only Oopsy home: brand strings, layout on many windows, the developer switch, personality and audio rules.
final class OopsyHomeTests: XCTestCase {
    func testBrandStringsAreTheOwners() {
        XCTAssertEqual(OopsyBrand.appName, "Oopsy’s Fun & Learning World")
        XCTAssertEqual(OopsyBrand.tagline, "Oops! I’m Learning!")
        XCTAssertEqual(OopsyBrand.signature, "Oopsy! Let’s try again!")
        XCTAssertEqual(OopsyDoor.fun.welcome, "Welcome to Oopsy’s Fun World!")
        XCTAssertEqual(OopsyDoor.learning.welcome, "Welcome to Oopsy’s Learning World!")
        XCTAssertEqual(OopsyDoor.fun.world, .fun)
        XCTAssertEqual(OopsyDoor.learning.world, .learn)
    }

    func testOopsyHomeIsOffUnlessBothSwitchesAreOn() {
        let d = UserDefaults.standard
        let keep = (d.object(forKey: "devGames"), d.object(forKey: "devOopsyHome"))
        defer { d.set(keep.0, forKey: "devGames"); d.set(keep.1, forKey: "devOopsyHome") }
        d.set(false, forKey: "devGames"); d.set(true, forKey: "devOopsyHome"); XCTAssertFalse(OopsyBrand.showsOopsyHome)
        d.set(true, forKey: "devGames"); d.set(false, forKey: "devOopsyHome"); XCTAssertFalse(OopsyBrand.showsOopsyHome)
        d.set(true, forKey: "devGames"); d.set(true, forKey: "devOopsyHome"); XCTAssertTrue(OopsyBrand.showsOopsyHome)
    }

    func testLayoutKeepsDoorsBigSafeAndClear() {
        let windows: [(CGFloat, CGFloat, CGFloat, CGFloat, CGFloat, CGFloat)] = [
            (402, 874, 62, 34, 0, 0), (874, 402, 0, 21, 62, 62), (375, 667, 20, 0, 0, 0), (667, 375, 0, 0, 0, 0),
            (1032, 1376, 24, 20, 0, 0), (1376, 1032, 24, 20, 0, 0), (320, 1032, 24, 20, 0, 0), (700, 420, 0, 0, 0, 0),
            (390, 844, 59, 34, 0, 0), (900, 860, 24, 20, 24, 0),
        ]
        for (w, h, t, b, l, r) in windows {
            let L = OopsyHomeLayout.compute(width: w, height: h, top: t, bottom: b, leading: l, trailing: r)
            for d in OopsyDoor.allCases {
                let rect = L.door(d)
                XCTAssertGreaterThanOrEqual(rect.width, 96, "\(w)×\(h) \(d)")
                XCTAssertTrue(L.safe.insetBy(dx: -0.5, dy: -0.5).contains(rect), "\(w)×\(h) \(d) leaves the safe area")
                XCTAssertFalse(rect.intersects(L.grownUps) || rect.intersects(L.settings) || rect.intersects(L.title), "\(w)×\(h) \(d)")
            }
            XCTAssertFalse(L.funDoor.intersects(L.learnDoor))
            XCTAssertGreaterThanOrEqual(L.learnDoor.minX - L.funDoor.maxX, 40)
        }
    }

    func testMomentsNeverRepeatBackToBack() {
        var c = OopsyMomentCycle(); var last: OopsyMoment?
        for _ in 0..<(OopsyMoment.allCases.count * 3) { let m = c.next(); XCTAssertNotEqual(m, last); last = m; XCTAssertFalse(m.line.isEmpty) }
        XCTAssertEqual(OopsyLines.tryAgain(0), OopsyBrand.signature)
    }

    func testCostumesAreEarnedByLearningNotBought() {
        let d = UserDefaults(suiteName: "OopsyWardrobeTests")!; d.removePersistentDomain(forName: "OopsyWardrobeTests")
        var got: [String] = []
        for _ in 0..<20 { if let c = OopsyWardrobe.learningGameFinished(defaults: d) { got.append(c.id) } }
        XCTAssertEqual(got, OopsyWardrobe.costumes.map(\.id))
        XCTAssertEqual(OopsyWardrobe.earned(after: 6).count, 2)
    }

    func testNoAudioIsLockedAndSwitchesAreHonoured() {
        XCTAssertTrue(OopsyAudioManifest.approved.isEmpty)
        XCTAssertEqual(OopsyCue.homeJingle.category, .music)
        XCTAssertEqual(OopsyCue.funDoor.category, .sfx)
        XCTAssertEqual(OopsyCue.correct.category, .voice)
        XCTAssertTrue(OopsyCue.correct.lines.contains("Yippity yay!"))
        XCTAssertTrue(OopsyCue.completed.lines.contains("Woohoo! We did it!"))
        let d = UserDefaults.standard; let keep = d.object(forKey: AppSettings.Keys.voiceEnabled)
        defer { d.set(keep, forKey: AppSettings.Keys.voiceEnabled) }
        d.set(false, forKey: AppSettings.Keys.voiceEnabled)
        XCTAssertFalse(OopsyAudio.allowed(.voice))
    }
}
