import Foundation
import CoreGraphics

/// The owner's brand direction of 5 Dec 2026; the Oopsy home is the home for everyone since the owner's approval on 11 Dec 2026.
/// Deliberately NOT changed here: the bundle display name, bundle IDs, App Store name, purchase identifiers and release
/// settings (those change only with the owner's explicit approval, together with App Store Connect).
enum OopsyBrand {
    static let appName = "OOPSY"
    /// The full product name (App Store name, about screens): brand plus tagline.
    static let fullName = "OOPSY — Oops! I’m Learning!"
    static let mascot = "Oopsy"
    static let tagline = "Oops! I’m Learning!"
    static let signature = "Oopsy! Let’s try again!"

    /// The Oopsy home (owner's own picture: OOPSY title, Oopsy between the FUN and LEARNING doors) is the home every
    /// child sees (owner, 11 Dec 2026: only the OOPSY name and Oopsy on the home). The old playroom home stays in
    /// the source only for developers: `-devGames YES -devClassicHome YES`.
    static var showsOopsyHome: Bool {
        !(GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devClassicHome"))
    }
    /// Developer switch for the unapproved Oopsy preview sounds: `-devGames YES` AND `-devOopsyHome YES`. Off for children.
    static var showsDevPreview: Bool {
        GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devOopsyHome")
    }
}

/// The two big doors of the Oopsy home. They open the existing LEARN and FUN libraries (same catalogue, same stable IDs).
enum OopsyDoor: String, CaseIterable, Identifiable {
    case fun, learning
    var id: String { rawValue }
    var world: World { self == .fun ? .fun : .learn }
    var title: String { self == .fun ? "FUN" : "LEARNING" }
    var label: String { self == .fun ? "Fun Games" : "Learning Games" }
    var hint: String { self == .fun ? "Opens the fun games." : "Opens the learning games: letters, numbers, colours and shapes." }
    var spoken: String { self == .fun ? "Fun games! Let’s play!" : "Learning games! Let’s learn!" }
    /// SF Symbols used until the painted doors arrive.
    var symbol: String { self == .fun ? "gamecontroller.fill" : "book.fill" }
    /// Painted layers, if bundled (see docs/OOPSY_HOME.md); otherwise each layer is drawn. The frame stays put, the
    /// interior is the warm doorway seen as the leaf swings open on its hinge.
    var frameArt: String { "oopsy_doorframe_\(rawValue)" }
    var interiorArt: String { "oopsy_doorway_\(rawValue)" }
    var leafArt: String { "oopsy_doorleaf_\(rawValue)" }
    var welcome: String { self == .fun ? "Welcome to Oopsy’s Fun World!" : "Welcome to Oopsy’s Learning World!" }
}

/// Pure layout of the Oopsy home, in points, top-left origin (SwiftUI). Mirrored by scripts/check_oopsy.py, which
/// proves it on the 14 window shapes (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo outer/inner).
struct OopsyHomeLayout: Equatable {
    var safe: CGRect
    var grownUps: CGRect
    var settings: CGRect
    var title: CGRect
    var funDoor: CGRect
    var learnDoor: CGRect
    var oopsy: CGRect

    static let corner: CGFloat = 60
    static let cornerInset: CGFloat = 10
    static let maxDoorWidth: CGFloat = 340
    static let doorAspect: CGFloat = 1.45      // height ÷ width of an arched door
    static let gapRatio: CGFloat = 0.45        // the gap Oopsy peeks through, as a share of a door's width
    static let margin: CGFloat = 16

    func door(_ d: OopsyDoor) -> CGRect { d == .fun ? funDoor : learnDoor }

    static func compute(width: CGFloat, height: CGFloat, top: CGFloat, bottom: CGFloat, leading: CGFloat, trailing: CGFloat) -> OopsyHomeLayout {
        let safe = CGRect(x: leading, y: top, width: max(0, width - leading - trailing), height: max(0, height - top - bottom))
        let grownUps = CGRect(x: safe.minX + cornerInset, y: safe.minY + 6, width: corner, height: corner)
        let settings = CGRect(x: safe.maxX - cornerInset - corner, y: safe.minY + 6, width: corner, height: corner)
        let titleH = min(64, max(44, safe.height * 0.09))
        let title = CGRect(x: grownUps.maxX + 8, y: safe.minY + 6, width: max(0, settings.minX - grownUps.maxX - 16), height: titleH)
        let areaTop = max(title.maxY, grownUps.maxY) + 12
        let area = CGRect(x: safe.minX + margin, y: areaTop, width: max(0, safe.width - 2 * margin), height: max(0, safe.maxY - margin - areaTop))
        let doorW = min(area.width / (2 + gapRatio), area.height / doorAspect, maxDoorWidth)
        let doorH = doorW * doorAspect
        let gap = doorW * gapRatio
        let x0 = area.midX - (2 * doorW + gap) / 2
        let y = area.maxY - doorH - (area.height - doorH) * 0.35
        let funDoor = CGRect(x: x0, y: y, width: doorW, height: doorH)
        let learnDoor = CGRect(x: x0 + doorW + gap, y: y, width: doorW, height: doorH)
        let oopsyW = gap * 1.9
        let oopsy = CGRect(x: funDoor.maxX + gap / 2 - oopsyW / 2, y: y + doorH * 0.30, width: oopsyW, height: min(oopsyW * 1.1, area.maxY - (y + doorH * 0.30)))
        return OopsyHomeLayout(safe: safe, grownUps: grownUps, settings: settings, title: title, funDoor: funDoor, learnDoor: learnDoor, oopsy: oopsy)
    }
}
