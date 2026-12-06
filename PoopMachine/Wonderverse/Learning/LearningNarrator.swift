import AVFoundation
import UIKit

/// Learning narration and gentle personalisation (owner direction, 5 Dec 2026). DEVELOPER-ONLY until the owner
/// approves: `LearningNarration.enabled` follows the developer games switch, so children never hear it yet.
///
/// Teach before asking: each new word is shown and said clearly and slowly ("This is a lion. Lion!") with its card
/// gently bouncing in time, then the question comes. A right answer is celebrated; a wrong one is answered warmly by
/// showing and saying the right one, then the child tries again. Tapping the question replays the last teaching line.
/// One voice at a time: starting a line stops every other voice in the app. Music ducks under it (OopsyMusic).
/// The teaching voice is the device's own offline Australian voice (a clear, warm female voice when the device has
/// one), separate from Oopsy's playful reactions; no recorded or generated character voice until Deep chooses one.
enum LearningNarration {
    static var enabled: Bool { GameCatalog.showsInDevelopment }
}

/// The child's first name or nickname for occasional praise. OPT-IN, set by a grown-up behind the parental gate,
/// stored only on this device (UserDefaults, never synced, sent or logged), and erasable at any time.
enum ChildName {
    static let nameKey = "learningChildNickname"
    static let remarksKey = "learningPersonalRemarks"
    static let maxLength = 20

    /// A tidy first name or nickname, or nil if it is empty or not a plain name (letters, spaces, hyphen, apostrophe).
    static func clean(_ raw: String) -> String? {
        let t = raw.trimmingCharacters(in: .whitespacesAndNewlines).split(whereSeparator: \.isWhitespace).joined(separator: " ")
        guard !t.isEmpty, t.count <= maxLength else { return nil }
        let allowed = CharacterSet.letters.union(.init(charactersIn: " -'’"))
        guard t.unicodeScalars.allSatisfy(allowed.contains) else { return nil }
        return t
    }
    static var stored: String? { UserDefaults.standard.string(forKey: nameKey) }
    /// Saves a cleaned name; false (and nothing saved) when it is not a plain name.
    @discardableResult static func save(_ raw: String, defaults: UserDefaults = .standard) -> Bool {
        guard let n = clean(raw) else { return false }
        defaults.set(n, forKey: nameKey); return true
    }
    /// Removes the name and turns personal remarks off.
    static func clear(defaults: UserDefaults = .standard) { defaults.removeObject(forKey: nameKey); defaults.set(false, forKey: remarksKey) }
    /// Off until a grown-up turns it on.
    static func remarksOn(_ d: UserDefaults = .standard) -> Bool { d.object(forKey: remarksKey) as? Bool ?? false }
    /// The name to use in praise right now, or nil (feature off, remarks off, or no name).
    static func forRemarks(_ d: UserDefaults = .standard) -> String? {
        // Production opt-in: a grown-up entered the name (first-launch questions or Grown-ups settings) and remarks are on.
        guard remarksOn(d), let n = d.string(forKey: nameKey), let c = clean(n) else { return nil }
        return c
    }
}

/// Every line the teacher voice says. Plain functions so they are easy to test.
enum LearningLines {
    enum Kind { case thing, colour, shape, letter, number }

