import SwiftUI
import UIKit

/// One painted composition of the Oopsy home, with every interactive spot in the art's own pixels (top-left origin).
/// Three compositions exist (owner, 11 Dec 2026: redesign the home picture for iPhone and iPad):
/// - `square`: the approved owner picture `oopsy_home_plate` (1254 × 1254), measured; used whenever a dedicated
///   picture for the window's orientation is not bundled;
/// - `portrait`: `oopsy_home_portrait` (1024 × 1536) for portrait windows; iPhone crops its sides, iPad shows it whole;
/// - `landscape`: `oopsy_home_landscape` (1536 × 1024) for landscape windows; iPhone crops top and bottom.
/// The portrait and landscape numbers are measured on ChatGPT's review candidates (art/review/oopsy/candidates/). Those
/// pictures are NOT bundled: until one is copied into PoopMachine/Art/Oopsy, `pick` falls back to the approved plate.
struct OopsyHomeComposition: Equatable {
    enum Kind: String { case square, portrait, landscape }
    let kind: Kind
    let art: String
    let pixels: CGSize
    /// Must always be fully visible inside the safe area: wordmark, Oopsy, both doors with labels and play buttons, corner buttons.
    let keep: CGRect
    let funDoor: CGRect, learnDoor: CGRect, funRim: CGRect, learnRim: CGRect
    let funPlay: CGPoint, learnPlay: CGPoint, playRadius: CGFloat
    let grownUps: CGPoint, settings: CGPoint, cornerRadius: CGFloat
    let oopsy: CGRect
    let stars: [CGPoint]
    let measured: Bool

    func door(_ d: OopsyDoor) -> CGRect { d == .fun ? funDoor : learnDoor }
    func rim(_ d: OopsyDoor) -> CGRect { d == .fun ? funRim : learnRim }
    func play(_ d: OopsyDoor) -> CGPoint { d == .fun ? funPlay : learnPlay }
    var aspect: CGFloat { pixels.width / pixels.height }

    static let square = OopsyHomeComposition(
        kind: .square, art: OopsyPlate.art, pixels: CGSize(width: OopsyPlate.size, height: OopsyPlate.size),
        keep: CGRect(x: 0, y: 0, width: OopsyPlate.size, height: OopsyPlate.size),
        funDoor: OopsyPlate.funDoor, learnDoor: OopsyPlate.learnDoor, funRim: OopsyPlate.funRim, learnRim: OopsyPlate.learnRim,
        funPlay: OopsyPlate.funPlay, learnPlay: OopsyPlate.learnPlay, playRadius: OopsyPlate.playRadius,
        grownUps: OopsyPlate.grownUps, settings: OopsyPlate.settings, cornerRadius: OopsyPlate.cornerRadius,
        oopsy: OopsyPlate.oopsy, stars: OopsyPlate.stars, measured: true)

    /// Measured on ChatGPT's review candidate (art/review/oopsy/candidates/oopsy_home_portrait.png, 11 Dec 2026). Its corner
    /// buttons sit wider than the brief's 62 % centre, so `keep` runs from the Grown-ups to the Settings button (75 %);
    /// on iPhone the picture then sits whole across the width with matching sky and lawn above and below.
    static let portrait = OopsyHomeComposition(
        kind: .portrait, art: "oopsy_home_portrait", pixels: CGSize(width: 1024, height: 1536),
        keep: CGRect(x: 130, y: 255, width: 765, height: 895),
        funDoor: CGRect(x: 172, y: 765, width: 300, height: 380), learnDoor: CGRect(x: 558, y: 765, width: 305, height: 380),
        funRim: CGRect(x: 150, y: 730, width: 345, height: 425), learnRim: CGRect(x: 535, y: 730, width: 350, height: 425),
        funPlay: CGPoint(x: 320, y: 1065), learnPlay: CGPoint(x: 725, y: 1060), playRadius: 50,
        grownUps: CGPoint(x: 185, y: 308), settings: CGPoint(x: 838, y: 308), cornerRadius: 48,
        oopsy: CGRect(x: 330, y: 450, width: 360, height: 290),
        stars: [CGPoint(x: 228, y: 382), CGPoint(x: 733, y: 272), CGPoint(x: 298, y: 518), CGPoint(x: 682, y: 492),
                CGPoint(x: 560, y: 250), CGPoint(x: 640, y: 1190), CGPoint(x: 240, y: 1255), CGPoint(x: 780, y: 1180)],
        measured: true)

