import Foundation

/// Every sound in the app is synthesized at runtime: no audio files, no licensing, tiny app size.
enum Wave { case sine, saw, square, triangle, buzz }

enum Instrument: Hashable { case xylophone, bell, toot }

enum AnimalVoice: Hashable, CaseIterable {
    case moo, quack, meow, woof, tweet, oink, baa, roar, ribbit, cluck, neigh, buzz, honk, siren, trumpet, bloop
}

enum Sound: Hashable {
    case pop(Int)
    case note(Int, Instrument)   // MIDI note
    case chime(Int)              // MIDI note
    case toot(Int)
    case giggle(Int)
    case boing
    case click
    case whoosh
    case squeak(Int)
    case deflate
    case tada
    case sparkle
    case voice(AnimalVoice)
    case boom(Int)
    case whistle(Int)
    case flush
    case splash(Int)
    case chomp
    case burp
    case wobble(Int)
    case plop(Int)
    case sample(String)          // a bundled CC0 one-shot (PoopMachine/Audio/OopsyEffects), loaded by SoundEngine
}

enum Synth {
    static let sampleRate: Double = 44_100
    private static let twoPi = 2 * Double.pi

    static func midiToHz(_ m: Double) -> Double { 440 * pow(2, (m - 69) / 12) }

    struct Tone {
        var duration: Double
        var freq: (Double) -> Double
        var wave: Wave = .sine
        var env: (Double) -> Double
        var cutoff: ((Double) -> Double)? = nil
        var noise: Double = 0
        var am: ((Double) -> Double)? = nil
    }

    // MARK: Envelopes

    static func ad(_ attack: Double, _ decay: Double) -> (Double) -> Double {
        { t in t < attack ? t / attack : exp(-(t - attack) * decay) }
    }

    static func hump(_ d: Double, attack: Double = 0.01, release: Double = 0.05) -> (Double) -> Double {
        { t in min(1, t / attack) * min(1, max(0, (d - t) / release)) }
    }

    // MARK: Rendering

    static func render(_ tone: Tone) -> [Float] {
        let n = max(1, Int(tone.duration * sampleRate))
        var out = [Float](repeating: 0, count: n)
        var phase = 0.0
        var lp = 0.0
        var noiseState: UInt32 = 0x1234_5678
        for i in 0..<n {
            let t = Double(i) / sampleRate
            phase += twoPi * tone.freq(t) / sampleRate
            if phase >= twoPi { phase = phase.truncatingRemainder(dividingBy: twoPi) }
            var s: Double
            switch tone.wave {
            case .sine: s = sin(phase)
            case .saw: s = phase / Double.pi - 1
            case .square: s = phase < Double.pi ? 0.7 : -0.7
            case .triangle: s = 2 * abs(phase / Double.pi - 1) - 1
            case .buzz: s = tanh(3.5 * sin(phase)) * 0.8
            }
            if tone.noise > 0 {
                noiseState = noiseState &* 1_664_525 &+ 1_013_904_223
                let r = Double(noiseState) / Double(UInt32.max) * 2 - 1
                s = s * (1 - tone.noise) + r * tone.noise
            }
            if let cutoff = tone.cutoff {
                let a = 1 - exp(-twoPi * cutoff(t) / sampleRate)
                lp += a * (s - lp)
                s = lp
            }
            if let am = tone.am { s *= am(t) }
            out[i] = Float(s * tone.env(t))
        }
        return out
    }

    /// Sum of decaying sine partials (xylophone, bells, chimes).
    static func partials(_ f: Double, _ ps: [(ratio: Double, amp: Double, decay: Double)], duration: Double) -> [Float] {
        let n = Int(duration * sampleRate)
        var out = [Float](repeating: 0, count: n)
        for p in ps {
            let w = twoPi * f * p.ratio / sampleRate
            guard f * p.ratio < sampleRate / 2 else { continue }
            for i in 0..<n {
                let t = Double(i) / sampleRate
                out[i] += Float(sin(w * Double(i)) * p.amp * exp(-t * p.decay) * min(1, t / 0.002))
            }
        }
        return out
    }

