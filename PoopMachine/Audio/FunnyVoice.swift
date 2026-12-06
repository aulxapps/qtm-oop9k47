import AVFoundation
import QuartzCore

/// Says the funny words out loud in a high, silly voice, using the on-device speech synthesizer
/// (works offline; nothing leaves the phone). Rate-limited so it never chatters non-stop.
final class FunnyVoice {
    static let shared = FunnyVoice()
    /// Set while a game is being run off-screen (e.g. to snapshot a library cover).
    static var suppressed = false
    private let synth = AVSpeechSynthesizer()
    /// True while this voice is talking (background music ducks under it).
    var isSpeaking: Bool { synth.isSpeaking }
    private var lastSpoke: CFTimeInterval = 0
    private lazy var voice: AVSpeechSynthesisVoice? = {
        AVSpeechSynthesisVoice(language: "en-AU") ?? AVSpeechSynthesisVoice(language: "en-US")
    }()

    /// Silly exclamations. Skipped if anything was said very recently (never interrupts teaching).
    func say(_ text: String, minGap: CFTimeInterval = 1.6) {
        guard AppSettings.soundEnabled, AppSettings.voiceEnabled else { return }
        let now = CACurrentMediaTime()
        guard now - lastSpoke > minGap, now > teachingUntil, !VoiceLibrary.shared.isPlaying else { return }
        speak(text, pitch: 1.75, rate: 0.5)
    }

    /// Clear, friendly teaching voice ("B is for Ball!"). Always speaks, interrupting chatter.
    func teach(_ text: String) {
        guard AppSettings.soundEnabled else { return }
        speak(text, pitch: 1.2, rate: 0.42)
        teachingUntil = CACurrentMediaTime() + 1.2 + Double(text.count) * 0.06
    }

    private var teachingUntil: CFTimeInterval = 0
    /// Keeps silly chatter quiet while another voice teaches (used by FeedbackVoice sequences).
    func holdChatter(_ seconds: Double) { teachingUntil = max(teachingUntil, CACurrentMediaTime() + seconds) }

    /// A route line (RouteAudio invitation/reaction) in the silly voice. Unlike say(), it holds off the engine's tap
    /// chatter (say()) for its own length, so a cheer is not cut mid-word by "Wheee!"; teaching (teach(), Phonics,
    /// the narrator) still always wins.
    func line(_ text: String, as character: CharacterVoice = .oopsy) {
        guard AppSettings.soundEnabled, AppSettings.voiceEnabled else { return }
        let who = CharacterVoice.enabled ? character : .oopsy
        let p = who.profile
        speak(text, pitch: p.pitch, rate: p.rate, voice: who == .oopsy ? nil : CharacterVoice.deviceVoice(for: p.accent))
        teachingUntil = max(teachingUntil, CACurrentMediaTime() + Self.chatterHold(for: text))
    }
    static func chatterHold(for text: String) -> CFTimeInterval { 0.8 + Double(text.count) * 0.065 }

    /// A parent previewing a character (grown-ups settings): plays even with the child's talking voice off, never with
    /// Sounds off.
    func preview(_ character: CharacterVoice) {
        guard AppSettings.soundEnabled else { return }
        let p = character.profile
        speak(p.sample, pitch: p.pitch, rate: p.rate, voice: character == .oopsy ? nil : CharacterVoice.deviceVoice(for: p.accent))
    }

    /// Stops anything mid-sentence (leaving, pausing or backgrounding a game).
    func stop() { synth.stopSpeaking(at: .immediate) }

    private func speak(_ text: String, pitch: Float, rate: Float, voice override: AVSpeechSynthesisVoice? = nil) {
        guard !Self.suppressed else { return }
        lastSpoke = CACurrentMediaTime()
        if VoiceLibrary.shared.playLineIfRecorded(text) { return }      // approved recording of these exact words (offline)
        VoiceLibrary.shared.stop() // a device-speech fallback must not overlap a recorded line
        RouteAudio.noteSpeech()
        if synth.isSpeaking { synth.stopSpeaking(at: .immediate) }
        let u = AVSpeechUtterance(string: text)
        u.voice = override ?? voice
        u.pitchMultiplier = pitch
        u.rate = rate
        u.volume = Float(max(0.3, min(1, AppSettings.volume)))
        synth.speak(u)
    }
}