    /// Measured on ChatGPT's review candidate (art/review/oopsy/candidates/oopsy_home_landscape.png, 11 Dec 2026). Its
    /// wordmark starts near the top edge, so `keep` covers y 40–835 (78 %) rather than the brief's 66 %; on a wide iPhone
    /// the picture then sits whole in height with matching garden at the sides.
    static let landscape = OopsyHomeComposition(
        kind: .landscape, art: "oopsy_home_landscape", pixels: CGSize(width: 1536, height: 1024),
        keep: CGRect(x: 270, y: 40, width: 995, height: 795),
        funDoor: CGRect(x: 405, y: 465, width: 310, height: 360), learnDoor: CGRect(x: 820, y: 465, width: 310, height: 360),
        funRim: CGRect(x: 385, y: 440, width: 350, height: 400), learnRim: CGRect(x: 800, y: 440, width: 350, height: 400),
        funPlay: CGPoint(x: 555, y: 755), learnPlay: CGPoint(x: 970, y: 755), playRadius: 50,
        grownUps: CGPoint(x: 330, y: 157), settings: CGPoint(x: 1207, y: 157), cornerRadius: 50,
        oopsy: CGRect(x: 585, y: 215, width: 370, height: 215),
        stars: [CGPoint(x: 455, y: 125), CGPoint(x: 1105, y: 155), CGPoint(x: 1050, y: 60), CGPoint(x: 470, y: 300),
                CGPoint(x: 1005, y: 335), CGPoint(x: 1300, y: 260), CGPoint(x: 430, y: 900), CGPoint(x: 1120, y: 880)],
        measured: true)

    /// Portrait windows use the portrait picture and landscape windows the landscape one, when bundled; otherwise the
    /// approved square picture. Decided by the window's own shape, never by device type.
    static func pick(width: CGFloat, height: CGFloat, has: (String) -> Bool) -> OopsyHomeComposition {
        let preferred = height >= width ? portrait : landscape
        return has(preferred.art) ? preferred : square
    }
    static func pick(width: CGFloat, height: CGFloat) -> OopsyHomeComposition {
        pick(width: width, height: height) { ArtLoader.image($0) != nil }
    }

    var image: UIImage? { ArtLoader.image(art) }
    private static var crops: [String: UIImage] = [:]
    /// The painted leaf cut out of the picture itself, so the opening door is pixel-identical to the scene at rest.
    func leaf(_ d: OopsyDoor) -> UIImage? {
        let key = "\(art).\(d.rawValue)"
        if let c = Self.crops[key] { return c }
        guard let cg = image?.cgImage else { return nil }
        let k = CGFloat(cg.width) / pixels.width, r = door(d)
        guard let cut = cg.cropping(to: CGRect(x: r.minX * k, y: r.minY * k, width: r.width * k, height: r.height * k)) else { return nil }
        let u = UIImage(cgImage: cut); Self.crops[key] = u; return u
    }
}

/// Where a composition sits in a window. One rule for every window shape:
/// 1. the `keep` region (wordmark, Oopsy, doors, buttons) is always wholly inside the safe area, so nothing important
///    is ever under the status bar, Dynamic Island, home indicator, a notch or the iPhone Duo hinge side;
/// 2. within that limit the picture is as large as possible, up to covering the whole window (the optional scenery
///    outside `keep` is then cropped);
/// 3. if it cannot cover, the uncovered margins show the matching garden and the picture's inner edges are feathered.
struct OopsyPlateLayout: Equatable {
    var composition: OopsyHomeComposition
    var origin: CGPoint
    var size: CGSize
    var window: CGSize
    var safe: CGRect