    static func article(_ w: String) -> String { "aeiou".contains(w.lowercased().first ?? "x") ? "an" : "a" }
    /// "This is a lion." then, slower, "Lion!" (colours and shapes have no article).
    static func teach(_ word: String, kind: Kind = .thing) -> [String] {
        let w = word.trimmingCharacters(in: .whitespaces); guard !w.isEmpty else { return [] }
        let cap = w.prefix(1).uppercased() + w.dropFirst()
        switch kind {
        case .thing: return ["This is \(article(w)) \(w).", "\(cap)!"]
        case .colour: return ["This colour is \(w).", "\(cap)!"]
        case .shape: return ["This shape is \(article(w)) \(w).", "\(cap)!"]
        case .letter: return ["This is the letter \(w.uppercased())."]     // the sound itself is spoken from IPA by the narrator
        case .number: return count(Int(w) ?? 0, of: nil)
        }
    }
    /// "One, two, three. Three!" (with the things, if given: "Three apples!").
    static func count(_ n: Int, of noun: String?) -> [String] {
        guard (1...20).contains(n) else { return [] }
        let f = NumberFormatter(); f.numberStyle = .spellOut; f.locale = Locale(identifier: "en_AU")
        let words = (1...n).map { f.string(from: NSNumber(value: $0)) ?? "\($0)" }
        let last = words.last!.prefix(1).uppercased() + words.last!.dropFirst()
        return [words.joined(separator: ", ") + ".", noun.map { "\(last) \(n == 1 ? $0 : $0 + "s")!" } ?? "\(last)!"]
    }
    static let praiseLines = ["Yes! Well done!", "You did it!", "That's right!", "Hooray!", "Super!"]
    static let namedPraise = ["Good job, %@! You're doing really well!", "Well done, %@!", "That's it, %@! Great listening!"]
    /// Praise for the n-th right answer. The name, if any, is used only now and then (every third time) so it stays
    /// special; without a name the line simply reads naturally.
    static func praise(_ n: Int, name: String?) -> String {
        if let name, n % 3 == 2 { return String(format: namedPraise[(n / 3) % namedPraise.count], name) }
        return praiseLines[n % praiseLines.count]
    }
    /// A wrong choice: warmly show the right answer, then try again. Never "wrong", "no" or "bad".
    static func model(_ right: String) -> [String] { ["Nearly! This one is \(right).", "Let's try again."] }
}

/// Short, true, toddler-friendly facts for vocabulary words (candidate copy supplied by the owner's team, 5 Dec 2026;
/// bundled as VocabularyFacts.json, reviewed for language and locale before release). Read after the word itself.
enum VocabularyFacts {
    private struct File: Decodable { struct E: Decodable { let id: String; let word: String; let fact: String }; let entries: [E] }
    static let byWord: [String: String] = {
        guard let url = Bundle.main.url(forResource: "VocabularyFacts", withExtension: "json"), let d = try? Data(contentsOf: url),
              let f = try? JSONDecoder().decode(File.self, from: d) else { return [:] }
        return Dictionary(f.entries.map { ($0.word.lowercased(), $0.fact) }, uniquingKeysWith: { a, _ in a })
    }()
    static func fact(_ word: String) -> String? { byWord[word.lowercased()] }
}

/// Short synthetic instrument sounds (owner pack, 5 Dec 2026; audio/review/oopsy-instrument-preview/): approximations,
/// not recordings. Played only when the child ASKS (tapping the question replays the teaching, then the sound follows
/// once the voice has finished), never over a voice, only in the developer preview and with sound effects on.
/// The microphone has no sound on purpose: it is not an instrument and must never suggest recording.
enum InstrumentSounds {
    static let words: [String] = ["castanets", "cymbals", "harmonica", "harp", "maracas", "music box", "piano", "recorder",
                                  "saxophone", "tambourine", "ukulele", "whistle", "xylophone"]
    static func url(_ word: String) -> URL? {
        Bundle.main.url(forResource: "oopsy_instrument_" + word.replacingOccurrences(of: " ", with: "_"), withExtension: "wav")
    }
    /// The first instrument named in some lines, if any.
    static func word(in lines: [String]) -> String? {
        let t = lines.joined(separator: " ").lowercased()
        return words.first { t.contains(" \($0)") }
    }
    static var allowed: Bool { LearningNarration.enabled && OopsyAudio.allowed(.sfx) }
}

/// Speaks teaching lines one after another on one synthesizer, telling the game which line has started so it can
/// highlight the thing being named.
final class LearningNarrator: NSObject, AVSpeechSynthesizerDelegate {
    static let shared = LearningNarrator()
    private let synth = AVSpeechSynthesizer()
    private var cues: [ObjectIdentifier: () -> Void] = [:]
    private(set) var lastLines: [(String, (() -> Void)?)] = []
    private var soundAfter: String?
    private var player: AVAudioPlayer?
    var isNarrating: Bool { synth.isSpeaking }

