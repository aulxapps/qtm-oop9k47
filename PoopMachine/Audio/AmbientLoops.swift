import AVFoundation
import UIKit

/// Continuous, seamless sound beds synthesised in code (no third-party audio, no licences):
/// tool sounds that last as long as a finger is down, plus a quiet room tone per game.
enum AmbientLoop: Hashable, CaseIterable {
    case waterSpray, scrub, dryerAir, garageTone, birdsong

    /// Loop length in seconds (whole cycles of every modulation, so the seam is inaudible).
    var length: Double { self == .birdsong ? 6 : 2 }
    /// Gentle default level: tool loops sit under narration, room tones barely above silence.
    var level: Float {
        switch self { case .waterSpray: 0.42; case .scrub: 0.32; case .dryerAir: 0.36; case .garageTone: 0.10; case .birdsong: 0.12 }
    }
}

extension Synth {
    /// Filtered noise / tone beds. Every modulator completes an integer number of cycles in `length`,
    /// and a 40 ms crossfade of the tail into the head removes any remaining click at the loop point.
    static func loopSamples(_ loop: AmbientLoop) -> [Float] {
        let n = Int(loop.length * sampleRate)
        let L = loop.length
        var out = [Float](repeating: 0, count: n)
        var seed: UInt32 = 0x9E37_79B9
        func rnd() -> Double { seed = seed &* 1_664_525 &+ 1_013_904_223; return Double(seed) / Double(UInt32.max) * 2 - 1 }
        var lp1 = 0.0, lp2 = 0.0, hp = 0.0, prev = 0.0
        func onePole(_ x: Double, _ state: inout Double, _ fc: Double) -> Double {
            let a = 1 - exp(-2 * Double.pi * fc / sampleRate); state += a * (x - state); return state
        }
        for i in 0..<n {
            let t = Double(i) / sampleRate
            let w = 2 * Double.pi * t / L               // one cycle per loop
            var s = 0.0
            switch loop {
            case .waterSpray:   // bright hiss with a soft pulsing spray
                let x = rnd()
                let low = onePole(x, &lp1, 5200)
                hp = 0.995 * (hp + low - prev); prev = low
                s = hp * (0.75 + 0.25 * sin(w * 8)) + onePole(rnd(), &lp2, 600) * 0.25
            case .scrub:        // bristly bursts, 4 strokes per second
                let stroke = pow(max(0, sin(w * 8)), 2)
                s = onePole(rnd(), &lp1, 2600) * (0.25 + 0.75 * stroke)
            case .dryerAir:     // warm wind with a low fan hum
                s = onePole(onePole(rnd(), &lp1, 900), &lp2, 1400) * (0.85 + 0.15 * sin(w * 2))
                  + 0.10 * sin(2 * Double.pi * 110 * t) + 0.05 * sin(2 * Double.pi * 220 * t)
            case .garageTone:   // soft room tone, barely there
                s = onePole(rnd(), &lp1, 300) * 0.8 + 0.04 * sin(2 * Double.pi * 55 * t)
            case .birdsong:     // three gentle chirp phrases per loop over a quiet breeze
                s = onePole(rnd(), &lp1, 400) * 0.25
                for (start, base) in [(0.6, 2600.0), (2.7, 3100.0), (4.4, 2800.0)] {
                    let u = t - start
                    if u > 0 && u < 0.36 {
                        let k = Int(u / 0.12), v = u - Double(k) * 0.12
                        if v < 0.08 { s += sin(2 * Double.pi * (base + 900 * v / 0.08) * v) * sin(Double.pi * v / 0.08) * 0.35 }
                    }
                }
            }
            out[i] = Float(s)
        }
        // crossfade tail → head for a seamless loop
        let xf = Int(0.04 * sampleRate)
        for i in 0..<xf {
            let g = Float(i) / Float(xf)
            out[i] = out[i] * g + out[n - xf + i] * (1 - g)
        }
        out.removeLast(xf)
        let peak = out.map(abs).max() ?? 1
        return peak > 0 ? out.map { $0 / peak * 0.6 } : out
    }
}

extension SoundEngine {
    /// Starts (or keeps) a loop, fading in. Safe to call every frame while a tool is held.
    func startLoop(_ loop: AmbientLoop, volume: Float = 1) { LoopChannel.shared.start(loop, volume: volume) }
    /// Fades a loop out over ~0.2 s.
    func stopLoop(_ loop: AmbientLoop) { LoopChannel.shared.stop(loop) }
    func stopAllLoops() { for l in AmbientLoop.allCases { LoopChannel.shared.stop(l) } }
}

