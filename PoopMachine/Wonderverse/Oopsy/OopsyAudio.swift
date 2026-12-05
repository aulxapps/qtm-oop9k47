import AVFoundation

/// Oopsy's sound layer (owner audio direction, 5 Dec 2026). Offline only: bundled files, never a cloud voice.
/// Plays an audio file only when it is listed in `OopsyAudioManifest.approved` AND bundled; until Deep approves files
/// (including any character voice from the audition) every cue falls back to the app's existing offline sounds and the
/// device's own speech voice. Three independent switches (music, voice, sound effects) under the master sound switch.
/// One voice at a time: a new line always stops the last one, so narration never overlaps.
enum OopsyAudioCategory: String, CaseIterable {
    case music, voice, sfx
    /// Clear teaching speech (letter sounds, numbers, words) stays with `Phonics` and is never mixed with playful
    /// character processing; it follows the voice switch.
    case pronunciation
}

enum OopsyCue: String, CaseIterable {
    case homeJingle, homeGreeting, funDoor, learningDoor, welcomeFun, welcomeLearning
    case correct, incorrect, completed, mascotGiggle, signatureLaugh

    var category: OopsyAudioCategory {
        switch self {
        case .homeJingle: return .music
        case .funDoor, .learningDoor: return .sfx
        default: return .voice
        }
    }
    /// Words for voice cues (also the fallback said by the device voice). All original.
    var lines: [String] {
        switch self {
        case .homeJingle: return ["Oopsy, Oopsy, hip hip hooray! Let’s learn something new today!"]
        case .homeGreeting: return ["Hi friend! It’s me, Oopsy! Which door shall we open?"]
        case .funDoor, .learningDoor: return []
        case .welcomeFun: return [OopsyDoor.fun.welcome]
        case .welcomeLearning: return [OopsyDoor.learning.welcome]
        case .correct: return ["Yippity yay!", "You did it!", "Super clever!", "Hooray for you!", "That’s right, well done!"]
        case .incorrect: return ["Oopsy daisy! Let’s try again!", OopsyBrand.signature, "Almost! You can do it!"]
        case .completed: return ["Woohoo! We did it!"]
        case .mascotGiggle, .signatureLaugh: return []
        }
    }
    /// Approved files are named `oopsy_<cue>_<n>.m4a` (n = 1, 2, …), bundled under Audio/Oopsy/<locale>/.
    func fileName(_ n: Int, locale: String = OopsyAudioManifest.locale) -> String { "\(locale)/oopsy_\(rawValue)_\(n)" }
}

enum OopsyAudioManifest {
    /// The language pack in use; other packs add files under their own folder with the same cue names.
    static let locale = "en-AU"
    /// File names Deep has approved. EMPTY on purpose: no voice or song is locked until the owner chooses.
    static let approved: Set<String> = []
    /// One gentle level for every Oopsy cue, under the parent's volume setting.
    static let gain: Float = 0.7
}

final class OopsyAudio {
    static let shared = OopsyAudio()
    private var voice: AVAudioPlayer?
    private var music: AVAudioPlayer?
    private var effects: [AVAudioPlayer] = []
    private var turn = 0

    /// Sound-effects switch for the Oopsy layer (defaults on). The parent UI toggle is added when Deep approves.
    static var sfxEnabled: Bool { UserDefaults.standard.object(forKey: "sfxEnabled") as? Bool ?? true }

    static func allowed(_ c: OopsyAudioCategory) -> Bool {
        guard AppSettings.soundEnabled else { return false }
        switch c {
        case .music: return AppSettings.musicEnabled
        case .voice, .pronunciation: return AppSettings.voiceEnabled
        case .sfx: return sfxEnabled
        }
    }

    /// Plays a cue: an approved bundled file if there is one, otherwise the offline fallback. Silent when its switch is off.
    func play(_ cue: OopsyCue) {
        guard Self.allowed(cue.category) else { return }
        turn += 1
        let line = cue.lines.isEmpty ? nil : cue.lines[turn % cue.lines.count]
        let variant = cue.lines.isEmpty ? 1 : (turn % cue.lines.count) + 1
        if let url = approvedURL(cue, variant) ?? approvedURL(cue, 1) {
            playFile(url, cue.category)
            return
        }
        switch cue {
        case .homeJingle: break                                   // no music until the jingle is approved
        case .funDoor: Sfx.boing(); DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { Sfx.giggle() }
        case .learningDoor: Sfx.sparkle(); Sfx.chime()
        case .mascotGiggle, .signatureLaugh: Sfx.giggle()
        default: if let line { stopVoice(); Phonics.shared.say(line) }
        }
    }

    func stopVoice() { voice?.stop(); voice = nil; Phonics.shared.stop() }

    private func approvedURL(_ cue: OopsyCue, _ n: Int) -> URL? {
        let name = cue.fileName(n)
        guard OopsyAudioManifest.approved.contains(name) else { return nil }
        return Bundle.main.url(forResource: "Audio/Oopsy/\(name)", withExtension: "m4a")
    }

    private func playFile(_ url: URL, _ c: OopsyAudioCategory) {
        guard let p = try? AVAudioPlayer(contentsOf: url) else { return }
        p.volume = OopsyAudioManifest.gain * Float(AppSettings.volume)
        switch c {
        case .voice, .pronunciation: stopVoice(); voice = p
        case .music: music?.stop(); music = p
        case .sfx: effects.removeAll { !$0.isPlaying }; effects.append(p)
        }
        p.play()
    }
}
