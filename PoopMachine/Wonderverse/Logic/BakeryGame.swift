import CoreGraphics
import Foundation

/// Little Bakery (`littleBakery`): rules and layout, free of SpriteKit/UIKit so they are unit-tested.
///
/// Loop: choose a recipe → drag its ingredients into the bowl → stir with a finger → tap the oven and wait for the
/// ding → drag toppings on → serve it to Panda → choose again. No timer pressure, no wrong ingredients (only the
/// recipe's own are offered), nothing can burn. An interrupted touch or a paused app never loses progress.
struct BakeryGame: Equatable {
    struct Recipe: Equatable { let id: String; let title: String; let art: String; let standIn: String; let ingredients: [String] }
    static let recipes: [Recipe] = [
        .init(id: "cupcake", title: "Cupcakes", art: "bakery_treat_cupcake", standIn: "🧁", ingredients: ["flour", "egg", "butter", "sugar"]),
        .init(id: "biscuit", title: "Biscuits", art: "bakery_treat_biscuit", standIn: "🍪", ingredients: ["flour", "butter", "sugar", "honey"]),
        .init(id: "cake", title: "Birthday cake", art: "bakery_treat_cake", standIn: "🎂", ingredients: ["flour", "egg", "milk", "sugar"]),
        .init(id: "bread", title: "Bread", art: "bakery_treat_bread", standIn: "🍞", ingredients: ["flour", "milk", "butter", "honey"]),
    ]
    /// Stand-in pictures (development only) for the draggable things; the art is `obj_<word>`.
    static let standIns: [String: String] = ["flour": "🌾", "egg": "🥚", "milk": "🥛", "butter": "🧈", "sugar": "🍚", "honey": "🍯",
                                              "icing": "🍥", "sprinkles": "🎊", "strawberry": "🍓", "cherry": "🍒"]
    static let toppings = ["icing", "sprinkles", "strawberry", "cherry"]
    static let stirDistance: CGFloat = 1400          // points of finger travel inside the bowl (about 6 slow circles)
    static let bakeSeconds: Double = 4
    static let maxToppings = 8

    enum Stage: Equatable { case choose, ingredients, mix, bake, decorate, serve }
    private(set) var stage: Stage = .choose
    private(set) var recipe: Int?
    private(set) var added: [String] = []
    private(set) var stirred: CGFloat = 0            // 0…1
    private(set) var ovenOn = false
    private(set) var bake: Double = 0                // 0…1
    private(set) var toppingCount = 0
    private(set) var served = 0

    var current: Recipe? { recipe.map { Self.recipes[$0] } }
    /// Ingredients still to go in, in recipe order.
    var remaining: [String] { (current?.ingredients ?? []).filter { !added.contains($0) } }

    @discardableResult mutating func choose(_ i: Int) -> Bool {
        guard stage == .choose, Self.recipes.indices.contains(i) else { return false }
        recipe = i; added = []; stirred = 0; ovenOn = false; bake = 0; toppingCount = 0; stage = .ingredients
        return true
    }
    /// True when the ingredient went in. The last one moves on to stirring.
    @discardableResult mutating func add(_ ingredient: String) -> Bool {
        guard stage == .ingredients, remaining.contains(ingredient) else { return false }
        added.append(ingredient)
        if remaining.isEmpty { stage = .mix }
        return true
    }
    /// Finger travel inside the bowl. Returns true at the moment the batter is ready. Big jumps (a window resize,
    /// a second finger landing) are capped so the stage can never be skipped by accident.
    @discardableResult mutating func stir(by distance: CGFloat) -> Bool {
        guard stage == .mix, distance > 0 else { return false }
        stirred = min(1, stirred + min(distance, 120) / Self.stirDistance)
        if stirred >= 1 { stage = .bake; return true }
        return false
    }
    @discardableResult mutating func startOven() -> Bool {
        guard stage == .bake, !ovenOn else { return false }
        ovenOn = true; return true
    }
    /// Advances baking. Returns true at the ding. A long gap (app in the background) counts as one small step.
    @discardableResult mutating func tick(_ dt: Double) -> Bool {
        guard stage == .bake, ovenOn, dt > 0 else { return false }
        bake = min(1, bake + min(dt, 0.1) / Self.bakeSeconds)
        if bake >= 1 { stage = .decorate; return true }
        return false
    }
    @discardableResult mutating func addTopping() -> Bool {
        guard stage == .decorate, toppingCount < Self.maxToppings else { return false }
        toppingCount += 1; return true
    }
    /// Serving is always allowed once it is baked (decorating is optional).
    @discardableResult mutating func serve() -> Bool {
        guard stage == .decorate else { return false }
        stage = .serve; return true
    }
    mutating func finishServing() {
        guard stage == .serve else { return }
        served += 1; recipe = nil; added = []; stirred = 0; ovenOn = false; bake = 0; toppingCount = 0; stage = .choose
    }
    /// Back to the recipe cards from anywhere (the child changed their mind). Keeps the served count.
    mutating func startAgain() { let s = served; self = BakeryGame(); served = s }
}