/// One dedicated player per loop on its own engine, so loops never steal one-shot voices.
final class LoopChannel {
    static let shared = LoopChannel()
    private let engine = AVAudioEngine()
    private let format = AVAudioFormat(standardFormatWithSampleRate: Synth.sampleRate, channels: 1)!
    private var players: [AmbientLoop: AVAudioPlayerNode] = [:]
    private var targets: [AmbientLoop: Float] = [:]
    private var buffers: [AmbientLoop: AVAudioPCMBuffer] = [:]
    private var fader: Timer?

    private init() {
        let nc = NotificationCenter.default
        // A phone call / Siri / alarm stops the engine; so can a route change (headphones out) or the background.
        // Bring back whatever loops were playing once audio is ours again. Nothing restarts while paused at 0.
        nc.addObserver(forName: AVAudioSession.interruptionNotification, object: nil, queue: .main) { [weak self] n in
            guard let raw = n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
                  AVAudioSession.InterruptionType(rawValue: raw) == .ended else { return }
            self?.resume()
        }
        nc.addObserver(forName: .AVAudioEngineConfigurationChange, object: engine, queue: .main) { [weak self] _ in self?.resume() }
        nc.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { [weak self] _ in self?.resume() }
    }

    /// Restarts the engine and every loop whose target level is above zero (the rest stay silent).
    func resume() {
        let active = targets.filter { $0.value > 0 }.map(\.key)
        guard !active.isEmpty, AppSettings.soundEnabled, !SoundEngine.suppressed else { return }
        if !engine.isRunning { engine.prepare(); try? engine.start() }
        guard engine.isRunning else { return }
        for l in active {
            guard let p = players[l], let b = buffer(l) else { continue }
            p.stop()
            p.volume = 0
            p.scheduleBuffer(b, at: nil, options: .loops, completionHandler: nil)
            p.play()
        }
        runFader()
    }

    private func buffer(_ l: AmbientLoop) -> AVAudioPCMBuffer? {
        if let b = buffers[l] { return b }
        let s = Synth.loopSamples(l)
        guard let b = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(s.count)),
              let ch = b.floatChannelData?[0] else { return nil }
        b.frameLength = AVAudioFrameCount(s.count)
        s.withUnsafeBufferPointer { ch.update(from: $0.baseAddress!, count: s.count) }
        buffers[l] = b
        return b
    }

    func start(_ l: AmbientLoop, volume: Float) {
        guard AppSettings.soundEnabled, !SoundEngine.suppressed, !SoundEngine.hostsUnitTests else { return }
        targets[l] = l.level * volume
        if players[l] == nil {
            guard let b = buffer(l) else { return }
            let p = AVAudioPlayerNode()
            engine.attach(p); engine.connect(p, to: engine.mainMixerNode, format: format)
            players[l] = p
            if !engine.isRunning { engine.prepare(); try? engine.start() }
            guard engine.isRunning else { return }
            p.volume = 0
            p.scheduleBuffer(b, at: nil, options: .loops, completionHandler: nil)
            p.play()
        } else if let p = players[l], !p.isPlaying || !engine.isRunning, let b = buffer(l) {
            if !engine.isRunning { engine.prepare(); try? engine.start() }
            p.stop(); p.scheduleBuffer(b, at: nil, options: .loops, completionHandler: nil); p.play()
        }
        engine.mainMixerNode.outputVolume = Float(max(0, min(1, AppSettings.volume))) * 0.85
        runFader()
    }

    /// Parent Settings changed: follow the volume, and fall silent at once when sound is turned off.
    func applySettings() {
        guard !players.isEmpty else { return }                // nothing playing yet: don't wake the audio hardware
        engine.mainMixerNode.outputVolume = Float(max(0, min(1, AppSettings.volume))) * 0.85
        if !AppSettings.soundEnabled { for l in players.keys { stop(l) } }
    }

    func stop(_ l: AmbientLoop) {
        guard players[l] != nil else { return }
        targets[l] = 0
        runFader()
    }

    /// Moves every loop towards its target level in small steps (no clicks), pausing loops that reach zero.
    private func runFader() {
        guard fader == nil else { return }
        fader = Timer.scheduledTimer(withTimeInterval: 1.0 / 60, repeats: true) { [weak self] t in
            guard let self else { return t.invalidate() }
            var busy = false
            for (l, p) in self.players {
                let target = self.targets[l] ?? 0
                let step: Float = target > p.volume ? 0.06 : 0.035
                if abs(p.volume - target) <= step { p.volume = target } else { p.volume += target > p.volume ? step : -step; busy = true }
                if target == 0 && p.volume == 0 && p.isPlaying { p.pause() }
            }
            if !busy { t.invalidate(); self.fader = nil }
        }
    }
}