    static func silence(_ d: Double) -> [Float] { [Float](repeating: 0, count: Int(d * sampleRate)) }

    static func concat(_ parts: [[Float]], gap: Double) -> [Float] {
        var out: [Float] = []
        for (i, p) in parts.enumerated() {
            if i > 0 { out += silence(gap) }
            out += p
        }
        return out
    }

    static func mix(_ a: [Float], _ b: [Float], at offset: Double, gain: Float = 1) -> [Float] {
        let start = Int(offset * sampleRate)
        var out = a
        if out.count < start + b.count { out += [Float](repeating: 0, count: start + b.count - out.count) }
        for i in 0..<b.count { out[start + i] += b[i] * gain }
        return out
    }

    static func normalize(_ s: [Float], peak: Float) -> [Float] {
        guard let maxAbs = s.map({ abs($0) }).max(), maxAbs > 0 else { return s }
        let g = peak / maxAbs
        var out = s.map { $0 * g }
        let fadeIn = min(40, out.count)
        for i in 0..<fadeIn { out[i] *= Float(i) / Float(fadeIn) }
        let fadeOut = min(240, out.count)
        for i in 0..<fadeOut { out[out.count - 1 - i] *= Float(i) / Float(fadeOut) }
        return out
    }

    // MARK: Sound library

