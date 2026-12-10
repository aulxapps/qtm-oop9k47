import CoreGraphics
import Foundation

/// The 19 ChatGPT plush pictures in the 10 original learning games, each with a job in play, a funny moment and a 3D
/// feel (ChatGPT's plan: art/review/chatgpt_game_review/classic_art_plan.txt; owner approved adding them, 10 Dec 2026).
/// Pure: names, ChatGPT's numbers and the small motion curves the games share. Checked by scripts/check_classic_art.py
/// and PoopMachineTests/ClassicArtTests.swift. Every game keeps its drawn fallback when a picture is missing.
enum ClassicArt {
    struct Shadow: Equatable { var blur: CGFloat; var opacity: Double; var offset: CGFloat }

    // Pictures, per game
    static let abcBalloon = "obj_stitched_alphabet_balloon", abcBunting = "abc_pastel_party_bunting"
    static let tracePencil = "obj_plush_magic_pencil", traceStar = "obj_stitched_gold_star"
    static let countBead = "obj_plush_counting_bead", countAbacus = "obj_pastel_abacus"
    static let shapeHexagon = "obj_plush_lavender_hexagon", shapeOval = "obj_stitched_peach_oval"
    static let sortBucket = "obj_plush_sorting_bucket", sortBall = "obj_stitched_pastel_ball"
    static let shadowPlatform = "shadowMatch_plush_display_platform"
    static let bodyHand = "obj_plush_hand", bodyFoot = "obj_plush_foot"
    static let feelCloud = "obj_plush_comfort_cloud", feelHeart = "obj_stitched_feelings_heart"
    static let safariTree = "animalSafari_plush_acacia_tree", safariHat = "obj_stitched_safari_hat"
    static let catchBasket = "obj_plush_shape_catching_basket", catchCloud = "shapeCatcher_pastel_cloud"

    static let all: [String: [String]] = [
        "abc": [abcBalloon, abcBunting], "traceLetters": [tracePencil, traceStar], "counting": [countBead, countAbacus],
        "colorsShapes": [shapeHexagon, shapeOval], "colorSort": [sortBucket, sortBall], "shadowMatch": [shadowPlatform],
        "bodyParts": [bodyHand, bodyFoot], "feelings": [feelCloud, feelHeart], "animalSafari": [safariTree, safariHat],
        "shapeCatcher": [catchBasket, catchCloud],
    ]

    /// True only for the 19 owner-approved ClassicArt pictures (never a candidate name such as count_*).
    static func isApproved(_ name: String) -> Bool { all.values.contains { $0.contains(name) } }

    // ChatGPT's shadows (blur pt, opacity, offset pt)
    static let contact = Shadow(blur: 6, opacity: 0.15, offset: 3)
    static let soft = Shadow(blur: 5, opacity: 0.15, offset: 3)
    static let cloudShadow = Shadow(blur: 8, opacity: 0.12, offset: 4)

    // MARK: Motion curves (t = seconds since the moment; all return the resting value once done)

    /// A wiggle of ±`degrees`, `count` swings over `duration`, easing out. Radians.
    static func wiggle(_ t: Double, degrees: Double, count: Int, duration: Double) -> Double {
        guard t >= 0, t < duration else { return 0 }
        let u = t / duration
        return sin(u * Double(count) * 2 * .pi) * degrees * .pi / 180 * (1 - u)
    }
    /// A hop of `height` pt and back over `duration` (one arc per hop; `count` hops).
    static func hop(_ t: Double, height: CGFloat, duration: Double, count: Int = 1) -> CGFloat {
        guard t >= 0, t < duration else { return 0 }
        let u = (t / duration) * Double(count)
        return height * CGFloat(abs(sin(u * .pi)))
    }
    /// A pulse to (1 + amount) and back, `count` beats over `duration`.
    static func pulse(_ t: Double, amount: CGFloat, count: Int, duration: Double) -> CGFloat {
        guard t >= 0, t < duration else { return 1 }
        let u = (t / duration) * Double(count)
        return 1 + amount * CGFloat(abs(sin(u * .pi)))
    }
    /// A squash to (sx, sy) and back over `duration` (half down, half up).
    static func squash(_ t: Double, sx: CGFloat, sy: CGFloat, duration: Double) -> CGSize {
        guard t >= 0, t < duration else { return CGSize(width: 1, height: 1) }
        let k = CGFloat(sin(t / duration * .pi))
        return CGSize(width: 1 + (sx - 1) * k, height: 1 + (sy - 1) * k)
    }

    // MARK: Game rules that the pictures show

    /// ABC: bunting flags lit = right answers this round, never more than the flags there are.
    static func flagsLit(correct: Int, flags: Int) -> Int { max(0, min(flags, correct)) }
    /// Counting: bead positions on the abacus rod for `count` counted things (one bead per number, left to right).
    static func beadSlots(count: Int, rod: CGRect, perRow: Int = 10) -> [CGPoint] {
        guard count > 0, rod.width > 0 else { return [] }
        let step = rod.width / CGFloat(perRow)
        return (0..<min(count, perRow)).map { i in CGPoint(x: rod.minX + step * (CGFloat(i) + 0.5), y: rod.midY) }
    }
    /// Shape Catcher calm: falling shapes move at a steady 80 pt/s.
    static let calmFall: CGFloat = 80
}
