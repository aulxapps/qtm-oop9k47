import AVFoundation
import QuartzCore

/// Low-latency, polyphonic one-shot player. A pool of player nodes lets many sounds overlap
/// (a toddler mashing with ten fingers), and the oldest voice is reused when the pool is full.
/// All calls come from the main thread.
final class SoundEngine: NSObject {
    static let shared = SoundEngine()
    /// Set while a game is being run off-screen (e.g. to snapshot a library cover).
    static var suppressed = false

    private let engine = AVAudioEngine()
    private let format = AVAudioFormat(standardFormatWithSampleRate: Synth.sampleRate, channels: 1)!
    private var players: [AVAudioPlayerNode] = []
    private var nextPlayer = 0
    private var cache: [Sound: AVAudioPCMBuffer] = [:]
    private var lastPlayed: [Sound: CFTimeInterval] = [:]
    private var configured = false

    func start() {
        configureIfNeeded()
        startEngineIfNeeded()
        for s in [Sound.pop(0), .pop(2), .click, .whoosh, .boing, .toot(0), .giggle(0), .chime(84)] { _ = buffer(for: s) }
    }

    private func configureIfNeeded() {
        guard !configured else { return }
        configured = true
        let session = AVAudioSession.sharedInstance()
        // .playback so sounds play even with the ring/silent switch on (parents can mute in Parent Settings).
        try? session.setCategory(.playback, mode: .default, options: [.mixWithOthers])
        try? session.setActive(true)

        for _ in 0..<24 {
            let p = AVAudioPlayerNode()
            engine.attach(p)
            engine.connect(p, to: engine.mainMixerNode, format: format)
            players.append(p)
        }
        applySettings()

        NotificationCenter.default.addObserver(self, selector: #selector(handleInterruption(_:)),
                                               name: AVAudioSession.interruptionNotification, object: session)
        NotificationCenter.default.addObserver(self, selector: #selector(handleConfigurationChange(_:)),
                                               name: .AVAudioEngineConfigurationChange, object: engine)
    }

    func startEngineIfNeeded() {
        guard configured else { return }
        if !engine.isRunning {
            engine.prepare()
            do { try engine.start() } catch { return }
        }
        for p in players where !p.isPlaying { p.play() }
    }

    func applySettings() {
        // Capped below full scale to keep things gentle on little ears.
        engine.mainMixerNode.outputVolume = Float(max(0, min(1, AppSettings.volume))) * 0.85
        LoopChannel.shared.applySettings()
    }

    func play(_ sound: Sound, volume: Float = 1, minInterval: CFTimeInterval = 0.03) {
        guard AppSettings.soundEnabled, !Self.suppressed else { return }
        let now = CACurrentMediaTime()
        if let last = lastPlayed[sound], now - last < minInterval { return }
        lastPlayed[sound] = now

        startEngineIfNeeded()
        guard engine.isRunning, let buffer = buffer(for: sound) else { return }
        let player = players[nextPlayer]
        nextPlayer = (nextPlayer + 1) % players.count
        player.volume = volume
        player.scheduleBuffer(buffer, at: nil, options: .interrupts, completionHandler: nil)
        if !player.isPlaying { player.play() }
    }

    private func buffer(for sound: Sound) -> AVAudioPCMBuffer? {
        if let b = cache[sound] { return b }
        if case .sample(let name) = sound {
            guard let b = Self.loadSample(name, format: format) else { return nil }
            cache[sound] = b
            return b
        }
        let samples = Synth.samples(for: sound)
        guard !samples.isEmpty,
              let b = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(samples.count)),
              let channel = b.floatChannelData?[0] else { return nil }
        b.frameLength = AVAudioFrameCount(samples.count)
        samples.withUnsafeBufferPointer { src in
            channel.update(from: src.baseAddress!, count: samples.count)
        }
        cache[sound] = b
        return b
    }

    /// Reads a bundled one-shot (mono 44.1 kHz WAV) into a buffer in the engine's format. Returns nil (the caller then
    /// stays silent or uses its synthesised sound) if the file is missing or in any other format.
    static func loadSample(_ name: String, format: AVAudioFormat) -> AVAudioPCMBuffer? {
        guard let url = Bundle.main.url(forResource: name, withExtension: "wav"),
              let file = try? AVAudioFile(forReading: url),
              file.processingFormat.sampleRate == format.sampleRate, file.processingFormat.channelCount == format.channelCount,
              file.length > 0, file.length < 44_100 * 3,
              let b = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length)),
              (try? file.read(into: b)) != nil, b.frameLength > 0,
              b.format.commonFormat == format.commonFormat, b.format.isInterleaved == format.isInterleaved else { return nil }
        return b
    }

    @objc private func handleInterruption(_ note: Notification) {
        guard let raw = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
              let type = AVAudioSession.InterruptionType(rawValue: raw), type == .ended else { return }
        DispatchQueue.main.async {
            try? AVAudioSession.sharedInstance().setActive(true)
            self.startEngineIfNeeded()
        }
    }

    @objc private func handleConfigurationChange(_ note: Notification) {
        DispatchQueue.main.async { self.startEngineIfNeeded() }
    }
}
