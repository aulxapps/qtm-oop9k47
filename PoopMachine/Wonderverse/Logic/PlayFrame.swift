import CoreGraphics
import Foundation

/// Shared, pure building blocks for the premium games (no SpriteKit/UIKit): the header frame every game uses, the
/// pacing of "choose one" rounds, and the adaptive layout of a prompt with a few choices. Mirrored in
/// scripts/gamecheck.py and checked by scripts/check_choice_kit.py.

/// Safe area, back button and the free header strip beside it, from the window size and safe-area insets only
/// (origin at the window centre, y up).
struct StageFrame: Equatable {
    struct Insets: Equatable { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    var safe = CGRect.zero
    var backButton = CGRect.zero
    var progress = CGPoint.zero               // centre of the free header strip (progress dots, hearts)
    var progressScale: CGFloat = 1
    var band: CGFloat = 0                     // everything below this line is the game's
    /// The game's own area: inside the safe area, below the header.
    var body: CGRect { CGRect(x: safe.minX + 10, y: safe.minY + 12, width: safe.width - 20, height: band - safe.minY - 12) }
    var wide: Bool { safe.width > safe.height * 1.25 }

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> StageFrame {
        var F = StageFrame()
        F.safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        F.backButton = CGRect(x: F.safe.minX + 14, y: F.safe.maxY - 10 - 72, width: 72, height: 72)
        let freeL = F.backButton.maxX + 10, freeR = F.safe.maxX - 10
        F.progress = CGPoint(x: (freeL + freeR) / 2, y: F.backButton.midY)
        F.progressScale = min(1, (freeR - freeL) / 150)
        F.band = F.backButton.minY - 10
        return F
    }
}

/// Calm pacing for a round with one right answer: a short pause after a wrong choice (so mashing cannot guess
/// through), a hint after two wrong choices, and time to enjoy a right answer before the next round.
struct ChoicePacing: Equatable {
    static let wrongPause: Double = 0.7
    static let correctPause: Double = 1.6
    static let hintAfterWrong = 2
    enum Outcome: Equatable { case correct, tryAgain(hint: Bool), ignored }

    private(set) var wrong = 0
    private(set) var solved = false
    private(set) var readyAt: Double = 0
    var showHint: Bool { !solved && wrong >= Self.hintAfterWrong }

    /// A choice made at `now` (seconds on the scene's clock, which stops while the app is paused).
    @discardableResult mutating func choose(isRight: Bool, at now: Double) -> Outcome {
        guard !solved, now >= readyAt else { return .ignored }
        if isRight { solved = true; readyAt = now + Self.correctPause; return .correct }
        wrong += 1; readyAt = now + Self.wrongPause
        return .tryAgain(hint: showHint)
    }
    /// True once a solved round has been enjoyed; the pacing is then fresh for the next round.
    @discardableResult mutating func next(at now: Double) -> Bool {
        guard solved, now >= readyAt else { return false }
        self = ChoicePacing(); readyAt = now
        return true
    }
}

/// A prompt area with `count` choices under it. One row when the choices stay comfortably large, otherwise two.
struct ChoiceLayout: Equatable {
    var frame = StageFrame()
    var prompt = CGRect.zero
    var choices: [CGPoint] = []
    var choiceSize: CGFloat = 100

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: StageFrame.Insets, count n: Int, promptShare: CGFloat = 0.5) -> ChoiceLayout {
        var L = ChoiceLayout()
        L.frame = StageFrame.compute(width: W, height: H, insets: ins)
        let b = L.frame.body, choicesH = b.height * (1 - promptShare)
        L.prompt = CGRect(x: b.minX, y: b.minY + choicesH + 8, width: b.width, height: b.height - choicesH - 8)
        let cols = b.width / CGFloat(n) * 0.86 >= 84 ? n : (n + 1) / 2, rows = (n + cols - 1) / cols
        let cellW = b.width / CGFloat(cols), cellH = choicesH / CGFloat(rows)
        L.choiceSize = min(cellW * 0.86, cellH * 0.86, 170)
        let pitch = min(cellW, L.choiceSize * 1.3)
        for k in 0..<n {
            let r = k / cols, inRow = min(cols, n - r * cols), i = k % cols
            L.choices.append(CGPoint(x: b.midX + (CGFloat(i) - CGFloat(inRow - 1) / 2) * pitch, y: b.minY + choicesH - (CGFloat(r) + 0.5) * cellH))
        }
        return L
    }

    func choiceIndex(at p: CGPoint) -> Int? {
        choices.firstIndex { abs($0.x - p.x) <= choiceSize / 2 + 4 && abs($0.y - p.y) <= choiceSize / 2 + 4 }
    }
}

extension SplitMix {
    /// A whole number from 0 up to (not including) `n`.
    mutating func below(_ n: Int) -> Int { min(n - 1, Int(unit() * Double(n))) }
    /// Fisher–Yates shuffle (the same seed always gives the same order).
    mutating func shuffled<T>(_ items: [T]) -> [T] {
        var a = items
        for i in stride(from: a.count - 1, to: 0, by: -1) { a.swapAt(i, below(i + 1)) }
        return a
    }
}

/// Where a choice game's world lives (ChatGPT review, phase 1: every right answer visibly changes the game world): the
/// two columns beside the centred prompt picture, plus the whole prompt band for effects that drift behind it (rain,
/// stars). The columns never overlap the picture or the choices, on any window size.
struct WorldSides: Equatable {
    var left = CGRect.zero, right = CGRect.zero, band = CGRect.zero

    /// `picture` is the width of the centred prompt picture. Each column keeps a small gap from it and from the edges.
    static func compute(prompt: CGRect, picture: CGFloat) -> WorldSides {
        let gap: CGFloat = 8
        let w = max(0, (prompt.width - picture) / 2 - gap * 2)
        return WorldSides(left: CGRect(x: prompt.minX + gap, y: prompt.minY, width: w, height: prompt.height),
                          right: CGRect(x: prompt.maxX - gap - w, y: prompt.minY, width: w, height: prompt.height),
                          band: prompt)
    }

    /// The prompt picture size most quiz games use (min of 86% of the band's height, 60% of its width, 340 pt).
    static func standardPicture(_ prompt: CGRect) -> CGFloat { min(prompt.height * 0.86, prompt.width * 0.6, 340) }

    /// The largest square that fits a column (for a column item), never below a readable 44 pt unless the column is narrower.
    static func item(in r: CGRect, share: CGFloat = 0.9, maxSide: CGFloat = 150) -> CGFloat { max(0, min(r.width * share, r.height * 0.42, maxSide)) }
}
