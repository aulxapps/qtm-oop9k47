import CoreGraphics
import Foundation

/// Phase 3 (educational accuracy, art/review/chatgpt_game_review/priorities.txt): where each capital letter is begun
/// and which way the first stroke goes, so Writing Garden teaches the same formation as Trace Letters
/// (every letter starts at the top; O, C, G, Q and S go round anticlockwise; A starts at its peak; T and Z start with
/// the top bar going right). Coordinates are in the letter's box, x to the right and y DOWN from the top (0…1);
/// the direction is a unit vector in the same frame. Pure; checked by scripts/check_phase3_accuracy.py.
enum WritingFormation {
    struct Start: Equatable { let x: CGFloat, y: CGFloat, dx: CGFloat, dy: CGFloat }

    private static let down = (CGFloat(0), CGFloat(1)), right = (CGFloat(1), CGFloat(0)), left = (CGFloat(-1), CGFloat(0))
    private static let downLeft = (CGFloat(-0.45), CGFloat(0.89)), downRight = (CGFloat(0.45), CGFloat(0.89))

    private static func s(_ x: CGFloat, _ y: CGFloat, _ d: (CGFloat, CGFloat)) -> Start { Start(x: x, y: y, dx: d.0, dy: d.1) }

    static let table: [Character: Start] = [
        "A": s(0.5, 0.04, downLeft), "B": s(0.1, 0.04, down), "C": s(0.85, 0.18, left), "D": s(0.1, 0.04, down),
        "E": s(0.1, 0.04, down), "F": s(0.1, 0.04, down), "G": s(0.85, 0.18, left), "H": s(0.1, 0.04, down),
        "I": s(0.5, 0.04, down), "J": s(0.8, 0.04, down), "K": s(0.1, 0.04, down), "L": s(0.1, 0.04, down),
        "M": s(0.08, 0.04, down), "N": s(0.1, 0.04, down), "O": s(0.5, 0.04, left), "P": s(0.1, 0.04, down),
        "Q": s(0.5, 0.04, left), "R": s(0.1, 0.04, down), "S": s(0.85, 0.18, left), "T": s(0.06, 0.06, right),
        "U": s(0.1, 0.04, down), "V": s(0.06, 0.04, downRight), "W": s(0.05, 0.04, downRight), "X": s(0.08, 0.04, downRight),
        "Y": s(0.08, 0.04, downRight), "Z": s(0.06, 0.06, right),
    ]

    static func start(for ch: Character) -> Start? { table[Character(ch.uppercased())] }

    /// The start point in scene coordinates (y up) for a letter drawn in `box`.
    static func point(_ st: Start, in box: CGRect) -> CGPoint {
        CGPoint(x: box.minX + st.x * box.width, y: box.maxY - st.y * box.height)
    }
    /// The first-stroke direction as a scene angle (radians, y up).
    static func angle(_ st: Start) -> CGFloat { atan2(-st.dy, st.dx) }
}