/// Screen layout from the window size and safe-area insets only (origin at the window centre, y up).
struct BakeryLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    static let buttonRadius: CGFloat = 44

    var wide = false
    var backButton = CGRect.zero
    var again = CGPoint.zero                   // recipe-cards button (top right, 36 pt radius)
    var stars = CGPoint.zero                   // served stars, in the header beside the back button
    var starsScale: CGFloat = 1
    var bowl = CGRect.zero                     // bowl / oven / finished treat
    var action = CGPoint.zero                  // oven and serve button (44 pt radius)
    var shelf = CGRect.zero                    // recipe cards, ingredients, toppings and the customer
    var spots: [CGPoint] = []                  // four places on the shelf
    var itemSize: CGFloat = 96
    var customerHeight: CGFloat = 160

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets) -> BakeryLayout {
        var L = BakeryLayout()
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: safe.minX + 14, y: safe.maxY - 10 - 72, width: 72, height: 72)
        L.again = CGPoint(x: safe.maxX - 14 - 36, y: L.backButton.midY)
        let bandBottom = L.backButton.minY - 10
        L.wide = safe.width > safe.height * 1.25
        let r = buttonRadius
        if L.wide {
            // bowl on the left; shelf on the right at full height, with the oven/serve button up beside the recipe button
            L.action = CGPoint(x: L.again.x - 36 - 12 - r, y: safe.maxY - 10 - r)
            let left = CGRect(x: safe.minX + 10, y: safe.minY + 14, width: safe.width / 2 - 15, height: bandBottom - safe.minY - 14)
            let bw = min(left.width * 0.8, 320, left.height * 0.8 / 0.7)
            L.bowl = CGRect(x: left.midX - bw / 2, y: left.midY - bw * 0.35, width: bw, height: bw * 0.7)
            let bottom = safe.minY + 14
            L.shelf = CGRect(x: safe.midX + 5, y: bottom, width: safe.width / 2 - 15, height: L.action.y - r - 10 - bottom)
        } else {
            // action button at the bottom, bowl above it, shelf between the bowl and the header
            L.action = CGPoint(x: safe.midX, y: safe.minY + 14 + r)
            let bowlBottom = L.action.y + r + 12
            let bw = min(safe.width * 0.62, 300, (bandBottom - bowlBottom) * 0.42 / 0.7)
            L.bowl = CGRect(x: safe.midX - bw / 2, y: bowlBottom, width: bw, height: bw * 0.7)
            let bottom = L.bowl.maxY + 16
            L.shelf = CGRect(x: safe.minX + 10, y: bottom, width: safe.width - 20, height: bandBottom - bottom)
        }
        let freeL = L.backButton.maxX + 10, freeR = (L.wide ? L.action.x - r : L.again.x - 36) - 10
        L.stars = CGPoint(x: (freeL + freeR) / 2, y: L.backButton.midY)
        L.starsScale = min(1, (freeR - freeL) / 170)
        let row = !L.wide && L.shelf.width / 4 >= 84 && L.shelf.height < L.shelf.width * 0.7
        let c = row ? 4 : 2, rws = row ? 1 : 2
        let cw = L.shelf.width / CGFloat(c), ch = L.shelf.height / CGFloat(rws)
        L.itemSize = min(cw * 0.84, ch * 0.84, min(W, H) * 0.24)
        L.spots = (0..<4).map { k in CGPoint(x: L.shelf.minX + (CGFloat(k % c) + 0.5) * cw, y: L.shelf.maxY - (CGFloat(k / c) + 0.5) * ch) }
        L.customerHeight = min(L.shelf.height * 0.9, 200)
        return L
    }

    func spotIndex(at p: CGPoint) -> Int? {
        guard let i = spots.indices.min(by: { hypot(spots[$0].x - p.x, spots[$0].y - p.y) < hypot(spots[$1].x - p.x, spots[$1].y - p.y) }) else { return nil }
        return hypot(spots[i].x - p.x, spots[i].y - p.y) <= max(itemSize * 0.6, 44) ? i : nil
    }
}

extension BakeryGame {
    /// Phase 2 (ChatGPT flagship review) timings and sizes for Little Bakery's polish.
    enum Polish {
        /// An ingredient glides into the bowl and sinks under the mixture.
        static let glide: TimeInterval = 0.35
        /// Steam rises from the oven over the last quarter of the bake, one puff at most this often.
        static let steamFrom: Double = 0.75
        static let steamEvery: TimeInterval = 0.45
        /// The wow: the finished treat at centre stage (share of the screen width), a 0.4 s bounce, held 2 s, then to Panda.
        static let revealShare: CGFloat = 0.35
        static let bounce: TimeInterval = 0.4
        static let hold: TimeInterval = 2.0
        static func steams(bake: Double) -> Bool { bake >= steamFrom && bake < 1 }
    }
}
