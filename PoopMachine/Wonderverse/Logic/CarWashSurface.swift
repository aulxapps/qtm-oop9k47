import Foundation

/// The tactile layer of Ultimate Car Wash: a fine grid laid over the car body (bottom-left origin, u → right,
/// v → up), holding mud, foam, water and shine per cell. Every tool changes only the cells under the finger, with a
/// soft falloff, so dirt comes off exactly where the child rubs. Free of SpriteKit/UIKit so it can be unit-tested.
///
/// Calm by design (benchmark: open-ended toddler play): no timer, no score, no failure. "Clean" simply invites the
/// optional drive-away; the child can keep washing as long as they like.
struct CarWashSurface {
    enum Tool { case soap, brush, water, dryer, polish }

    let cols: Int, rows: Int
    private(set) var mud: [Float], foam: [Float], wet: [Float], shine: [Float]
    /// Cells that are actual bodywork (from the body's alpha). Gaps (roof handle) never hold dirt.
    let solid: [Bool]

    init(cols: Int, rows: Int, solid: [Bool]? = nil) {
        precondition(cols > 0 && rows > 0)
        self.cols = cols; self.rows = rows
        let n = cols * rows
        self.solid = solid ?? Array(repeating: true, count: n)
        mud = Array(repeating: 0, count: n); foam = mud; wet = mud; shine = mud
    }

    @inline(__always) func index(_ c: Int, _ r: Int) -> Int { r * cols + c }

    // MARK: Getting dirty

    /// Splats of mud, heavier low down (wheels and sills), lighter on the roof. Deterministic for a seed.
    mutating func makeMuddy(seed: UInt64) {
        var rng = SplitMix(seed)
        for i in mud.indices { mud[i] = 0; foam[i] = 0; wet[i] = 0; shine[i] = 0 }
        let splats = 26
        for _ in 0..<splats {
            let cu = Float(rng.unit()), cv = Float(pow(rng.unit(), 1.6))          // bias toward the bottom
            let rad = 0.06 + Float(rng.unit()) * 0.09
            let strength = 0.6 + Float(rng.unit()) * 0.4
            for (i, w) in cells(u: cu, v: cv, radius: rad) { mud[i] = min(1, mud[i] + strength * w * 1.4) }
        }
        for r in 0..<rows {                                                     // splash band along the bottom
            let v = (Float(r) + 0.5) / Float(rows)
            for c in 0..<cols where solid[index(c, r)] { let i = index(c, r); mud[i] = max(mud[i], max(0, 0.9 - v * 2.2)) }
        }
        for i in mud.indices where !solid[i] { mud[i] = 0 }
    }

    // MARK: Tools

    /// Applies a tool under the finger at (u, v) in 0…1 body space. `radius` is in u units (fraction of body width).
    /// Returns how much changed (drives sounds and sparkles).
    @discardableResult
    mutating func apply(_ tool: Tool, u: Float, v: Float, radius: Float, dt: Float) -> Float {
        var changed: Float = 0
        for (i, w) in cells(u: u, v: v, radius: radius) {
            let k = w * dt
            switch tool {
            case .soap:
                let f = min(1, foam[i] + 3 * k); changed += f - foam[i]; foam[i] = f
                wet[i] = min(1, wet[i] + 0.3 * k)
            case .brush:
                let rate: Float = foam[i] > 0.2 ? 2.4 : 0.5                     // soapy scrubbing works much better
                let m = max(0, mud[i] - rate * k); changed += mud[i] - m; mud[i] = m
                foam[i] = min(1, foam[i] + (foam[i] > 0.05 ? 0.4 * k : 0))      // scrubbing whips up the suds
            case .water:
                let f = max(0, foam[i] - 3 * k), m = max(0, mud[i] - (foam[i] > 0.3 ? 1.6 : 0.9) * k)
                changed += (foam[i] - f) + (mud[i] - m); foam[i] = f; mud[i] = m
                wet[i] = min(1, wet[i] + 3 * k)
            case .dryer:
                let d = max(0, wet[i] - 3.5 * k); changed += wet[i] - d; wet[i] = d
            case .polish:
                if mud[i] < 0.1, foam[i] < 0.1, wet[i] < 0.2 {
                    let s = min(1, shine[i] + 2.5 * k); changed += s - shine[i]; shine[i] = s
                }
            }
        }
        if tool == .water { runoff(u: u, v: v, radius: radius, dt: dt) }
        return changed
    }

    /// Rinse water runs DOWN the bodywork: a weaker sheet below the nozzle that lifts foam and loose mud.
    private mutating func runoff(u: Float, v: Float, radius: Float, dt: Float) {
        let c0 = max(0, Int((u - radius * 0.6) * Float(cols))), c1 = min(cols - 1, Int((u + radius * 0.6) * Float(cols)))
        let rTop = min(rows - 1, Int(v * Float(rows)))
        guard c0 <= c1, rTop >= 0 else { return }
        for r in stride(from: rTop, through: 0, by: -1) {
            let fall = Float(rTop - r) / Float(max(1, rows))
            let k = max(0, 0.5 - fall) * dt
            guard k > 0 else { break }
            for c in c0...c1 where solid[index(c, r)] {
                let i = index(c, r)
                foam[i] = max(0, foam[i] - 1.2 * k)
                mud[i] = max(0, mud[i] - 0.35 * k)
                wet[i] = min(1, wet[i] + 1.0 * k)
            }
        }
    }

