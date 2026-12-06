import XCTest
import AVFoundation
@testable import PoopMachine

final class MascotStateTests: XCTestCase {
    func testEveryStateHasABundledFrameAndIsBrief() {
        XCTAssertEqual(MascotState.allCases.count, 12)
        for s in MascotState.allCases {
            XCTAssertTrue(ArtLoader.exists(s.frame), "\(s): frame \(s.frame) missing")
            if s != .idle { XCTAssertLessThanOrEqual(s.duration, 2.4, "\(s) lasts too long") }
        }
        XCTAssertTrue(ArtLoader.exists("onb_oopsy_peek_blink"))
    }
    func testReduceMotionMeansStill() {
        for s in MascotState.allCases { for t in [0.0, 0.3, 1.1] { XCTAssertEqual(s.pose(at: t, calm: true), MascotState.Pose()) } }
    }
    func testMotionStaysGentle() {
        for s in MascotState.allCases {
            for k in 0..<100 {
                let p = s.pose(at: Double(k) * 0.03, calm: false)
                XCTAssertLessThanOrEqual(abs(p.rotation), 10, "\(s)"); XCTAssertLessThanOrEqual(abs(p.offsetY), 40.5, "\(s)")
                XCTAssertTrue((0.85...1.2).contains(p.scaleX) && (0.85...1.2).contains(p.scaleY), "\(s)")
            }
        }
    }
    func testEventsMapToKindStates() {
        XCTAssertEqual(MascotEvent.retry.state, .encourage, "a wrong answer gets encouragement, never a sad face")
        XCTAssertEqual(MascotEvent.correct.state, .clap)
        XCTAssertEqual(MascotEvent.tripComplete.state, .celebrate)
        XCTAssertEqual(Set(MascotEvent.allCases.map(\.state)).count, MascotEvent.allCases.count, "each event has its own reaction")
    }
}

final class VoiceLibraryTests: XCTestCase {
    private func entry(_ status: String, file: String? = "a.m4a", licence: String? = "owner commissioned") -> VoiceLibrary.Entry {
        .init(key: "k", text: "t", speaker: "oopsy", file: file, status: status, licence: licence)
    }
    func testRecordingOnlyWhenApprovedLicensedAndBundled() {
        XCTAssertEqual(VoiceLibrary.recording(for: entry("approved"), exists: { _ in true }), "a.m4a")
        XCTAssertNil(VoiceLibrary.recording(for: entry("device_speech"), exists: { _ in true }))
        XCTAssertNil(VoiceLibrary.recording(for: entry("approved", licence: nil), exists: { _ in true }), "no licence, no recording")
        XCTAssertNil(VoiceLibrary.recording(for: entry("approved", file: nil), exists: { _ in true }))
        XCTAssertNil(VoiceLibrary.recording(for: entry("approved"), exists: { _ in false }), "missing file falls back to speech")
        XCTAssertNil(VoiceLibrary.recording(for: nil, exists: { _ in true }))
    }
    func testSparseRecordingIndexPrefersPlayableCandidates() {
        let pendingTeacher = VoiceLibrary.Entry(key: "teacher.pending", text: "Hello!", speaker: "teacher", file: nil, status: "device_speech", licence: nil)
        let mascot = VoiceLibrary.Entry(key: "mascot.approved", text: "Hello!", speaker: "oopsy", file: "a.m4a", status: "approved", licence: "licensed")
        let teacher = VoiceLibrary.Entry(key: "teacher.approved", text: "Hello", speaker: "teacher", file: "b.m4a", status: "approved", licence: "licensed")
        let unlicensed = VoiceLibrary.Entry(key: "teacher.unlicensed", text: "Hello", speaker: "teacher", file: "c.m4a", status: "approved", licence: nil)
        XCTAssertEqual(VoiceLibrary.recordedKeysByText([pendingTeacher, mascot, unlicensed])["hello"], ["mascot.approved"])
        XCTAssertEqual(VoiceLibrary.recordedKeysByText([pendingTeacher, mascot, teacher, unlicensed])["hello"], ["teacher.approved", "mascot.approved"])
    }
    func testManifestCoversEveryRouteLine() {
        let m = VoiceLibrary.load(Bundle.main)
        for (id, l) in RouteAudio.lines {
            XCTAssertEqual(m["route.\(id).invite"]?.text, l.invite, id)
            for (i, r) in l.reactions.enumerated() { XCTAssertEqual(m["route.\(id).reaction.\(i)"]?.text, r, id) }
        }
        XCTAssertNotNil(m["oopsy.hello"]); XCTAssertNotNil(m["teach.letter.a.name"])
    }
}

/// Native playback check for the bundled CC0 effects: each file must decode into the sound engine's own format
/// (mono 44.1 kHz float), so it plays through the same low-latency pool as the synthesised sounds.
final class CC0EffectTests: XCTestCase {
    func testBundledEffectsDecodeInTheEngineFormat() {
        let format = AVAudioFormat(standardFormatWithSampleRate: Synth.sampleRate, channels: 1)!
        for name in SfxSample.all {
            let b = SoundEngine.loadSample(name, format: format)
            XCTAssertNotNil(b, "\(name) missing or not mono 44.1 kHz")
            XCTAssertGreaterThan(b?.frameLength ?? 0, 1_000, "\(name) too short to hear")
        }
        XCTAssertNil(SoundEngine.loadSample("no_such_effect", format: format), "a missing file must stay silent, not crash")
        XCTAssertTrue(Synth.samples(for: .sample("oopsy_cc0_placement")).isEmpty, "samples are never synthesised")
    }
}

