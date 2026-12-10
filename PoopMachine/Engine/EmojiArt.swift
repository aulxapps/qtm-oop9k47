import SwiftUI
import UIKit

/// Owner-approved OOPSY artwork for emoji that games draw in code (art/handoff/priority_asset_manifest.csv, REUSE rows;
/// every file is in art/approved_baseline.json, owner decision 10 Dec 2026). Used by GraphicsContext.emoji (original
/// games) and FXTexture.cartoon (premium scenes). Unmapped emoji keep their existing cartoon / system drawing, and so
/// does any mapped emoji whose file is missing. 💩 (Plop's emoji) and 💨 are deliberately never mapped: the approved
/// welcome screen and Home draw them and must not change. Checked by scripts/check_emoji_art.py.
enum EmojiArt {
    static let table: [String: String] = [
        "\u{1F600}": "feelings_happy",   // 😀
        "\u{1F622}": "feelings_sad",   // 😢
        "\u{1F634}": "feelings_sleepy",   // 😴
        "\u{1F62E}": "feelings_surprised",   // 😮
        "\u{1F34E}": "obj_apple",   // 🍎
        "\u{1F33C}": "obj_daisy",   // 🌼
        "\u{1F49B}": "obj_heart",   // 💛
        "\u{26BD}": "obj_ball",   // ⚽
        "\u{1F388}": "obj_balloon",   // 🎈
        "\u{1F34C}": "obj_banana",   // 🍌
        "\u{1F6CF}": "obj_bed",   // 🛏
        "\u{1F41D}": "obj_bee",   // 🐝
        "\u{1F426}": "obj_bird",   // 🐦
        "\u{1F4E6}": "obj_box",   // 📦
        "\u{1F966}": "obj_broccoli",   // 🥦
        "\u{1F68C}": "obj_bus",   // 🚌
        "\u{1F98B}": "obj_butterfly",   // 🦋
        "\u{1F697}": "obj_car",   // 🚗
        "\u{1F431}": "obj_cat",   // 🐱
        "\u{1F9C0}": "obj_cheese",   // 🧀
        "\u{2601}": "obj_cloud",   // ☁
        "\u{1F36A}": "obj_cookie",   // 🍪
        "\u{1F42E}": "obj_cow",   // 🐮
        "\u{1F980}": "obj_crab",   // 🦀
        "\u{1F964}": "obj_cup",   // 🥤
        "\u{1F9C1}": "obj_cupcake",   // 🧁
        "\u{1F995}": "obj_dinosaur",   // 🦕
        "\u{1F436}": "obj_dog",   // 🐶
        "\u{1F369}": "obj_donut",   // 🍩
        "\u{1F986}": "obj_duck",   // 🦆
        "\u{1F95A}": "obj_egg",   // 🥚
        "\u{1F418}": "obj_elephant",   // 🐘
        "\u{1F440}": "obj_eyes",   // 👀
        "\u{1F41F}": "obj_fish",   // 🐟
        "\u{1F420}": "obj_fish",   // 🐠
        "\u{1F338}": "obj_flower",   // 🌸
        "\u{1F98A}": "obj_fox",   // 🦊
        "\u{1F438}": "obj_frog",   // 🐸
        "\u{1F992}": "obj_giraffe",   // 🦒
        "\u{1F347}": "obj_grapes",   // 🍇
        "\u{1F3A9}": "obj_hat",   // 🎩
        "\u{1F452}": "obj_hat",   // 👒
        "\u{1F414}": "obj_hen",   // 🐔
        "\u{1F434}": "obj_horse",   // 🐴
        "\u{1F366}": "obj_ice_cream",   // 🍦
        "\u{1FABC}": "obj_jellyfish",   // 🪼
        "\u{1FA81}": "obj_kite",   // 🪁
        "\u{1F41E}": "obj_ladybird",   // 🐞
        "\u{1F343}": "obj_leaf",   // 🍃
        "\u{1F33F}": "obj_leaves",   // 🌿
        "\u{1F981}": "obj_lion",   // 🦁
        "\u{1FAB5}": "obj_log",   // 🪵
        "\u{1F435}": "obj_monkey",   // 🐵
        "\u{1F319}": "obj_moon",   // 🌙
        "\u{1F444}": "obj_mouth",   // 👄
        "\u{1FABA}": "obj_nest",   // 🪺
        "\u{1F443}": "obj_nose",   // 👃
        "\u{1F419}": "obj_octopus",   // 🐙
        "\u{1F437}": "obj_pig",   // 🐷
        "\u{1F355}": "obj_pizza",   // 🍕
        "\u{1FA90}": "obj_planet",   // 🪐
        "\u{1F381}": "obj_present",   // 🎁
        "\u{1F430}": "obj_rabbit",   // 🐰
        "\u{1F308}": "obj_rainbow",   // 🌈
        "\u{1F680}": "obj_rocket",   // 🚀
        "\u{1F411}": "obj_sheep",   // 🐑
        "\u{1F40C}": "obj_snail",   // 🐌
        "\u{2B50}": "obj_star",   // ⭐
        "\u{1F353}": "obj_strawberry",   // 🍓
        "\u{2600}": "obj_sun",   // ☀
        "\u{1F33B}": "obj_sunflower",   // 🌻
        "\u{1F42F}": "obj_tiger",   // 🐯
        "\u{1F682}": "obj_train",   // 🚂
        "\u{1F333}": "obj_tree",   // 🌳
        "\u{1F996}": "obj_trex",   // 🦖
        "\u{1F422}": "obj_turtle",   // 🐢
        "\u{2602}": "obj_umbrella",   // ☂
        "\u{1F3BB}": "obj_violin",   // 🎻
        "\u{1F349}": "obj_watermelon",   // 🍉
        "\u{1F433}": "obj_whale",   // 🐳
        "\u{26F5}": "obj_yacht",   // ⛵
        "\u{1F993}": "obj_zebra",   // 🦓
        // generated OOPSY art (art/review/generated), wired after owner approval
        "\u{1F620}": "feelings_grumpy",   // 😠
        "\u{1F487}": "obj_haircut",   // 💇
        "\u{1F442}": "obj_ear",   // 👂
        "\u{1F47D}": "obj_alien",   // 👽
        "\u{1F3E1}": "obj_cottage",   // 🏡
        "\u{1F30E}": "obj_earth",   // 🌎
        "\u{261D}": "obj_finger_one",   // ☝️
        "\u{270C}": "obj_finger_two",   // ✌️
        "\u{1F6F8}": "obj_flying_saucer",   // 🛸
        "\u{1F354}": "obj_hamburger",   // 🍔
        "\u{1F9F9}": "obj_mop",   // 🧹
        "\u{1F3B5}": "obj_musical_note",   // 🎵
        "\u{1F3B6}": "obj_musical_notes",   // 🎶
        "\u{1F446}": "obj_pointing_hand",   // 👆
        "\u{1F478}": "obj_queen",   // 👸
        "\u{1F331}": "obj_seedling",   // 🌱
        "\u{1F6BF}": "obj_shower",
        // the balloon's puff trail only (balloonPuff below); a plain 💨 stays unmapped for the approved welcome screen
        "\u{1F4A8}\u{200D}": "obj_puff",
        // the games' poop only (poo below); a plain 💩 stays unmapped for the approved welcome screen
        "\u{1F4A9}\u{200D}": "obj_poop",   // 🚿
        "\u{1F4A4}": "obj_sleeping_symbol",   // 💤
        "\u{1F337}": "obj_tulip",   // 🌷
        "\u{1F33E}": "obj_wheat",   // 🌾
        "\u{1FA80}": "obj_yo_yo",   // 🪀
    ]

