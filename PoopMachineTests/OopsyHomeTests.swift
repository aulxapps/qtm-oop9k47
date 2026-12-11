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

    func testOopsyHomeIsTheHomeAndPreviewSoundsStayDeveloperOnly() {
        let d = UserDefaults.standard
        let keep = (d.object(forKey: "devGames"), d.object(forKey: "devOopsyHome"), d.object(forKey: "devClassicHome"))
        defer { d.set(keep.0, forKey: "devGames"); d.set(keep.1, forKey: "devOopsyHome"); d.set(keep.2, forKey: "devClassicHome") }
        d.set(false, forKey: "devGames"); d.set(true, forKey: "devClassicHome"); XCTAssertTrue(OopsyBrand.showsOopsyHome)
        d.set(false, forKey: "devClassicHome"); XCTAssertTrue(OopsyBrand.showsOopsyHome)
        d.set(true, forKey: "devGames"); d.set(true, forKey: "devClassicHome"); XCTAssertFalse(OopsyBrand.showsOopsyHome)
        d.set(false, forKey: "devGames"); d.set(true, forKey: "devOopsyHome"); XCTAssertFalse(OopsyBrand.showsDevPreview)
        d.set(true, forKey: "devGames"); d.set(true, forKey: "devOopsyHome"); XCTAssertTrue(OopsyBrand.showsDevPreview)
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

    /// iPhone portrait/landscape, iPad both ways, narrow Split View, iPhone Duo outer/inner/split (portrait and landscape).
    static let windows: [(CGFloat, CGFloat, CGFloat, CGFloat, CGFloat, CGFloat)] = [
        (402, 874, 62, 34, 0, 0), (874, 402, 0, 21, 62, 62), (375, 667, 20, 0, 0, 0), (667, 375, 0, 0, 0, 0),
        (834, 1194, 24, 20, 0, 0), (1194, 834, 24, 20, 0, 0), (1376, 1032, 24, 20, 0, 0), (320, 1032, 24, 20, 0, 0),
        (700, 420, 0, 0, 0, 0), (420, 700, 24, 20, 0, 0), (800, 560, 24, 20, 0, 40), (560, 800, 40, 20, 0, 0)]

    func testEveryCompositionKeepsKeyContentInsideTheSafeAreaWithUsableTouchAreas() {
        for c in [OopsyHomeComposition.square, .portrait, .landscape] {
            // the hit-box contract holds in the art itself
            for d in OopsyDoor.allCases {
                XCTAssertTrue(c.keep.contains(c.door(d)), "\(c.kind): \(d) door outside keep")
                XCTAssertTrue(c.door(d).insetBy(dx: c.playRadius, dy: 0).contains(c.play(d)), "\(c.kind): \(d) play button outside its door")
                XCTAssertFalse(c.oopsy.intersects(c.door(d)), "\(c.kind): Oopsy overlaps the \(d) door")
            }
            XCTAssertFalse(c.funDoor.intersects(c.learnDoor))
            XCTAssertTrue(c.keep.contains(c.grownUps) && c.keep.contains(c.settings) && c.keep.contains(c.oopsy))
            for (w, h, t, b, l, r) in Self.windows where c.kind == .square || (c.kind == .portrait) == (h >= w) {   // each redesign only in its own orientation
                let L = OopsyPlateLayout.compute(width: w, height: h, top: t, bottom: b, leading: l, trailing: r, composition: c)
                let safe = CGRect(x: l, y: t, width: w - l - r, height: h - t - b).insetBy(dx: -0.5, dy: -0.5)
                XCTAssertEqual(L.size.width / L.size.height, c.aspect, accuracy: 0.001)                // never stretched
                XCTAssertTrue(safe.contains(L.rect(c.keep)), "\(c.kind) \(w)x\(h): key content leaves the safe area")
                for d in OopsyDoor.allCases {
                    XCTAssertTrue(L.rect(c.door(d)).contains(L.point(c.play(d))))
                    XCTAssertGreaterThanOrEqual(L.rect(c.door(d)).width, 88, "\(c.kind) \(w)x\(h): door too small")
                }
                for p in [c.grownUps, c.settings] {
                    let g = L.corner(p)
                    XCTAssertGreaterThanOrEqual(g.width, 48)
                    XCTAssertTrue(safe.contains(g) && L.frame.insetBy(dx: -0.5, dy: -0.5).contains(g))
                    XCTAssertTrue(g.insetBy(dx: -1, dy: -1).contains(L.point(p)) || g.width >= c.cornerRadius * 2 * L.k, "corner area misses its painted button")
                }
                let covers = L.frame.insetBy(dx: -0.5, dy: -0.5).contains(CGRect(x: 0, y: 0, width: w, height: h))
                let e = L.innerEdges
                XCTAssertEqual(covers, !(e.leading || e.trailing || e.top || e.bottom), "feathered edges only where the garden shows")
            }
        }
    }

    func testSquarePlateLayoutIsUnchangedFromTheApprovedFit() {
        for (w, h, t, b, l, r) in Self.windows {
            let L = OopsyPlateLayout.compute(width: w, height: h, top: t, bottom: b, leading: l, trailing: r)
            let sw = w - l - r, sh = h - t - b, side = min(sw, sh)
            XCTAssertEqual(L.size.width, side, accuracy: 0.01)
            XCTAssertEqual(L.origin.x, l + (sw - side) / 2, accuracy: 0.01)
            XCTAssertEqual(L.origin.y, t + (sh - side) / 2, accuracy: 0.01)
        }
    }

    func testOrientationPicksTheMatchingPictureOnlyWhenBundled() {
        XCTAssertEqual(OopsyHomeComposition.pick(width: 402, height: 874) { _ in true }.kind, .portrait)
        XCTAssertEqual(OopsyHomeComposition.pick(width: 874, height: 402) { _ in true }.kind, .landscape)
        XCTAssertEqual(OopsyHomeComposition.pick(width: 402, height: 874) { _ in false }.kind, .square)
        XCTAssertEqual(OopsyHomeComposition.pick(width: 874, height: 402) { $0 == "oopsy_home_portrait" }.kind, .square)
        XCTAssertTrue(OopsyHomeComposition.square.measured)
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