    static func samples(for sound: Sound) -> [Float] {
        switch sound {
        case .pop(let v):
            let f0 = 650.0 + Double(abs(v) % 5) * 140
            let body = render(Tone(duration: 0.14, freq: { t in 160 + f0 * exp(-t * 28) }, env: ad(0.002, 30)))
            let click = render(Tone(duration: 0.012, freq: { _ in 3000 }, env: ad(0.0005, 500), noise: 0.8))
            return normalize(mix(body, click, at: 0, gain: 0.5), peak: 0.7)

        case .note(let m, let instrument):
            let f = midiToHz(Double(m))
            switch instrument {
            case .xylophone:
                return normalize(partials(f, [(1, 1, 6), (3.93, 0.35, 18), (9.2, 0.12, 40)], duration: 0.9), peak: 0.6)
            case .bell:
                return normalize(partials(f, [(1, 1, 2.2), (2.0, 0.5, 3), (2.76, 0.35, 4), (5.4, 0.15, 7)], duration: 1.4), peak: 0.5)
            case .toot:
                let d = 0.38
                return normalize(render(Tone(duration: d, freq: { t in f / 2 * (1 + 0.05 * sin(twoPi * 24 * t)) },
                                             wave: .buzz, env: hump(d, attack: 0.015, release: 0.12),
                                             cutoff: { _ in 1800 }, noise: 0.08)), peak: 0.55)
            }

        case .chime(let m):
            return normalize(partials(midiToHz(Double(m)), [(1, 1, 3), (2, 0.3, 5), (3.01, 0.12, 8)], duration: 1.1), peak: 0.32)

        case .toot(let v):
            let base = 95.0 + Double(abs(v) % 5) * 22
            let d = 0.45 + Double(abs(v) % 3) * 0.12
            return normalize(render(Tone(duration: d,
                                         freq: { t in base * (1 + 0.25 * (1 - t / d)) * (1 + 0.08 * sin(twoPi * 28 * t)) },
                                         wave: .buzz, env: hump(d, attack: 0.02, release: 0.1),
                                         cutoff: { _ in 900 }, noise: 0.18,
                                         am: { t in 0.75 + 0.25 * sin(twoPi * 31 * t) })), peak: 0.6)

        case .giggle(let v):
            let count = 5 + abs(v) % 3
            let base = 620.0 + Double(abs(v) % 4) * 70
            let d = 0.075
            let chirps: [[Float]] = (0..<count).map { i in
                let start = base * (1 - Double(i) * 0.035)
                return render(Tone(duration: d, freq: { t in start * (1 + 0.35 * sin(Double.pi * t / d)) },
                                   wave: .triangle, env: { t in sin(Double.pi * t / d) }, cutoff: { _ in 2600 }))
            }
            return normalize(concat(chirps, gap: 0.045), peak: 0.5)

        case .boing:
            return normalize(render(Tone(duration: 0.55,
                                         freq: { t in 170 + 230 * exp(-t * 5) * (1 + 0.5 * sin(twoPi * 11 * t)) },
                                         env: ad(0.003, 5.5))), peak: 0.55)

        case .click:
            return normalize(render(Tone(duration: 0.02, freq: { _ in 2200 }, env: ad(0.0005, 300), noise: 0.5)), peak: 0.3)

        case .whoosh:
            let d = 0.35
            return normalize(render(Tone(duration: d, freq: { _ in 0 }, env: { t in pow(sin(Double.pi * t / d), 2) },
                                         cutoff: { t in 400 + 2400 * sin(Double.pi * t / d) }, noise: 1)), peak: 0.28)

        case .squeak(let step):
            let f0 = 420.0 + Double(abs(step)) * 55
            let d = 0.2
            return normalize(render(Tone(duration: d, freq: { t in f0 * (1 + 0.45 * t / d) * (1 + 0.04 * sin(twoPi * 30 * t)) },
                                         wave: .triangle, env: hump(d, attack: 0.01, release: 0.06),
                                         cutoff: { _ in 3000 })), peak: 0.45)

        case .deflate:
            let d = 1.5
            return normalize(render(Tone(duration: d, freq: { t in 90 + 380 * pow(1 - t / d, 1.6) },
                                         wave: .buzz, env: hump(d, attack: 0.03, release: 0.25),
                                         cutoff: { _ in 1400 }, noise: 0.12,
                                         am: { t in 0.6 + 0.4 * sin(twoPi * 26 * t) })), peak: 0.55)

        case .tada:
            var out = silence(0.01)
            for (i, m) in [72, 76, 79, 84].enumerated() {
                let note = partials(midiToHz(Double(m)), [(1, 1, i == 3 ? 2.5 : 6), (3.93, 0.3, 18)], duration: i == 3 ? 1.2 : 0.5)
                out = mix(out, note, at: Double(i) * 0.09)
            }
            return normalize(out, peak: 0.55)

        case .sparkle:
            var out = silence(0.01)
            for (i, m) in [96, 100, 103, 108, 103].enumerated() {
                out = mix(out, partials(midiToHz(Double(m)), [(1, 1, 9)], duration: 0.4), at: Double(i) * 0.05)
            }
            return normalize(out, peak: 0.3)

        case .voice(let v):
            return normalize(voice(v), peak: 0.6)

        case .boom(let v):
            let d = 1.3
            let rumble = render(Tone(duration: d, freq: { _ in 0 }, env: ad(0.004, 3.2),
                                     cutoff: { t in 1400 * exp(-t * 3) + 90 }, noise: 1))
            let thump = render(Tone(duration: 0.4, freq: { t in 70 - 30 * t + Double(abs(v) % 3) * 8 }, env: ad(0.002, 9)))
            var out = mix(rumble, thump, at: 0)
            for k in 0..<7 {   // crackle
                let pop = render(Tone(duration: 0.03, freq: { _ in 2500 }, env: ad(0.0005, 160), noise: 0.9))
                out = mix(out, pop, at: 0.3 + Double((k * 37 + abs(v) * 11) % 60) / 100, gain: 0.5)
            }
            return normalize(out, peak: 0.75)

        case .whistle(let v):
            let d = 0.65
            let f0 = 700.0 + Double(abs(v) % 5) * 70
            return normalize(render(Tone(duration: d, freq: { t in f0 * (1 + 1.2 * t / d) }, env: hump(d, attack: 0.03, release: 0.1),
                                         noise: 0.12)), peak: 0.25)

        case .flush:
            let d = 2.2
            let swirl = render(Tone(duration: d, freq: { _ in 0 }, env: hump(d, attack: 0.08, release: 0.7),
                                    cutoff: { t in 500 + 450 * sin(2 * Double.pi * 2.5 * t) + 300 * (1 - t / d) }, noise: 1,
                                    am: { t in 0.6 + 0.4 * sin(2 * Double.pi * 9 * t) }))
            let glug = render(Tone(duration: 0.5, freq: { t in 260 - 300 * t }, wave: .triangle, env: hump(0.5, attack: 0.02, release: 0.2),
                                   am: { t in 0.5 + 0.5 * sin(2 * Double.pi * 18 * t) }))
            return normalize(mix(swirl, glug, at: 1.5, gain: 0.8), peak: 0.6)

        case .splash(let v):
            let d = 0.55
            let water = render(Tone(duration: d, freq: { _ in 0 }, env: ad(0.003, 7),
                                    cutoff: { t in 3200 * exp(-t * 6) + 300 + Double(abs(v) % 4) * 100 }, noise: 1))
            let bloop = render(Tone(duration: 0.2, freq: { t in 300 + 700 * t / 0.2 }, env: ad(0.004, 14)))
            return normalize(mix(water, bloop, at: 0.02, gain: 0.6), peak: 0.55)

        case .chomp:
            let one = mix(render(Tone(duration: 0.09, freq: { _ in 0 }, env: ad(0.002, 40), cutoff: { _ in 1600 }, noise: 1)),
                          render(Tone(duration: 0.09, freq: { t in 160 - 400 * t }, env: ad(0.002, 30))), at: 0)
            return normalize(concat([one, one, one], gap: 0.08), peak: 0.6)

        case .burp:
            let d = 1.1
            return normalize(render(Tone(duration: d, freq: { t in 78 + 14 * sin(2 * Double.pi * 4 * t) - 10 * t }, wave: .buzz,
                                         env: hump(d, attack: 0.04, release: 0.3), cutoff: { _ in 750 }, noise: 0.08,
                                         am: { t in 0.6 + 0.4 * sin(2 * Double.pi * 23 * t) })), peak: 0.65)

        case .wobble(let v):
            let d = 0.6
            let base = 200.0 + Double(abs(v) % 6) * 45
            return normalize(render(Tone(duration: d, freq: { t in base * (1 + 0.28 * sin(2 * Double.pi * 13 * t) * exp(-4 * t)) },
                                         wave: .triangle, env: ad(0.004, 5), cutoff: { _ in 1800 })), peak: 0.5)

        case .plop(let v):
            let d = 0.2
            let base = 170.0 + Double(abs(v) % 5) * 30
            return normalize(render(Tone(duration: d, freq: { t in 900 * exp(-t * 14) + base }, env: ad(0.002, 20))), peak: 0.5)

        case .sample:
            return []                                    // not synthesised: SoundEngine reads the bundled file
        }
    }