    /// Slow natural changes: foam settles, water evaporates a little (never undoes the child's work).
    mutating func settle(dt: Float) {
        for i in foam.indices where foam[i] > 0 { foam[i] = max(0, foam[i] - 0.01 * dt) }
        for i in wet.indices where wet[i] > 0 { wet[i] = max(0, wet[i] - 0.005 * dt) }
    }

    // MARK: Progress

    private func fraction(_ ok: (Int) -> Bool) -> Float {
        var n = 0, good = 0
        for i in solid.indices where solid[i] { n += 1; if ok(i) { good += 1 } }
        return n == 0 ? 1 : Float(good) / Float(n)
    }
    var cleanFraction: Float { fraction { mud[$0] < 0.08 } }
    var dryFraction: Float { fraction { wet[$0] < 0.1 && foam[$0] < 0.08 } }
    var shineFraction: Float { fraction { shine[$0] > 0.6 } }
    /// Forgiving: 97% of the bodywork is enough, so a missed corner never stalls a toddler.
    var isClean: Bool { cleanFraction >= 0.97 && dryFraction >= 0.97 }
    /// Progress of one region (e.g. a wheel): fraction of its solid cells with mud gone. 1 when it has no cells.
    func cleanFraction(u: Float, v: Float, radius: Float) -> Float {
        let cs = cells(u: u, v: v, radius: radius)
        guard !cs.isEmpty else { return 1 }
        return Float(cs.filter { mud[$0.0] < 0.08 }.count) / Float(cs.count)
    }
    /// Index of each region that has just become clean (≥ 95%), given which were already celebrated.
    func newlyCleanRegions(_ regions: [(u: Float, v: Float, r: Float)], celebrated: [Bool]) -> [Int] {
        regions.indices.filter { !(celebrated.indices.contains($0) && celebrated[$0]) && cleanFraction(u: regions[$0].u, v: regions[$0].v, radius: regions[$0].r) >= 0.95 }
    }

    var averageWet: Float { average(wet) }
    var averageShine: Float { average(shine) }
    private func average(_ a: [Float]) -> Float {
        var n = 0, sum: Float = 0
        for i in solid.indices where solid[i] { n += 1; sum += a[i] }
        return n == 0 ? 0 : sum / Float(n)
    }

    // MARK: Rendering (RGBA8, premultiplied, rows bottom-up)

    /// Mud (warm brown) under foam (white) with a cool water sheen and a soft shine glint.
    func rgba() -> [UInt8] {
        var out = [UInt8](repeating: 0, count: cols * rows * 4)
        for i in 0..<(cols * rows) where solid[i] {
            var r: Float = 0, g: Float = 0, b: Float = 0, a: Float = 0
            func over(_ cr: Float, _ cg: Float, _ cb: Float, _ ca: Float) {
                r = cr * ca + r * (1 - ca); g = cg * ca + g * (1 - ca); b = cb * ca + b * (1 - ca); a = ca + a * (1 - ca)
            }
            if mud[i] > 0.01 { over(0.62, 0.46, 0.33, min(0.92, mud[i] * 0.95)) }
            if wet[i] > 0.01 { over(0.78, 0.90, 1.0, wet[i] * 0.28) }
            if foam[i] > 0.01 { over(1, 1, 1, min(0.95, foam[i] * 0.9)) }
            if shine[i] > 0.01 { over(1, 1, 0.95, shine[i] * 0.18) }
            out[i * 4] = UInt8(min(255, r * 255)); out[i * 4 + 1] = UInt8(min(255, g * 255))
            out[i * 4 + 2] = UInt8(min(255, b * 255)); out[i * 4 + 3] = UInt8(min(255, a * 255))
        }
        return out
    }

    // MARK: Helpers

    /// Solid cells inside a soft circle around (u, v), with smoothstep weights. `radius` is a fraction of the body
    /// WIDTH; the grid is laid out with the body's aspect ratio, so the circle is round on screen.
    func cells(u: Float, v: Float, radius: Float) -> [(Int, Float)] {
        guard radius > 0 else { return [] }
        let rv = radius * Float(cols) / Float(rows)
        let c0 = max(0, Int((u - radius) * Float(cols))), c1 = min(cols - 1, Int((u + radius) * Float(cols)))
        let r0 = max(0, Int((v - rv) * Float(rows))), r1 = min(rows - 1, Int((v + rv) * Float(rows)))
        guard c0 <= c1, r0 <= r1 else { return [] }
        var out: [(Int, Float)] = []
        for r in r0...r1 {
            for c in c0...c1 {
                let i = index(c, r)
                guard solid[i] else { continue }
                let du = ((Float(c) + 0.5) / Float(cols) - u) / radius
                let dv = ((Float(r) + 0.5) / Float(rows) - v) / rv
                let d = (du * du + dv * dv).squareRoot()
                guard d < 1 else { continue }
                let x = 1 - d
                out.append((i, x * x * (3 - 2 * x)))
            }
        }
        return out
    }
}

/// Small deterministic RNG (so a given car always gets the same mud in tests).
struct SplitMix {
    private var s: UInt64
    init(_ seed: UInt64) { s = seed &+ 0x9E37_79B9_7F4A_7C15 }
    mutating func next() -> UInt64 {
        s &+= 0x9E37_79B9_7F4A_7C15
        var z = s
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }
    mutating func unit() -> Double { Double(next() >> 11) / Double(1 << 53) }
}
