import CoreGraphics

/// Screen-space layout of Alphabet Village's own controls (origin at the window centre, y up), from the window size
/// and safe-area insets only. Checked by scripts/check_village_layout.py and VillageControlsLayoutTests.
/// • mode button (Explore ⇄ Sounds, 150×70): bottom-right, inside the safe area
/// • room exit (84 pt disc): bottom centre, above the home indicator
/// • star counter (5 × 44 pt, 250 wide) and room title (≈160 wide): top centre, never under the back button
struct VillageControlsLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    static let modeSize = CGSize(width: 150, height: 70)
    static let modeHitRadius: CGFloat = 70
    static let exitRadius: CGFloat = 42
    static let exitHitRadius: CGFloat = 50
    static let hudSize = CGSize(width: 250, height: 44)
    static let titleSize = CGSize(width: 170, height: 90)

    var mode = CGPoint.zero, exit = CGPoint.zero, hud = CGPoint.zero, roomTitle = CGPoint.zero
    var roomTitleScale: CGFloat = 1        // shrinks only when even the free space beside the back button is tight
    var panel = CGRect.zero                // the room (art + play area)
    var short = false
    var exitScale: CGFloat = 1
    var objectSize: CGFloat = 100
    var backButton = CGRect.zero

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> VillageControlsLayout {
        var L = VillageControlsLayout()
        L.backButton = CGRect(x: -W / 2 + ins.left + 14, y: H / 2 - ins.top - 10 - 72, width: 72, height: 72)
        L.mode = CGPoint(x: W / 2 - ins.right - 12 - modeSize.width / 2, y: -H / 2 + ins.bottom + 12 + modeSize.height / 2)
        // top-centre items drop below the back button when the window is too narrow to keep them beside it
        func clearOfBack(_ w: CGFloat, _ h: CGFloat, preferredTop: CGFloat) -> CGFloat {
            let rect = CGRect(x: -w / 2, y: H / 2 - preferredTop - h / 2, width: w, height: h)
            return rect.intersects(L.backButton.insetBy(dx: -8, dy: -8)) ? L.backButton.minY - 12 - h / 2 : H / 2 - preferredTop
        }
        L.hud = CGPoint(x: 0, y: clearOfBack(hudSize.width, hudSize.height, preferredTop: max(70, ins.top + 40)))
        // Room panel and its own controls. Everything derives from the safe area, so the title, the back button and
        // the exit never sit on the room art. Short windows (landscape phones, short Stage Manager windows) move the
        // title beside the back button and the exit to the top-right corner, which more than doubles the room height.
        L.short = H < 560
        let sideL = max(14, ins.left + 6), sideR = max(14, ins.right + 6)
        if L.short {
            let topInset = ins.top + 90, bottomInset = max(12, ins.bottom + 8)
            L.panel = CGRect(x: -W / 2 + sideL, y: -H / 2 + bottomInset, width: W - sideL - sideR, height: H - topInset - bottomInset)
            L.roomTitleScale = 0.72
            L.roomTitle = CGPoint(x: L.backButton.maxX + 10 + titleSize.width * 0.72 / 2, y: L.backButton.midY)
            L.exitScale = 36 / exitRadius
            L.exit = CGPoint(x: W / 2 - ins.right - 14 - 36, y: H / 2 - ins.top - 10 - 36)
        } else {
            let topInset = max(140, ins.top + 94), bottomInset = max(120, ins.bottom + 106)
            L.panel = CGRect(x: -W / 2 + sideL, y: -H / 2 + bottomInset, width: W - sideL - sideR, height: H - topInset - bottomInset)
            L.exit = CGPoint(x: 0, y: -H / 2 + bottomInset - 6 - exitRadius)
            let titleY = H / 2 - (topInset - 4 - titleSize.height / 2)
            let centred = CGRect(x: -titleSize.width / 2, y: titleY - titleSize.height / 2, width: titleSize.width, height: titleSize.height)
            if centred.intersects(L.backButton.insetBy(dx: -8, dy: -8)) {
                // narrow windows: slide into the free space right of the back button
                let left = L.backButton.maxX + 8, right = W / 2 - ins.right - 4
                L.roomTitleScale = min(1, (right - left) / titleSize.width)
                L.roomTitle = CGPoint(x: (left + right) / 2, y: titleY)
            } else {
                L.roomTitle = CGPoint(x: 0, y: titleY)
            }
        }
        // big toddler-sized objects, but never taller than the room allows
        L.objectSize = min(min(W, H) * 0.3, L.panel.height * 0.42)
        return L
    }

    /// Street geometry used by AlphabetVillageScene.makeHouse: the house line sits at `groundFraction` × H below the
    /// window centre and each door's top edge at `doorTopFraction` × house width above it (door: 0.02…0.52 of the house).
    static let groundFraction: CGFloat = 0.18, doorTopFraction: CGFloat = 0.52
    static let doorBottomFraction: CGFloat = 0.02
    /// Clear space kept between a door's top and the top bar (the back button incl. its 1.12× tap nudge, and the stars),
    /// and between a door's bottom and the mode button.
    static let doorBackClearance: CGFloat = 8, doorStarsClearance: CGFloat = 4, doorModeClearance: CGFloat = 4

    /// Street house line (y up from the window centre): the usual -0.18 H, lowered only where a door would otherwise
    /// reach the back button or the star counter (short landscape windows such as iPhone SE landscape), and never so far
    /// that a door reaches the mode button. Houses, doors, hinges and letters keep their size and proportions; every
    /// other window keeps exactly the previous line.
    /// `usual` is the line the window would otherwise show: -0.18 H when the street is built; after a live resize, the build
    /// line seen through the refitted camera (so every non-short window keeps exactly its previous line).
    static func streetGroundY(width W: CGFloat, height H: CGFloat, insets ins: Insets, houseWidth houseW: CGFloat, usual preferred: CGFloat? = nil) -> CGFloat {
        let L = compute(width: W, height: H, insets: ins)
        let topBar = min(L.backButton.minY - doorBackClearance, L.hud.y - hudSize.height / 2 - doorStarsClearance)
        let modeTop = L.mode.y + modeSize.height / 2 + doorModeClearance
        let usual = preferred ?? -H * groundFraction
        return max(min(usual, topBar - doorTopFraction * houseW), min(usual, modeTop - doorBottomFraction * houseW))
    }

    /// The mode button as drawn (SKShapeNode rectOf 150×70, cornerRadius 35, lineWidth 5): a capsule; with half its stroke.
    static let modeCornerRadius: CGFloat = 35, modeStrokeWidth: CGFloat = 5

    /// True on the visible mode button (screen points, y up, around its centre `m`).
    static func isOnModeSurface(_ p: CGPoint, modeCentre m: CGPoint) -> Bool {
        let s = modeStrokeWidth / 2
        let r = CGRect(x: m.x - modeSize.width / 2 - s, y: m.y - modeSize.height / 2 - s, width: modeSize.width + 2 * s, height: modeSize.height + 2 * s)
        return CGPath(roundedRect: r, cornerWidth: modeCornerRadius + s, cornerHeight: modeCornerRadius + s, transform: nil).contains(p)
    }

    /// Street touch priority. The mode button keeps its 70 pt touch circle and always wins on its visible surface; inside
    /// the circle but off that surface, a touch on a visible door's artwork belongs to the street (the house), not the mode.
    static func modeTakesTouch(_ p: CGPoint, modeCentre m: CGPoint, onVisibleDoor: Bool) -> Bool {
        let dx = p.x - m.x, dy = p.y - m.y
        guard (dx * dx + dy * dy).squareRoot() < modeHitRadius else { return false }
        return isOnModeSurface(p, modeCentre: m) || !onVisibleDoor
    }

    /// Row of the street backdrop art (`village_bg`, 1024×1536) where the houses stand, measured from the top.
    static let backdropGroundRow: CGFloat = 1044, backdropHeight: CGFloat = 1536

    /// Street backdrop fit in SCREEN space: always covers the window, and its ground row always sits exactly on the
    /// line the houses stand on (`groundScreenY`, y up from the window centre). Returns the scale and centre y.
    static func backdropFit(width W: CGFloat, height H: CGFloat, groundScreenY g: CGFloat, textureSize t: CGSize) -> (scale: CGFloat, centreY: CGFloat) {
        let gy = t.height * backdropGroundRow / backdropHeight
        let s = max(W / t.width, (H / 2 - g) / gy, (g + H / 2) / (t.height - gy)) * 1.004
        return (s, g + (gy - t.height / 2) * s)
    }
}