    static func compute(width: CGFloat, height: CGFloat, top: CGFloat, bottom: CGFloat, leading: CGFloat, trailing: CGFloat,
                        composition c: OopsyHomeComposition = .square) -> OopsyPlateLayout {
        let safe = CGRect(x: leading, y: top, width: max(0, width - leading - trailing), height: max(0, height - top - bottom))
        let pw = c.pixels.width, ph = c.pixels.height
        let cover = max(width / pw, height / ph)
        let keepFit = min(safe.width / c.keep.width, safe.height / c.keep.height)
        let k = max(0, min(cover, keepFit))
        let w = pw * k, h = ph * k
        func place(_ keepMin: CGFloat, _ keepLen: CGFloat, _ artLen: CGFloat, _ safeMin: CGFloat, _ safeLen: CGFloat, _ winLen: CGFloat) -> CGFloat {
            let centred = safeMin + safeLen / 2 - (keepMin + keepLen / 2) * k
            let lo = safeMin - keepMin * k, hi = safeMin + safeLen - (keepMin + keepLen) * k      // keep inside the safe area
            var v = min(max(centred, lo), hi)
            if artLen >= winLen - 0.5 {                                                             // and cover the window if we can
                let clo = max(lo, winLen - artLen), chi = min(hi, 0)
                if clo <= chi { v = min(max(v, clo), chi) }
            }
            return v
        }
        let x = place(c.keep.minX, c.keep.width, w, safe.minX, safe.width, width)
        let y = place(c.keep.minY, c.keep.height, h, safe.minY, safe.height, height)
        return OopsyPlateLayout(composition: c, origin: CGPoint(x: x, y: y), size: CGSize(width: w, height: h),
                                window: CGSize(width: width, height: height), safe: safe)
    }

    /// Points per art pixel.
    var k: CGFloat { size.width / max(1, composition.pixels.width) }
    var frame: CGRect { CGRect(origin: origin, size: size) }
    func rect(_ r: CGRect) -> CGRect { CGRect(x: origin.x + r.minX * k, y: origin.y + r.minY * k, width: r.width * k, height: r.height * k) }
    func point(_ p: CGPoint) -> CGPoint { CGPoint(x: origin.x + p.x * k, y: origin.y + p.y * k) }
    /// A round corner button's touch area: the painted circle, never smaller than 48 pt, kept inside the safe area and the picture.
    func corner(_ p: CGPoint) -> CGRect {
        let c = point(p), bounds = frame.intersection(safe)
        // Transient zero-size layout passes (live resizing): never hand SwiftUI non-finite or negative geometry.
        guard !bounds.isNull, !bounds.isEmpty, bounds.width.isFinite, bounds.height.isFinite else { return .zero }
        let d = min(max(48, composition.cornerRadius * 2 * k), bounds.width, bounds.height)
        let x = min(max(c.x - d / 2, bounds.minX), bounds.maxX - d), y = min(max(c.y - d / 2, bounds.minY), bounds.maxY - d)
        return CGRect(x: x, y: y, width: d, height: d)
    }
    /// Edges of the picture that lie inside the window (more than 1 pt in), which get the soft scenery join.
    var innerEdges: (leading: Bool, trailing: Bool, top: Bool, bottom: Bool) {
        (origin.x > 1, origin.x + size.width < window.width - 1, origin.y > 1, origin.y + size.height < window.height - 1)
    }
    /// Width of the soft join, in points: 7 % of the picture's shorter side.
    var featherWidth: CGFloat { min(size.width, size.height) * 0.07 }
}

/// Fades only the picture's inner edges (`OopsyPlateLayout.innerEdges`), so the painted scene runs on into the garden
/// without a visible seam; edges at the window border stay sharp.
struct OopsyFeather: ViewModifier {
    let layout: OopsyPlateLayout
    func body(content: Content) -> some View {
        let e = layout.innerEdges, fw = layout.featherWidth / max(1, layout.size.width), fh = layout.featherWidth / max(1, layout.size.height)
        content
            .mask(LinearGradient(stops: [.init(color: e.leading ? .clear : .black, location: 0), .init(color: .black, location: e.leading ? fw : 0),
                                         .init(color: .black, location: e.trailing ? 1 - fw : 1), .init(color: e.trailing ? .clear : .black, location: 1)],
                                 startPoint: .leading, endPoint: .trailing))
            .mask(LinearGradient(stops: [.init(color: e.top ? .clear : .black, location: 0), .init(color: .black, location: e.top ? fh : 0),
                                         .init(color: .black, location: e.bottom ? 1 - fh : 1), .init(color: e.bottom ? .clear : .black, location: 1)],
                                 startPoint: .top, endPoint: .bottom))
    }
}
