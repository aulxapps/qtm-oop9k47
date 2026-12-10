import AVFoundation

/// Australian-English phonics voice. Letter *sounds* are spoken from IPA (no added "uh" on consonants:
/// continuants are held — "mmm", "sss" — and stops are clipped), using the best installed en-AU voice.
final class Phonics: NSObject {
    static let shared = Phonics()
    private let synth = AVSpeechSynthesizer()

    /// One step of a spoken teaching sequence. Letter NAMES and WORDS use the approved recording of those exact words
    /// when there is one (VoiceLibrary: "A", "Zed" spoken as the teacher recorded it, "Apple"); letter SOUNDS are always
    /// the device voice reading IPA, so true phonics never depends on a recording. Steps play strictly one after another.
    enum Step: Equatable { case name(Character), word(String, rate: Float), sound(Character, rate: Float), line(String) }
    private var queue: [Step] = []
    private var run = 0                          // a new sequence invalidates callbacks from the old one
    private var pending: AVSpeechUtterance?      // the utterance whose end continues the sequence

    override init() {
        super.init()
        synth.delegate = self
    }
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

    /// A word whose device-voice pronunciation needs help (WordBook.pronunciation): the approved recording when there is
    /// one, otherwise the device voice reading the given IPA ("lead" as in a dog's lead, never the metal).
    func say(_ text: String, ipa: String?) {
        guard let ipa else { say(text); return }
        guard !muted else { return }
        LearningNarrator.shared.stop()
        stop(); VoiceLibrary.shared.stop()
        if VoiceLibrary.shared.playTeacherLineIfRecorded(text) { return }
        synth.speak(utterance(text, ipa: ipa))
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
        play([.name(letter), .sound(letter, rate: 0.36), .word(word, rate: 0.42)])
    }

    /// Word with its first sound emphasised: "æ, æ, apple". (X words end in the sound.)
    func word(_ word: String, letter: Character) {
        play([.sound(letter, rate: 0.36), .sound(letter, rate: 0.36), .word(word, rate: 0.42)])
    }

    /// Speaks a planned sequence (see AlphabetLoop): words, letter sounds (IPA, no added "uh") and letter names.
    func speak(_ parts: [AlphabetLoop.Part]) { play(Self.steps(for: parts)) }

    /// Pure mapping, unit-tested: names and words may use recordings, sounds are always device IPA.
    static func steps(for parts: [AlphabetLoop.Part]) -> [Step] {
        parts.map {
            switch $0 {
            case .word(let w): return .word(w, rate: 0.42)
            case .letterName(let l): return .name(l)
            case .sound(let l): return .sound(l, rate: 0.36)
            }
        }
    }

    /// Sounds out a short word then blends it: "k … æ … t … cat".
    func blend(_ letters: [Character], word: String) {
        play(letters.map { .sound($0, rate: 0.34) } + [.word(word, rate: 0.4)])
    }

    /// Runs a sequence: interrupts any speech or recording first, then plays each step after the previous one ends.
    func play(_ steps: [Step]) {
        guard !muted, !steps.isEmpty else { return }
        LearningNarrator.shared.stop()
        stop(); VoiceLibrary.shared.stop()
        run += 1; queue = steps; pending = nil
        next(run)
    }

    private func next(_ token: Int) {
        guard token == run, !muted else { return }
        while let step = queue.first {
            queue.removeFirst()
            let after: () -> Void = { [weak self] in
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.12) { self?.next(token) }
            }
            switch step {
            case .name(let l):
                let n = String(l).uppercased()
                if VoiceLibrary.shared.playLineIfRecorded(n, then: after) { return }
                speakStep(utterance(n))
                return
            case .word(let w, let rate):
                if VoiceLibrary.shared.playLineIfRecorded(w, then: after) { return }
                speakStep(utterance(w, rate: rate))
                return
            case .line(let s):                                   // a whole sentence: its recording if there is one
                if VoiceLibrary.shared.playLineIfRecorded(s, then: after) { return }
                speakStep(utterance(s))
                return
            case .sound(let l, let rate):
                guard let ipa = Self.ipa[Character(l.lowercased())] else { continue }   // no sound for this letter: skip it
                speakStep(utterance(String(l), ipa: ipa, rate: rate))
                return
            }
        }
    }

    private func speakStep(_ u: AVSpeechUtterance) { pending = u; synth.speak(u) }


    func count(_ n: Int) { say(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"][max(0, min(10, n))] + "!") }
}

extension Phonics: AVSpeechSynthesizerDelegate {
    func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish u: AVSpeechUtterance) {
        DispatchQueue.main.async { [weak self] in
            guard let self, u === self.pending else { return }   // only the sequence's own step continues it
            self.pending = nil
            self.next(self.run)
        }
    }
}