/// The ABC sequence: letter names and words may use the recorded teacher; letter sounds are always device IPA.
final class PhonicsSequenceTests: XCTestCase {
    func testAlphabetPartsKeepIPASoundsAndRecordableNames() {
        let steps = Phonics.steps(for: [.letterName("a"), .sound("a"), .word("apple")])
        XCTAssertEqual(steps, [.name("a"), .sound("a", rate: 0.36), .word("apple", rate: 0.42)])
    }
    func testEveryLetterNameAndLaunchWordHasARecordableLine() {
        let m = VoiceLibrary.load(Bundle.main)
        for l in "abcdefghijklmnopqrstuvwxyz" {
            let e = m["teach.letter.\(l).name"]
            XCTAssertEqual(e.map { VoiceLibrary.normal($0.text) }, VoiceLibrary.normal(String(l).uppercased()), "letter \(l) recording would not match the spoken name")
        }
        XCTAssertEqual(m["teach.word.apple"]?.text, "Apple")
    }
}

final class MascotVoiceTests: XCTestCase {
    func testReactionsNeverInterruptAndAreRare() {
        XCTAssertFalse(MascotVoice.shouldSpeak(now: 100, last: 0, speaking: true), "never over someone talking")
        XCTAssertFalse(MascotVoice.shouldSpeak(now: 100, last: 95, speaking: false), "at most once every 8 s")
        XCTAssertTrue(MascotVoice.shouldSpeak(now: 100, last: 90, speaking: false))
        XCTAssertTrue(MascotEvent.correct.voiceKeys.isEmpty && MascotEvent.retry.voiceKeys.isEmpty, "the game's own words own these moments")
        let m = VoiceLibrary.load(Bundle.main)
        for e in MascotEvent.allCases { for k in e.voiceKeys { XCTAssertNotNil(m[k], "\(k) missing from the manifest") } }
    }
}

/// Game-specific effects: every one has a synthesised fallback, animals map back to themselves, and reused 24 kHz
/// clips convert into the engine format on the device.
final class SampleFXTests: XCTestCase {
    func testEveryEffectHasAFallbackAndAStableFile() {
        XCTAssertEqual(SampleFX.allCases.filter(\.isNew).count, 30)
        for e in SampleFX.allCases {
            XCTAssertFalse(Synth.samples(for: e.fallback).isEmpty, "\(e) has no audible fallback")
            XCTAssertTrue(e.file.hasPrefix(e.isNew ? "oopsy_fx_" : "oopsy_preview_"))
        }
        XCTAssertEqual(SampleFX.animal(.moo), .moo)
        XCTAssertNil(SampleFX.animal(.siren), "no alarm sounds")
        XCTAssertNil(SampleFX.animal(.roar), "the baby-dinosaur roar never plays for lions or tigers")
        XCTAssertEqual(SampleFX.animal(.meow), .meow); XCTAssertEqual(SampleFX.animal(.woof), .woof); XCTAssertEqual(SampleFX.animal(.tweet), .chirp)
    }
    func testEveryBundledEffectDecodesInTheEngineFormat() {
        let format = AVAudioFormat(standardFormatWithSampleRate: Synth.sampleRate, channels: 1)!
        for e in SampleFX.allCases where Bundle.main.url(forResource: e.file, withExtension: "wav") != nil {
            let b = SoundEngine.loadSample(e.file, format: format)
            XCTAssertNotNil(b, "\(e.file) is bundled but does not decode")
            XCTAssertLessThan(Double(b?.frameLength ?? 0) / 44_100, 3, "\(e.file) longer than 3 s")
        }
    }
    func testReusedPreviewClipsConvertToTheEngineFormat() {
        let format = AVAudioFormat(standardFormatWithSampleRate: Synth.sampleRate, channels: 1)!
        for e in [SampleFX.quack, .bloop] {
            let b = SoundEngine.loadSample(e.file, format: format)
            XCTAssertNotNil(b, "\(e.file) did not convert")
            XCTAssertEqual(b?.format.sampleRate, 44_100)
        }
    }
}

/// The shared win / try-again voice: honest, kind, varied, recordable.
final class FeedbackVoiceTests: XCTestCase {
    func testKeysAreUniqueAndInTheManifest() {
        let keys = FeedbackVoice.all.map { $0.key }
        XCTAssertEqual(Set(keys).count, keys.count)
        let m = VoiceLibrary.load(Bundle.main)
        for l in FeedbackVoice.all { XCTAssertEqual(m[l.key]?.text, l.text, "\(l.key) out of step with the manifest") }
    }
    func testRetriesAreKind() {
        for l in FeedbackVoice.retry {
            for bad in ["wrong", "bad", "no!", "incorrect", "fail"] { XCTAssertFalse(l.text.lowercased().contains(bad), l.text) }
        }
    }
    func testNoRepeatsWithinRecentLines() {
        let r = FeedbackVoice.Recent()
        var seen: [String] = []
        for _ in 0..<8 { seen.append(FeedbackVoice.pick(FeedbackVoice.correct, recent: r, pick: { _ in 0 })) }
        for i in 1..<seen.count { XCTAssertNotEqual(seen[i], seen[i - 1]) }
        XCTAssertEqual(Set(seen.prefix(5)).count, 5, "no line within the last four")
    }
    func testNicknameOnlyEveryThirdAndNeverRecorded() {
        let r = FeedbackVoice.Recent()
        let lines = (0..<6).map { _ in FeedbackVoice.correctLine(name: "Mia", recent: r, pick: { _ in 0 }) }
        XCTAssertEqual(lines.filter { $0.contains("Mia") }.count, 2)
        XCTAssertFalse(FeedbackVoice.all.contains { $0.text.contains("Mia") })
    }
    func testSequenceStepsForAWin() {
        XCTAssertEqual([Phonics.Step.line("Yes!"), .line("Woohoo! You did it!")].count, 2)
    }
}

