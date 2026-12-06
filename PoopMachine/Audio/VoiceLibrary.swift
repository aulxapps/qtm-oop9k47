import AVFoundation

/// Drop-in point for the approved recorded voice library. Every spoken line that has a stable key (route invitations
/// and reactions, Oopsy's welcome and celebration, character samples, teaching words) asks here first:
///  - if `voice_manifest.json` marks the key `approved`, names a bundled file AND records its licence, that recording
///    plays (offline, from the app bundle);
///  - otherwise the existing device speech says the same text (development fallback).
/// So final recordings drop in by editing the manifest and adding files, without touching any game. Recordings and
/// speech share one lane: starting one stops the other, and RouteAudio's pause/exit stop both (no overlaps).
final class VoiceLibrary: NSObject {
    static let shared = VoiceLibrary()

    struct Entry: Decodable {
        let key: String
        let text: String
        let speaker: String
        let file: String?
        let status: String          // "device_speech" | "approved"
        let licence: String?
    }

    private(set) var entries: [String: Entry] = [:]
    /// Lines by their exact words, so a sentence a game already says can find its approved recording (teacher lines
    /// win when the same words exist for several speakers).
    private(set) var byText: [String: [String]] = [:]
    private var player: AVAudioPlayer?
    var isPlaying: Bool { player?.isPlaying ?? false }

    /// Called once when the current recording ends by itself (never after stop()); lets Phonics chain a sequence.
    private var onFinish: (() -> Void)?

    private override init() {
        super.init()
        entries = Self.load(Bundle.main)
        byText = Self.recordedKeysByText(entries.values)
    }

    /// Only approved candidates can shadow one another; retain alternatives in preference order.
    static func recordedKeysByText<S: Sequence>(_ entries: S) -> [String: [String]] where S.Element == Entry {
        var index: [String: [String]] = [:]
        let eligible = entries.filter { $0.status == "approved" && !($0.file ?? "").isEmpty && !($0.licence ?? "").isEmpty }
        for e in eligible.sorted(by: { ($0.speaker == "teacher" ? 0 : 1, $0.key) < ($1.speaker == "teacher" ? 0 : 1, $1.key) }) {
            index[normal(e.text), default: []].append(e.key)
        }
        return index
    }
    static func normal(_ s: String) -> String { s.lowercased().trimmingCharacters(in: .whitespacesAndNewlines.union(.punctuationCharacters)) }

    /// Plays an approved recording of exactly these words, if one exists (teaching voice, mascot and characters).
    @discardableResult
    func playTeacherLineIfRecorded(_ text: String) -> Bool { playLineIfRecorded(text) }
    @discardableResult
    func playLineIfRecorded(_ text: String, then: (() -> Void)? = nil) -> Bool {
        for key in byText[Self.normal(text)] ?? [] {
            if playIfRecorded(key, then: then) { return true }
        }
        return false
    }

    static func load(_ bundle: Bundle) -> [String: Entry] {
        guard let url = bundle.url(forResource: "voice_manifest", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let list = try? JSONDecoder().decode([Entry].self, from: data) else { return [:] }
        return Dictionary(list.map { ($0.key, $0) }, uniquingKeysWith: { a, _ in a })
    }

    /// The recording to use for a key, or nil (then device speech is used). Pure rule, unit-tested.
    static func recording(for e: Entry?, exists: (String) -> Bool) -> String? {
        guard let e, e.status == "approved", let f = e.file, !f.isEmpty, let l = e.licence, !l.isEmpty, exists(f) else { return nil }
        return f
    }

    /// Plays the approved recording for `key` if there is one and returns true; false = caller speaks `text` itself.
    @discardableResult
    func playIfRecorded(_ key: String, then: (() -> Void)? = nil) -> Bool {
        guard AppSettings.soundEnabled, AppSettings.voiceEnabled,
              let file = Self.recording(for: entries[key], exists: { Bundle.main.url(forResource: $0, withExtension: nil) != nil }),
              let url = Bundle.main.url(forResource: file, withExtension: nil),
              let p = try? AVAudioPlayer(contentsOf: url) else { return false }
        FunnyVoice.shared.stop(); Phonics.shared.stop(); stop()       // one voice at a time
        OopsyAudio.shared.stopVoice() // also stops the independent learning narrator and Oopsy cue
        RouteAudio.noteSpeech()
        p.volume = Float(max(0.3, min(1, AppSettings.volume)))
        player = p
        p.delegate = self
        guard p.play() else { player = nil; return false }
        onFinish = then
        return true
    }

    func stop() { onFinish = nil; player?.stop(); player = nil }
}

extension VoiceLibrary: AVAudioPlayerDelegate {
    func audioPlayerDidFinishPlaying(_ p: AVAudioPlayer, successfully flag: Bool) {
        DispatchQueue.main.async { [weak self] in
            guard let self, p === self.player else { return }
            self.player = nil
            let next = self.onFinish; self.onFinish = nil
            next?()
        }
    }
}
