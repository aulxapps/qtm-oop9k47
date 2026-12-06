import AVFoundation

/// Australian-English phonics voice. Letter *sounds* are spoken from IPA (no added "uh" on consonants:
/// continuants are held — "mmm", "sss" — and stops are clipped), using the best installed en-AU voice.
final class Phonics {
    static let shared = Phonics()
    private let synth = AVSpeechSynthesizer()
    /// True while this voice is talking (background music ducks under it).
    var isSpeaking: Bool { synth.isSpeaking }
    private lazy var voice: AVSpeechSynthesisVoice? = {
        // The teacher: a warm female Australian device voice, best quality installed (enhanced/premium when a parent has
        // downloaded one). Never a novelty voice or a Personal Voice. Offline; nothing recorded or downloaded by OOPSY.
        let au = AVSpeechSynthesisVoice.speechVoices().filter {
            $0.language == "en-AU" && !$0.identifier.contains("speech.synthesis.voice.") && !$0.identifier.lowercased().contains("eloquence")
                && !$0.voiceTraits.contains(.isPersonalVoice) && !$0.voiceTraits.contains(.isNoveltyVoice)
        }
        func rank(_ v: AVSpeechSynthesisVoice) -> Int { v.quality.rawValue * 10 + (v.gender == .female ? 1 : 0) }
        return au.max { rank($0) < rank($1) } ?? AVSpeechSynthesisVoice(language: "en-AU")
    }()

    /// IPA for each letter's main sound in Australian English (short vowels: æ e ɪ ɔ ɐ).
    static let ipa: [Character: String] = [
        "a": "æ", "b": "b", "c": "k", "d": "d", "e": "e", "f": "fː", "g": "ɡ", "h": "h", "i": "ɪ",
        "j": "dʒ", "k": "k", "l": "lː", "m": "mː", "n": "nː", "o": "ɔ", "p": "p", "q": "kw", "r": "ɹː",
        "s": "sː", "t": "t", "u": "ɐ", "v": "vː", "w": "w", "x": "ks", "y": "j", "z": "zː",
    ]

    private func utterance(_ text: String, ipa: String? = nil, rate: Float = 0.42, pitch: Float = 1.12) -> AVSpeechUtterance {
        VoiceLibrary.shared.stop() // includes IPA and multi-utterance teaching paths
        RouteAudio.noteSpeech()                                   // every Phonics line passes here: tells RouteAudio a game spoke
        let u: AVSpeechUtterance
        if let ipa {
            let s = NSAttributedString(string: text, attributes: [NSAttributedString.Key(AVSpeechSynthesisIPANotationAttribute): ipa])
            u = AVSpeechUtterance(attributedString: s)
        } else {
            u = AVSpeechUtterance(string: text)
        }
        u.voice = voice
        u.rate = rate
        u.pitchMultiplier = pitch
        u.postUtteranceDelay = 0.12
        return u
    }

    private var muted: Bool { !AppSettings.soundEnabled || !AppSettings.voiceEnabled || FunnyVoice.suppressed }

    func stop() { synth.stopSpeaking(at: .immediate) }

    /// Plain sentence in the Australian voice.
    func say(_ text: String, interrupt: Bool = true) {
        guard !muted else { return }
        LearningNarrator.shared.stop()
        if interrupt { stop(); VoiceLibrary.shared.stop() }
        if VoiceLibrary.shared.playTeacherLineIfRecorded(text) { return }   // approved recording of these exact words
        synth.speak(utterance(text))
    }

    /// Just the sound of a letter, e.g. sound("m") → "mmm".
    func sound(_ letter: Character, interrupt: Bool = true) {
        guard !muted, let ipa = Self.ipa[Character(letter.lowercased())] else { return }
        LearningNarrator.shared.stop()
        if interrupt { stop() }
        synth.speak(utterance(String(letter), ipa: ipa, rate: 0.36))
    }

    /// "A … æ … apple" — letter name, its sound, then the word.
    func letterWord(_ letter: Character, word: String) {
        guard !muted else { return }
        LearningNarrator.shared.stop()
        stop()
        synth.speak(utterance(String(letter).uppercased()))
        if let ipa = Self.ipa[Character(letter.lowercased())] { synth.speak(utterance(String(letter), ipa: ipa, rate: 0.36)) }
        synth.speak(utterance(word))
    }

    /// Word with its first sound emphasised: "æ, æ, apple". (X words end in the sound.)
    func word(_ word: String, letter: Character) {
        guard !muted else { return }
        LearningNarrator.shared.stop()
        stop()
        if let ipa = Self.ipa[Character(letter.lowercased())] {
            synth.speak(utterance(String(letter), ipa: ipa, rate: 0.36))
            synth.speak(utterance(String(letter), ipa: ipa, rate: 0.36))
        }
        synth.speak(utterance(word))
    }

    /// Speaks a planned sequence (see AlphabetLoop): words, letter sounds (IPA, no added "uh") and letter names.
    func speak(_ parts: [AlphabetLoop.Part]) {
        guard !muted, !parts.isEmpty else { return }
        LearningNarrator.shared.stop()
        stop()
        for p in parts {
            switch p {
            case .word(let w): synth.speak(utterance(w))
            case .letterName(let l): synth.speak(utterance(String(l).uppercased()))
            case .sound(let l):
                if let ipa = Self.ipa[Character(l.lowercased())] { synth.speak(utterance(String(l), ipa: ipa, rate: 0.36)) }
            }
        }
    }

    /// Sounds out a short word then blends it: "k … æ … t … cat".
    func blend(_ letters: [Character], word: String) {
        guard !muted else { return }
        LearningNarrator.shared.stop()
        stop()
        for l in letters { if let ipa = Self.ipa[Character(l.lowercased())] { synth.speak(utterance(String(l), ipa: ipa, rate: 0.34)) } }
        synth.speak(utterance(word, rate: 0.4))
    }

    func count(_ n: Int) { say(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"][max(0, min(10, n))] + "!") }
}