    // Friendly, cartoonish approximations. Swap in recorded samples later if you like.
    private static func voice(_ v: AnimalVoice) -> [Float] {
        switch v {
        case .moo:
            let d = 0.95
            return render(Tone(duration: d, freq: { t in 150 - 35 * t + 12 * sin(Double.pi * t / d) }, wave: .saw,
                               env: hump(d, attack: 0.12, release: 0.25),
                               cutoff: { t in 300 + 700 * sin(Double.pi * min(t / d, 1)) }))
        case .quack:
            let one = render(Tone(duration: 0.14, freq: { t in 520 - 160 * t / 0.14 }, wave: .square, env: ad(0.005, 14),
                                  cutoff: { _ in 1500 }, am: { t in 0.7 + 0.3 * sin(twoPi * 70 * t) }))
            return concat([one, one], gap: 0.06)
        case .meow:
            let d = 0.65
            return render(Tone(duration: d, freq: { t in let u = t / d; return 480 + 380 * sin(Double.pi * u) - 120 * u },
                               wave: .triangle, env: hump(d, attack: 0.05, release: 0.2),
                               cutoff: { t in 900 + 1600 * sin(Double.pi * t / d) }))
        case .woof:
            let one = render(Tone(duration: 0.16, freq: { t in 260 - 380 * t }, wave: .saw, env: ad(0.005, 18),
                                  cutoff: { _ in 900 }, noise: 0.25))
            return concat([one, one], gap: 0.09)
        case .tweet:
            let d = 0.09
            let one = render(Tone(duration: d, freq: { t in 2600 + 1800 * t / d }, env: { t in sin(Double.pi * t / d) }))
            return concat([one, one, one], gap: 0.05)
        case .oink:
            let d = 0.17
            let one = render(Tone(duration: d, freq: { t in 170 + 40 * sin(Double.pi * t / d) }, wave: .saw,
                                  env: hump(d, attack: 0.01, release: 0.05), cutoff: { _ in 700 }, noise: 0.1,
                                  am: { t in 0.5 + 0.5 * sin(twoPi * 45 * t) }))
            return concat([one, one], gap: 0.07)
        case .baa:
            let d = 0.8
            return render(Tone(duration: d, freq: { t in 310 * (1 + 0.04 * sin(twoPi * 7 * t)) - 30 * t }, wave: .saw,
                               env: hump(d, attack: 0.06, release: 0.2), cutoff: { _ in 1600 },
                               am: { t in 0.7 + 0.3 * sin(twoPi * 7 * t) }))
        case .roar:
            let d = 0.75
            return render(Tone(duration: d, freq: { t in 95 + 60 * sin(Double.pi * t / d) }, wave: .saw,
                               env: hump(d, attack: 0.08, release: 0.3),
                               cutoff: { t in 500 + 900 * sin(Double.pi * t / d) }, noise: 0.35))
        case .ribbit:
            let d = 0.13
            let one = render(Tone(duration: d, freq: { _ in 240 }, wave: .square, env: hump(d, attack: 0.005, release: 0.03),
                                  cutoff: { _ in 900 }, am: { t in 0.5 + 0.5 * sin(twoPi * 55 * t) }))
            return concat([one, one], gap: 0.05)
        case .cluck:
            let short = render(Tone(duration: 0.07, freq: { t in 700 - 2000 * t }, wave: .square, env: ad(0.003, 30), cutoff: { _ in 1800 }))
            let long = render(Tone(duration: 0.22, freq: { t in 620 + 300 * sin(Double.pi * t / 0.22) }, wave: .square,
                                   env: hump(0.22, attack: 0.01, release: 0.08), cutoff: { _ in 1800 }))
            return concat([short, short, short, long], gap: 0.07)
        case .neigh:
            let d = 0.9
            return render(Tone(duration: d, freq: { t in 700 * (1 - 0.45 * t / d) * (1 + 0.08 * sin(twoPi * 13 * t)) }, wave: .saw,
                               env: hump(d, attack: 0.03, release: 0.25), cutoff: { _ in 2000 }))
        case .buzz:
            let d = 0.7
            return render(Tone(duration: d, freq: { t in 220 + 15 * sin(twoPi * 5 * t) }, wave: .saw,
                               env: hump(d, attack: 0.05, release: 0.2), cutoff: { _ in 1200 },
                               am: { t in 0.8 + 0.2 * sin(twoPi * 9 * t) }))
        case .honk:
            let d = 0.22
            let a = render(Tone(duration: d, freq: { _ in 392 }, wave: .square, env: hump(d, attack: 0.01, release: 0.04), cutoff: { _ in 1500 }))
            let b = render(Tone(duration: d, freq: { _ in 494 }, wave: .square, env: hump(d, attack: 0.01, release: 0.04), cutoff: { _ in 1500 }))
            let beep = mix(a, b, at: 0)
            return concat([beep, beep], gap: 0.08)
        case .siren:
            let d = 1.2
            return render(Tone(duration: d, freq: { t in 650 + 250 * sin(twoPi * 1.6 * t) }, wave: .triangle,
                               env: hump(d, attack: 0.05, release: 0.2), cutoff: { _ in 3000 }))
        case .trumpet:
            let d = 0.8
            return render(Tone(duration: d, freq: { t in 330 + 140 * sin(Double.pi * t / d) + 10 * sin(twoPi * 25 * t) }, wave: .buzz,
                               env: hump(d, attack: 0.05, release: 0.2), cutoff: { _ in 2500 }, noise: 0.05))
        case .bloop:
            let d = 0.25
            return render(Tone(duration: d, freq: { t in 300 + 900 * pow(t / d, 2) }, env: ad(0.005, 10)))
        }
    }
}
