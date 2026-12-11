import SwiftUI
import UIKit

/// One painted composition of the Oopsy home, with every interactive spot in the art's own pixels (top-left origin).
/// Three compositions exist (owner, 11 Dec 2026: redesign the home picture for iPhone and iPad):
/// - `square`: the approved owner picture `oopsy_home_plate` (1254 × 1254), measured; used whenever a dedicated
///   picture for the window's orientation is not bundled;
/// - `portrait`: `oopsy_home_portrait` (1024 × 1536) for portrait windows; iPhone crops its sides, iPad shows it whole;
/// - `landscape`: `oopsy_home_landscape` (1536 × 1024) for landscape windows; iPhone crops top and bottom.
/// The portrait and landscape numbers are PLACEHOLDERS taken from the redesign brief (`measured == false`) until the
/// pictures arrive; they must then be re-measured on the delivered art (see docs/OOPSY_HOME.md, "Hit-box contract").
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

    /// Placeholder (brief): key content inside the centre 62 % of the width (x 194–830), 7 % clear sky at the top.
    static let portrait = OopsyHomeComposition(
        kind: .portrait, art: "oopsy_home_portrait", pixels: CGSize(width: 1024, height: 1536),
        keep: CGRect(x: 194, y: 100, width: 636, height: 1240),
        funDoor: CGRect(x: 215, y: 860, width: 285, height: 430), learnDoor: CGRect(x: 524, y: 860, width: 285, height: 430),
        funRim: CGRect(x: 200, y: 835, width: 315, height: 470), learnRim: CGRect(x: 509, y: 835, width: 315, height: 470),
        funPlay: CGPoint(x: 357, y: 1215), learnPlay: CGPoint(x: 666, y: 1215), playRadius: 48,
        grownUps: CGPoint(x: 250, y: 170), settings: CGPoint(x: 774, y: 170), cornerRadius: 50,
        oopsy: CGRect(x: 372, y: 540, width: 280, height: 300),
        stars: [CGPoint(x: 120, y: 160), CGPoint(x: 900, y: 230), CGPoint(x: 90, y: 620), CGPoint(x: 930, y: 600),
                CGPoint(x: 300, y: 470), CGPoint(x: 730, y: 470), CGPoint(x: 80, y: 1440), CGPoint(x: 950, y: 1420)],
        measured: false)

    /// Placeholder (brief): key content inside the centre 70 % of the width (x 230–1306) and 66 % of the height (y 174–850).
    static let landscape = OopsyHomeComposition(
        kind: .landscape, art: "oopsy_home_landscape", pixels: CGSize(width: 1536, height: 1024),
        keep: CGRect(x: 230, y: 174, width: 1076, height: 676),
        funDoor: CGRect(x: 420, y: 480, width: 300, height: 350), learnDoor: CGRect(x: 816, y: 480, width: 300, height: 350),
        funRim: CGRect(x: 400, y: 455, width: 340, height: 390), learnRim: CGRect(x: 796, y: 455, width: 340, height: 390),
        funPlay: CGPoint(x: 570, y: 770), learnPlay: CGPoint(x: 966, y: 770), playRadius: 44,
        grownUps: CGPoint(x: 290, y: 232), settings: CGPoint(x: 1246, y: 232), cornerRadius: 48,
        oopsy: CGRect(x: 628, y: 280, width: 280, height: 190),
        stars: [CGPoint(x: 120, y: 140), CGPoint(x: 1420, y: 160), CGPoint(x: 160, y: 520), CGPoint(x: 1380, y: 520),
                CGPoint(x: 360, y: 380), CGPoint(x: 1180, y: 380), CGPoint(x: 100, y: 940), CGPoint(x: 1440, y: 930)],
        measured: false)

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
        let c = point(p), d = max(48, composition.cornerRadius * 2 * k)
        let bounds = frame.intersection(safe)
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
