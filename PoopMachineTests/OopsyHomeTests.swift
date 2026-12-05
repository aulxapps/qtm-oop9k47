import XCTest
import CoreGraphics
@testable import PoopMachine

/// Developer-only Oopsy home: brand strings, layout on many windows, the developer switch, personality and audio rules.
final class OopsyHomeTests: XCTestCase {
    func testBrandStringsAreTheOwners() {
        XCTAssertEqual(OopsyBrand.appName, "OOPSY")
        XCTAssertEqual(OopsyBrand.fullName, "OOPSY — Oops! I’m Learning!")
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

    func testPlateFitsSquareAndTouchAreasCoverThePaintedDoors() {
        for (w, h, t, b, l, r) in [(402.0, 874.0, 62.0, 34.0, 0.0, 0.0), (1376, 1032, 24, 20, 0, 0), (320, 1032, 24, 20, 0, 0), (874, 402, 0, 21, 62, 62)] as [(CGFloat, CGFloat, CGFloat, CGFloat, CGFloat, CGFloat)] {
            let L = OopsyPlateLayout.compute(width: w, height: h, top: t, bottom: b, leading: l, trailing: r)
            let safe = CGRect(x: l, y: t, width: w - l - r, height: h - t - b)
            XCTAssertEqual(L.side, min(safe.width, safe.height), accuracy: 0.01)                       // square, never stretched
            XCTAssertTrue(safe.insetBy(dx: -0.5, dy: -0.5).contains(CGRect(origin: L.origin, size: CGSize(width: L.side, height: L.side))))
            let plate = CGRect(origin: L.origin, size: CGSize(width: L.side, height: L.side)).insetBy(dx: -0.5, dy: -0.5)
            for d in OopsyDoor.allCases {
                let door = L.rect(OopsyPlate.door(d))
                XCTAssertTrue(door.contains(L.point(OopsyPlate.play(d))))
                XCTAssertGreaterThanOrEqual(door.width, 88)
            }
            XCTAssertTrue(plate.contains(L.corner(OopsyPlate.grownUps)) && plate.contains(L.corner(OopsyPlate.settings)))
            XCTAssertGreaterThanOrEqual(L.corner(OopsyPlate.grownUps).width, 48)
        }
    }

    func testPreviewSoundsAreBundledGatedAndNeverAVoice() {
        XCTAssertEqual(OopsyPreviewSound.allCases.count, 14)
        for s in OopsyPreviewSound.allCases { XCTAssertNotNil(s.url, "\(s.resource).wav is not bundled") }
        XCTAssertEqual(OopsyPreviewSound.jingle.category, .music)
        XCTAssertTrue(OopsyPreviewSound.allCases.filter { $0 != .jingle }.allSatisfy { $0.category == .sfx })
        // voice cues get no preview file: no character voice, sung jingle or signature laugh is chosen
        for c in OopsyCue.allCases where c.category == .voice {
            XCTAssertTrue(OopsyPreviewAudio.sounds(for: c).allSatisfy { $0.0.category == .sfx }, "\(c) would play a voice")
        }
        XCTAssertTrue(OopsyPreviewAudio.sounds(for: .homeGreeting).isEmpty)
        XCTAssertTrue(OopsyPreviewAudio.sounds(for: .signatureLaugh).isEmpty)
        for m in OopsyMoment.allCases { XCTAssertEqual(OopsyPreviewAudio.sound(for: m, turn: 1).category, .sfx) }
        XCTAssertLessThanOrEqual(OopsyPreviewAudio.gain, OopsyAudioManifest.gain)
        UserDefaults.standard.removeObject(forKey: "devOopsyHome")
        XCTAssertFalse(OopsyPreviewAudio.enabled, "preview sounds must be off unless the developer preview is on")
        XCTAssertTrue(OopsyAudioManifest.approved.isEmpty)
    }
}