    /// A clear, warm teacher voice: the best installed Australian English voice, preferring a female one.
    private lazy var voice: AVSpeechSynthesisVoice? = {
        let au = AVSpeechSynthesisVoice.speechVoices().filter { $0.language == "en-AU" }
        let best = au.filter { $0.gender == .female }.max { $0.quality.rawValue < $1.quality.rawValue } ?? au.max { $0.quality.rawValue < $1.quality.rawValue }
        return best ?? AVSpeechSynthesisVoice(language: "en-AU")
    }()

    override init() { super.init(); synth.delegate = self }

    static var allowed: Bool { AppSettings.soundEnabled && AppSettings.voiceEnabled }

    /// Says lines in order, each with an optional cue run as it starts (for highlighting). Stops every other voice first.
    func say(_ lines: [(String, (() -> Void)?)]) {
        stop()
        guard Self.allowed, !lines.isEmpty else { lines.forEach { $0.1?() }; return }
        Phonics.shared.stop(); OopsyAudio.shared.stopVoice(keepingNarrator: true)
        lastLines = lines
        for l in lines {
            let u = AVSpeechUtterance(string: l.0)
            u.voice = voice; u.pitchMultiplier = 1.05
            u.rate = l.0.split(separator: " ").count == 1 ? 0.34 : 0.42      // a word on its own ("Lion!") is said slowest
            u.postUtteranceDelay = 0.25
            if let cue = l.1 { cues[ObjectIdentifier(u)] = cue }
            RouteAudio.noteSpeech(); synth.speak(u)
        }
    }
    func say(_ line: String) { say([(line, nil)]) }
    /// Teaches one word with its highlight.
    func teach(_ word: String, kind: LearningLines.Kind = .thing, highlight: (() -> Void)? = nil) {
        say(LearningLines.teach(word, kind: kind).enumerated().map { ($0.element, $0.offset == 0 ? highlight : nil) })
    }
    /// The letter's name, then its SOUND from IPA (not its name), e.g. "This is the letter M." then "mmm".
    func teachLetter(_ c: Character, highlight: (() -> Void)? = nil) {
        stop()
        guard Self.allowed else { highlight?(); return }
        say([(LearningLines.teach(String(c), kind: .letter)[0], highlight)])
        if let ipa = Phonics.ipa[Character(c.lowercased())] {
            let s = NSAttributedString(string: String(c).lowercased(), attributes: [NSAttributedString.Key(AVSpeechSynthesisIPANotationAttribute): ipa])
            let u = AVSpeechUtterance(attributedString: s); u.voice = voice; u.rate = 0.3; RouteAudio.noteSpeech(); synth.speak(u)
        }
    }
    /// Deliberate replay of a live letter instruction. Unlike replay(), this preserves the IPA sound,
    /// not just the stored plain-text line, and never uses another game's lastLines.
    func replayLetterInstruction(_ c: Character, instruction: String) {
        guard Self.allowed else { return }
        teachLetter(c)
        let u = AVSpeechUtterance(string: instruction)
        u.voice = voice; u.pitchMultiplier = 1.05; u.rate = 0.42; u.postUtteranceDelay = 0.25
        RouteAudio.noteSpeech(); synth.speak(u)
    }
    /// Plays the last teaching again (the child can replay at any time).
    func replay() {
        guard !lastLines.isEmpty else { return }
        let lines = lastLines; say(lines)
        soundAfter = InstrumentSounds.allowed ? InstrumentSounds.word(in: lines.map { $0.0 }) : nil   // the child asked: play it after the voice
    }
    func stop() { synth.stopSpeaking(at: .immediate); cues = [:]; soundAfter = nil; player?.stop() }

    func speechSynthesizer(_ s: AVSpeechSynthesizer, didFinish u: AVSpeechUtterance) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) { [weak self] in
            guard let self, !self.synth.isSpeaking, let w = self.soundAfter, let url = InstrumentSounds.url(w),
                  let p = try? AVAudioPlayer(contentsOf: url) else { return }
            self.soundAfter = nil; p.volume = 0.6 * Float(AppSettings.volume); p.play(); self.player = p   // once, after the last line, never over a voice
        }
    }

    func speechSynthesizer(_ s: AVSpeechSynthesizer, didStart u: AVSpeechUtterance) {
        if let cue = cues.removeValue(forKey: ObjectIdentifier(u)) { DispatchQueue.main.async(execute: cue) }
    }
}
