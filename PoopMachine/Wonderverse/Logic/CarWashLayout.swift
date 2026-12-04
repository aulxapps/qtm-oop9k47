import CoreGraphics

/// Pure layout for Ultimate Car Wash (scene coordinates, origin at the centre, y up). Derived only from the
/// window size and its safe-area insets — never the device model — and unit-testable.
///
/// Guarantees (checked by scripts/check_carwash_layout.py and CarWashLayoutTests):
/// • every tool, paint pot and the drive button sit fully inside the safe area and clear of the in-game back
///   button (top-left, 72 pt, inset 14/10 from the safe area);
/// • tool hit circles never overlap each other, the car, the pots, the drive button or Panda;
/// • tool hit radius ≥ 22 pt (44 pt touch targets);
/// • Panda never covers the car, so washing touches always reach the car.
struct CarWashLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }

    var wide = false
    var groundY: CGFloat = 0
    var carWidth: CGFloat = 0
    var carHeight: CGFloat = 0
    var tools: [CGPoint] = []
    var toolScale: CGFloat = 1             // visual disc radius = 44 × toolScale
    var toolHitRadius: CGFloat = 44
    var pots: [CGPoint] = []
    static let potRadius: CGFloat = 34
    var potScale: CGFloat = 1              // pots shrink (never overlap or leave the safe area) in narrow windows
    var drive = CGPoint.zero
    static let driveSize = CGSize(width: 210, height: 80)
    var guide = CGPoint.zero               // Panda's feet (bottom-centre anchor)
    var guideHeight: CGFloat = 0
    var guideWidth: CGFloat = 0
    var backButton = CGRect.zero           // in scene coordinates

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets, tools nt: Int, pots np: Int,
                        carAspect: CGFloat, guideAspect: CGFloat, hasBackplate: Bool) -> CarWashLayout {
        var L = CarWashLayout()
        L.wide = W / H > 1.15
        // safe rectangle in scene coordinates
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: -W / 2 + ins.left + 14, y: H / 2 - ins.top - 10 - 72, width: 72, height: 72)
        let n = CGFloat(max(1, nt))

        if L.wide {
            // tools: a column on the right; pots: a row along the bottom; drive: top centre
            let colX = safe.maxX - 50
            let top = min(safe.maxY - 26, L.backButton.minY + 72), bottom = safe.minY + 26
            let gap = min((top - bottom) / n, 120)
            let midY = (top + bottom) / 2
            L.tools = (0..<nt).map { CGPoint(x: colX, y: midY + ((n - 1) / 2 - CGFloat($0)) * gap) }
            L.toolHitRadius = gap / 2
            L.toolScale = min(1, gap * 0.42 / 44)
            let potY = safe.minY + potRadius + 6
            let potGap = min(W / 6.5, 80)
            L.pots = (0..<np).map { CGPoint(x: (CGFloat($0) - CGFloat(np - 1) / 2) * potGap, y: potY) }
            L.drive = CGPoint(x: 0, y: safe.maxY - driveSize.height / 2 - 8)
            // car: between the pots row and the drive button, clear of the tool column
            let floorTop = potY + potRadius + 8, ceiling = L.drive.y - driveSize.height / 2 - 8
            let maxW = min(W * 0.58, 560, 2 * (colX - L.toolHitRadius - 16), (ceiling - floorTop) / carAspect)
            L.carWidth = max(120, maxW)
            L.groundY = floorTop
        } else {
            // tools: a row along the bottom; pots: just above it; drive: top centre, below the back button
            let gap = min(safe.width / n, 120)
            let rowY = safe.minY + max(gap / 2, 44) + 14
            L.tools = (0..<nt).map { CGPoint(x: safe.midX + (CGFloat($0) - (n - 1) / 2) * gap, y: rowY) }
            L.toolHitRadius = gap / 2
            L.toolScale = min(1, gap * 0.42 / 44)
            let potY = rowY + L.toolHitRadius + potRadius + 6
            let potGap = min((safe.width - 2 * potRadius - 8) / CGFloat(max(1, np - 1)), 80)
            L.potScale = min(1, potGap / (2 * potRadius + 4))
            L.pots = (0..<np).map { CGPoint(x: safe.midX + (CGFloat($0) - CGFloat(np - 1) / 2) * potGap, y: potY) }
            L.drive = CGPoint(x: safe.midX, y: min(safe.maxY - driveSize.height / 2 - 8, L.backButton.minY - driveSize.height / 2 - 12))
            if L.drive.x - driveSize.width / 2 > L.backButton.maxX + 8 { L.drive.y = safe.maxY - driveSize.height / 2 - 8 }
            let floorTop = potY + potRadius + 8
            L.carWidth = min(W * 0.82, 560, H * 0.8, safe.width - 16)
            L.groundY = max(floorTop, hasBackplate ? -H * 0.22 : -H * 0.06)
        }
        L.carHeight = L.carWidth * carAspect

        // Panda: never over the car. Prefer standing beside it on the floor; otherwise above it on the right.
        let carRect = CGRect(x: -L.carWidth / 2, y: L.groundY, width: L.carWidth, height: L.carHeight)
        var gh = min(H * 0.16, 200)
        func guideRect(_ p: CGPoint, _ h: CGFloat) -> CGRect { CGRect(x: p.x - h * guideAspect / 2, y: p.y, width: h * guideAspect, height: h) }
        let toolLeft = L.wide ? (L.tools.first?.x ?? safe.maxX) - L.toolHitRadius : safe.maxX
        let besideX = (carRect.maxX + toolLeft) / 2
        if toolLeft - carRect.maxX - 16 >= gh * guideAspect {
            L.guide = CGPoint(x: besideX, y: L.groundY)
        } else {
            // above the car's front, under the drive button (shrinks if space is short)
            let driveBottom = L.drive.y - driveSize.height / 2 - 8
            gh = min(gh, max(60, driveBottom - carRect.maxY - 12))
            L.guide = CGPoint(x: min(safe.maxX - gh * guideAspect / 2 - 8, carRect.maxX - gh * guideAspect / 2), y: carRect.maxY + 8)
            if guideRect(L.guide, gh).intersects(CGRect(x: L.drive.x - driveSize.width / 2, y: L.drive.y - driveSize.height / 2,
                                                        width: driveSize.width, height: driveSize.height)) {
                L.guide.x = safe.maxX - gh * guideAspect / 2 - 8
                if guideRect(L.guide, gh).minX < L.drive.x + driveSize.width / 2 { gh = 0 }   // no room: Panda sits this one out
            }
        }
        L.guideHeight = gh; L.guideWidth = gh * guideAspect
        return L
    }

    /// Scene point → body-space (u, v) on the car (0…1, bottom-left origin), for a car node at `carPosition`
    /// scaled by `carScale`, with a body of `bodySize` (car units) anchored at `anchor`. Used for every wash touch,
    /// so the same spot on the car maps to the same cells before and after any live resize.
    static func bodyUV(scenePoint p: CGPoint, carPosition c: CGPoint, carScale k: CGFloat, bodySize b: CGSize, anchor a: CGPoint) -> (u: Float, v: Float) {
        let x = (p.x - c.x) / k, y = (p.y - c.y) / k
        return (Float((x + b.width * a.x) / b.width), Float((y + b.height * a.y) / b.height))
    }
    /// Inverse of bodyUV (for tests and effects placed on the car).
    static func scenePoint(u: Float, v: Float, carPosition c: CGPoint, carScale k: CGFloat, bodySize b: CGSize, anchor a: CGPoint) -> CGPoint {
        CGPoint(x: c.x + (CGFloat(u) * b.width - b.width * a.x) * k, y: c.y + (CGFloat(v) * b.height - b.height * a.y) * k)
    }
}
