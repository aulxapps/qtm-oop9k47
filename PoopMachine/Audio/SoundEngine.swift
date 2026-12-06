import AVFoundation
import QuartzCore

/// Low-latency, polyphonic one-shot player. A pool of player nodes lets many sounds overlap
/// (a toddler mashing with ten fingers), and the oldest voice is reused when the pool is full.
/// All calls come from the main thread.
final class SoundEngine: NSObject {
    static let shared = SoundEngine()
    /// Set while a game is being run off-screen (e.g. to snapshot a library cover).
    static var suppressed = false
    /// True only while the app process is hosting the unit-test bundle (XCTest sets this variable in the host app;
    /// UI tests and real launches never have it). Unit tests need no sound, and on a freshly booted CI simulator
    /// touching the audio hardware during launch can abort the app (AURemoteIO::Initialize RPC timeout, found by
    /// Codemagic build 6b155123). Both audio engines stay unconfigured and silent then; play() already no-ops.
    static let hostsUnitTests = ProcessInfo.processInfo.environment["XCTestConfigurationFilePath"] != nil
    /// The UI tests launch the app with OOPSY_SILENT_AUDIO=1: on Codemagic's headless simulators the app aborted at
    /// launch inside AVAudioEngine.mainMixerNode (AUInterfaceBaseV3::Initialize, build 6b157436). Real launches never
    /// set it. With it, both engines stay unconfigured exactly as for unit tests; play() already no-ops.
    static let engineDisabled = hostsUnitTests || ProcessInfo.processInfo.environment["OOPSY_SILENT_AUDIO"] == "1"

    private let engine = AVAudioEngine()
    private let format = AVAudioFormat(standardFormatWithSampleRate: Synth.sampleRate, channels: 1)!
    private var players: [AVAudioPlayerNode] = []
    private var nextPlayer = 0
    private var cache: [Sound: AVAudioPCMBuffer] = [:]
    private var lastPlayed: [Sound: CFTimeInterval] = [:]
    private var configured = false

    func start() {
        guard !Self.engineDisabled else { return }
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
        // Capped below full scale to keep things gentle on little ears. Never wakes the audio hardware just to set a volume.
        if configured { engine.mainMixerNode.outputVolume = Float(max(0, min(1, AppSettings.volume))) * 0.85 }
        LoopChannel.shared.applySettings()
    }

    func play(_ sound: Sound, volume: Float = 1, minInterval: CFTimeInterval = 0.03) {
        guard AppSettings.soundEnabled, !Self.suppressed else { return }
        var sound = sound
        // Real animal recordings replace the synthesised voices wherever a game asks for one (moo, woof, quack…).
        if case .voice(let a) = sound, let fx = SampleFX.animal(a), canPlaySample(fx.file) { sound = .sample(fx.file) }
        if case .flush = sound, canPlaySample(SampleFX.flush.file) { sound = .sample(SampleFX.flush.file) }   // the toilet flush clip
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

    /// Reads a bundled one-shot WAV into a buffer in the engine's format (mono 44.1 kHz float), converting other rates
    /// or channel counts (the 24 kHz OopsyPreview clips, for example). Returns nil if the file is missing, empty,
    /// longer than 3 s or unreadable: callers then play their synthesised sound instead.
    static func loadSample(_ name: String, format: AVAudioFormat) -> AVAudioPCMBuffer? {
        guard let url = Bundle.main.url(forResource: name, withExtension: "wav"),
              let file = try? AVAudioFile(forReading: url),
              file.length > 0, Double(file.length) / file.processingFormat.sampleRate < 3,
              let src = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length)),
              (try? file.read(into: src)) != nil, src.frameLength > 0 else { return nil }
        let f = src.format
        if f.sampleRate == format.sampleRate, f.channelCount == format.channelCount,
           f.commonFormat == format.commonFormat, f.isInterleaved == format.isInterleaved { return src }
        guard let converter = AVAudioConverter(from: f, to: format) else { return nil }
        let capacity = AVAudioFrameCount(Double(src.frameLength) * format.sampleRate / f.sampleRate) + 1_024
        guard let out = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: capacity) else { return nil }
        var fed = false
        var error: NSError?
        let status = converter.convert(to: out, error: &error) { _, inputStatus in
            if fed { inputStatus.pointee = .endOfStream; return nil }
            fed = true; inputStatus.pointee = .haveData; return src
        }
        guard status != .error, error == nil, out.frameLength > 0 else { return nil }
        return out
    }

    /// Whether a bundled one-shot is available (checked once per name; a missing file is remembered).
    private var missingSamples: Set<String> = []
    func canPlaySample(_ name: String) -> Bool {
        if missingSamples.contains(name) { return false }
        if buffer(for: .sample(name)) != nil { return true }
        missingSamples.insert(name)
        return false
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
