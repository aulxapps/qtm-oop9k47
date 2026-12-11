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

/// Owner-supplied ORIGINAL preview sounds (5 Dec 2026): 14 short WAVs synthesised locally from scratch with NumPy (no
/// samples, no third-party melody, no AI service, no voices). Bundled byte-for-byte as `oopsy_preview_<name>.wav`;
/// originals, hashes and provenance in audio/review/oopsy-original-preview/. CANDIDATES: heard only in the developer
/// Oopsy preview (`OopsyPreviewAudio.enabled`), never by children, and never counted as approved. The jingle is the
/// instrumental draft only; the sung jingle, signature laugh and every character voice stay unchosen.
enum OopsyPreviewSound: String, CaseIterable {
    case jingle = "oopsy_jingle_instrumental_v1"
    case funBoing = "fun_boing", learningChime = "learning_chime", starSparkle = "star_sparkle", celebration = "celebration"
    case bubblePop = "bubble_pop", squeak = "squeak", softTumble = "soft_tumble", whoosh = "gentle_whoosh"
    case hiccup = "cartoon_hiccup", sneeze = "cartoon_sneeze", quack = "duck_quack_cartoon", footsteps = "tiny_footsteps", doorMagic = "door_magic"

    var category: OopsyAudioCategory { self == .jingle ? .music : .sfx }
    var resource: String { "oopsy_preview_\(rawValue)" }
    var url: URL? { Bundle.main.url(forResource: resource, withExtension: "wav") }
}

enum OopsyPreviewAudio {
    /// Developer-only (-devGames plus -devOopsyHome). Off for every child, even though the Oopsy home is now the home.
    static var enabled: Bool { OopsyBrand.showsDevPreview }
    /// Gentler than approved cues: preview files are drafts and have not had device listening QA.
    static let gain: Float = 0.55
    /// At most this many effects at once, so funny sounds never pile up.
    static let maxEffects = 2

    /// The preview sounds for a cue, in order with their start delays. Voice cues get none: no voice is chosen.
    static func sounds(for cue: OopsyCue) -> [(OopsyPreviewSound, Double)] {
        switch cue {
        case .homeJingle: return [(.jingle, 0)]
        case .funDoor: return [(.funBoing, 0), (.doorMagic, 0.35)]
        case .learningDoor: return [(.learningChime, 0), (.doorMagic, 0.35)]
        case .completed: return [(.celebration, 0)]
        case .incorrect: return [(.hiccup, 0)]
        case .correct: return [(.starSparkle, 0)]
        default: return []
        }
    }
    /// A funny sound for each of Oopsy's mistakes (sound effects switch).
    static func sound(for m: OopsyMoment, turn: Int) -> OopsyPreviewSound {
        switch m {
        case .giggle: return turn % 2 == 0 ? .bubblePop : .quack
        case .dance: return .footsteps
        case .sneeze: return .sneeze
        case .tumble: return .softTumble
        case .shoeOnHead: return .squeak
        case .upsideDownBook: return .whoosh
        }
    }
}

final class OopsyAudio {
    static let shared = OopsyAudio()
    private var musicEnds = Date.distantPast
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
        // narration never talks over the jingle: a voice cue waits for it to finish
        if cue.category == .voice, Self.allowed(.voice), musicEnds > Date() {
            DispatchQueue.main.asyncAfter(deadline: .now() + musicEnds.timeIntervalSinceNow + 0.1) { [weak self] in self?.play(cue) }
            return
        }
        if OopsyPreviewAudio.enabled { playPreview(OopsyPreviewAudio.sounds(for: cue)) }
        guard Self.allowed(cue.category) else { return }
        turn += 1
        let line = cue.lines.isEmpty ? nil : cue.lines[turn % cue.lines.count]
        let variant = cue.lines.isEmpty ? 1 : (turn % cue.lines.count) + 1
        if let url = approvedURL(cue, variant) ?? approvedURL(cue, 1) {
            playFile(url, cue.category)
            return
        }
        let previewed = OopsyPreviewAudio.enabled && !OopsyPreviewAudio.sounds(for: cue).isEmpty
        switch cue {
        case .homeJingle: break                                   // no music until the jingle is approved
        case _ where previewed && cue.category == .sfx: break   // the preview door sounds already played
        case .funDoor: Sfx.boing(); DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { Sfx.giggle() }
        case .learningDoor: Sfx.sparkle(); Sfx.chime()
        case .mascotGiggle, .signatureLaugh: Sfx.giggle()
        default: if let line { stopVoice(); Phonics.shared.say(line) }
        }
    }

    /// Oopsy's funny mistake: in the developer preview its own sound, otherwise the giggle.
    func playMoment(_ m: OopsyMoment) {
        guard OopsyPreviewAudio.enabled else { play(.mascotGiggle); return }
        turn += 1; playPreview([(OopsyPreviewAudio.sound(for: m, turn: turn), 0)])
    }

    /// Any new narration also quietly ends the jingle, so voice and music never overlap.
    func stopVoice(keepingNarrator: Bool = false) {
        voice?.stop(); voice = nil; Phonics.shared.stop(); VoiceLibrary.shared.stop()
        if !keepingNarrator { LearningNarrator.shared.stop() }   // one voice at a time across the app
        if let m = music, m.isPlaying { m.setVolume(0, fadeDuration: 0.25); DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { m.stop() } }
        music = nil; musicEnds = .distantPast
    }

    private func playPreview(_ list: [(OopsyPreviewSound, Double)]) {
        for (s, delay) in list {
            DispatchQueue.main.asyncAfter(deadline: .now() + delay) { [weak self] in
                guard let self, Self.allowed(s.category), let url = s.url, let p = try? AVAudioPlayer(contentsOf: url) else { return }
                p.volume = OopsyPreviewAudio.gain * Float(AppSettings.volume)
                if s.category == .music {
                    self.music?.stop(); self.music = p; self.musicEnds = Date().addingTimeInterval(p.duration)
                } else {
                    self.effects.removeAll { !$0.isPlaying }
                    guard self.effects.count < OopsyPreviewAudio.maxEffects else { return }   // never a pile-up
                    self.effects.append(p)
                }
                p.play()
            }
        }
    }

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
