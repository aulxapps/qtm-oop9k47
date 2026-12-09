import CoreGraphics
import Foundation

/// Contracted Car Wash art (art/handoff/flagship_assets.csv): the spinning brush roller with its 8-frame loop and the
/// three mud splat weights. Each set is used only when EVERY file of it is bundled; one missing file and the scene keeps
/// its existing fallback (the sponge / drawn brush, and the drawn mud grid). Pure logic, mirrored by
/// scripts/check_carwash_mud_brush.py and PoopMachineTests/CarWashArtTests.swift.
enum CarWashArt {
    static let rollerStill = "carwash_brush_roller"
    static let rollerSpin = (0..<8).map { String(format: "carwash_brush_spin_%02d", $0) }
    static let mudStages = ["carwash_mud_0", "carwash_mud_1", "carwash_mud_2"]      // heavy, medium, light
    static let spinFPS: Double = 12

    /// All or nothing: the loaded set in order, or nil as soon as one name is missing.
    static func complete<T>(_ names: [String], load: (String) -> T?) -> [T]? {
        var out: [T] = []
        for n in names {
            guard let t = load(n) else { return nil }
            out.append(t)
        }
        return out
    }

    /// Mud under a splat (0…1) → stage index (0 heavy, 1 medium, 2 light), or nil once it is clean enough to hide.
    static func mudStage(_ level: Float) -> Int? {
        if level > 0.55 { return 0 }
        if level > 0.3 { return 1 }
        if level > 0.08 { return 2 }
        return nil
    }

    /// Spin frame (0…7) while the brush scrubs; nil shows the still roller (finger not scrubbing, or Reduce Motion).
    static func spinFrame(time t: Double, scrubbing: Bool, calm: Bool) -> Int? {
        guard scrubbing, !calm, t >= 0 else { return nil }
        return Int((t * spinFPS).rounded(.down)) % 8
    }

    /// The roller under the finger keeps its 512:768 shape, about the old 150 pt brush, never narrower than 44 pt.
    static func followerSize(width W: CGFloat, height H: CGFloat) -> CGSize {
        let h = min(180, max(90, min(W, H) * 0.3))
        return CGSize(width: h * 2 / 3, height: h)
    }

    /// Mean mud over the solid cells of the (2·radius+1)² square around (c, r); 0 when none is solid.
    static func localMud(_ mud: [Float], solid: [Bool], cols: Int, rows: Int, c: Int, r: Int, radius: Int) -> Float {
        var sum: Float = 0, n: Float = 0
        for rr in max(0, r - radius)...min(rows - 1, r + radius) {
            for cc in max(0, c - radius)...min(cols - 1, c + radius) where solid[rr * cols + cc] {
                sum += mud[rr * cols + cc]; n += 1
            }
        }
        return n > 0 ? sum / n : 0
    }

    /// Share of solid cells in the (2·half+1)² square around (c, r): how much of a splat would sit on bodywork.
    static func coverage(solid: [Bool], cols: Int, rows: Int, c: Int, r: Int, half: Int) -> Float {
        var n: Float = 0, all: Float = 0
        for rr in (r - half)...(r + half) {
            for cc in (c - half)...(c + half) {
                all += 1
                if rr >= 0, rr < rows, cc >= 0, cc < cols, solid[rr * cols + cc] { n += 1 }
            }
        }
        return n / all
    }

    /// Up to `count` splat centres on the heaviest mud: solid cells at least `margin` cells inside the grid whose splat
    /// (a square `footprint` cells wide, 0.2 of the body width on a 96-column grid) is at least 60 % bodywork, each
    /// `spacing` cells or more from the others, heaviest first (ties: lower row, then lower column). Deterministic.
    static func decalSpots(mud: [Float], solid: [Bool], cols: Int, rows: Int,
                           count: Int = 5, radius: Int = 4, spacing: Int = 14, margin: Int = 6, footprint: Int = 19) -> [(c: Int, r: Int)] {
        guard cols > 2 * margin, rows > 2 * margin else { return [] }
        var scored: [(Float, Int, Int)] = []
        for r in margin..<(rows - margin) {
            for c in margin..<(cols - margin) where solid[r * cols + c] {
                guard coverage(solid: solid, cols: cols, rows: rows, c: c, r: r, half: footprint / 2) >= 0.6 else { continue }
                let m = localMud(mud, solid: solid, cols: cols, rows: rows, c: c, r: r, radius: radius)
                if mudStage(m) != nil { scored.append((m, r, c)) }
            }
        }
        scored.sort { $0.0 != $1.0 ? $0.0 > $1.0 : ($0.1 != $1.1 ? $0.1 < $1.1 : $0.2 < $1.2) }
        var out: [(c: Int, r: Int)] = []
        for (_, r, c) in scored where out.count < count {
            if out.allSatisfy({ max(abs($0.c - c), abs($0.r - r)) >= spacing }) { out.append((c, r)) }
        }
        return out
    }
}