    /// Approved file name for an emoji (variation selector ignored), or nil.
    /// 💨 as drawn by the balloon game: shows the approved puff art (falls back to the 💨 glyph) without touching the
    /// welcome screen, which draws a plain 💨.
    static let balloonPuff = "\u{1F4A8}\u{200D}"

    /// 💩 as drawn by the games and the procedural engine: shows the approved plain poop art (falls back to the drawn
    /// poop) while the welcome screen keeps its plain 💩.
    static let poo = "\u{1F4A9}\u{200D}"

    static func name(for emoji: String) -> String? { table[emoji.replacingOccurrences(of: "\u{FE0F}", with: "")] }

    private static var images: [String: UIImage] = [:]
    private static var absent: Set<String> = []

    static func image(for emoji: String) -> UIImage? {
        guard let n = name(for: emoji), !absent.contains(n) else { return nil }
        if let i = images[n] { return i }
        guard let i = ArtLoader.image(n) else { absent.insert(n); return nil }
        images[n] = i
        return i
    }

    /// Draws the approved picture centred on the context origin, fitted into a size × size square. False when unmapped.
    static func draw(_ emoji: String, in ctx: GraphicsContext, size: CGFloat) -> Bool {
        guard let img = image(for: emoji), img.size.width > 0, img.size.height > 0 else { return false }
        let k = size / max(img.size.width, img.size.height)
        let w = img.size.width * k, h = img.size.height * k
        ctx.draw(Image(uiImage: img), in: CGRect(x: -w / 2, y: -h / 2, width: w, height: h))
        return true
    }
}
