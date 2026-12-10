import CoreGraphics
import Foundation

/// My First 500 Words (`first500Words`): the word list and rules, free of SpriteKit/UIKit so they are unit-tested.
///
/// Loop: pick a picture group on the shelf → four big things appear → tap one to hear its name (Australian English)
/// → drag it into the basket → when the basket holds all four, the next four arrive → after five pages the group
/// gets its star and the shelf comes back. No timer, no score, no wrong answers; the arrow skips ahead at any time.
/// Every word heard is remembered on the device (offline), so the shelf shows how much of each group is done.
enum WordBook {
    struct Word: Equatable { let word: String; let art: String }
    struct Category { let id: String; let title: String; let icon: String; let words: [Word] }

    static let pageSize = 4
    static let categories: [Category] = table.map { row in
        Category(id: row.id, title: row.title, icon: row.icon, words: row.words.split(separator: ",").map { item -> Word in
            let parts = item.trimmingCharacters(in: .whitespaces).components(separatedBy: "=")
            return Word(word: parts[0], art: parts.count > 1 ? parts[1] : row.icon)     // stand-in picture (development only)
        })
    }
    static var totalWords: Int { categories.reduce(0) { $0 + $1.words.count } }

    /// Phase 3 accuracy: words the device voice may say wrongly, spoken from Australian-English IPA until a recording
    /// exists ("lead" is a dog's lead, not the metal; native animal names with their Australian stress).
    static let pronunciation: [String: String] = [
        "lead": "liːd", "galah": "ɡəˈlɑː", "echidna": "əˈkɪdnə", "quokka": "ˈkwɔkə", "goanna": "ɡəʉˈænə",
    ]

    /// Bundle art name for a word: the same rule as every other room object ("obj_ice_cream").
    static func slug(_ word: String) -> String {
        "obj_" + word.lowercased().replacingOccurrences(of: " ", with: "_").replacingOccurrences(of: "'", with: "").replacingOccurrences(of: "-", with: "")
    }

    static func pageCount(category c: Int) -> Int { (categories[c].words.count + pageSize - 1) / pageSize }
    static func page(category c: Int, page p: Int) -> [Word] {
        let w = categories[c].words, start = p * pageSize
        guard start >= 0, start < w.count else { return [] }
        return Array(w[start..<min(w.count, start + pageSize)])
    }

    enum Step: Equatable { case page(Int), groupDone }
    /// What follows page `p` of a group.
    static func next(category c: Int, after p: Int) -> Step { p + 1 < pageCount(category: c) ? .page(p + 1) : .groupDone }
    /// The basket is full when it holds every word of the page (order does not matter).
    static func pageComplete(category c: Int, page p: Int, inBasket: [String]) -> Bool {
        let need = Set(page(category: c, page: p).map(\.word))
        return !need.isEmpty && need.isSubset(of: Set(inBasket))
    }

    // 25 groups × 20 words = 500. Australian English. "word=stand-in"; a word without one borrows the group icon.
    private static let table: [(id: String, title: String, icon: String, words: String)] = [
        ("farm", "On the Farm", "🐄", "cow=🐄, pig=🐖, sheep=🐑, horse=🐎, goat=🐐, hen=🐔, rooster=🐓, duck=🦆, goose, turkey=🦃, donkey, lamb, calf=🐮, chick=🐥, puppy=🐶, kitten=🐱, tractor=🚜, barn, hay=🌾, scarecrow"),
        ("wild", "Wild Animals", "🦁", "lion=🦁, tiger=🐯, elephant=🐘, giraffe=🦒, zebra=🦓, monkey=🐒, gorilla=🦍, hippo=🦛, rhino=🦏, bear=🐻, panda=🐼, wolf=🐺, fox=🦊, deer=🦌, camel=🐫, leopard=🐆, sloth=🦥, squirrel=🐿️, hedgehog=🦔, bat=🦇"),
        ("aussie", "Aussie Animals", "🦘", "kangaroo=🦘, koala=🐨, wombat, platypus, echidna, emu, kookaburra, cockatoo, crocodile=🐊, dingo, possum, wallaby, quokka, bilby, galah, lyrebird, magpie, pelican, goanna, lizard=🦎"),
        ("sea", "In the Sea", "🐠", "fish=🐟, shark=🦈, whale=🐋, dolphin=🐬, octopus=🐙, crab=🦀, lobster=🦞, prawn=🦐, jellyfish, seahorse, starfish, turtle=🐢, seal=🦭, penguin=🐧, squid=🦑, shell=🐚, coral, stingray, clownfish=🐠, oyster=🦪"),
        ("bugs", "Birds and Bugs", "🦋", "bird=🐦, owl=🦉, eagle=🦅, parrot=🦜, swan=🦢, flamingo=🦩, peacock=🦚, butterfly=🦋, bee=🐝, ladybird=🐞, ant=🐜, spider=🕷️, snail=🐌, worm, caterpillar=🐛, grasshopper=🦗, dragonfly, beetle, frog=🐸, mouse=🐭"),
        ("pets", "Pets", "🐶", "dog=🐕, cat=🐈, rabbit=🐇, guinea pig, hamster=🐹, goldfish, budgie, pony, tortoise, kennel, lead, collar, food bowl, fish tank, bird cage, hutch, bone=🦴, paw=🐾, tail, whiskers"),
        ("fruit", "Fruit", "🍎", "apple=🍎, banana=🍌, orange=🍊, pear=🍐, grapes=🍇, strawberry=🍓, watermelon=🍉, pineapple=🍍, mango=🥭, cherry=🍒, peach=🍑, lemon=🍋, kiwi fruit=🥝, blueberry=🫐, coconut=🥥, plum, apricot, passionfruit, rockmelon=🍈, lime"),
        ("veg", "Vegetables", "🥕", "carrot=🥕, potato=🥔, tomato=🍅, corn=🌽, peas, broccoli=🥦, pumpkin=🎃, cucumber=🥒, capsicum=🫑, onion=🧅, mushroom=🍄, lettuce=🥬, zucchini, eggplant=🍆, beetroot, celery, spinach, garlic=🧄, sweet potato=🍠, avocado=🥑"),
        ("food", "Yummy Food", "🍞", "bread=🍞, cheese=🧀, egg=🥚, milk=🥛, butter=🧈, pasta=🍝, rice=🍚, soup=🍲, sandwich=🥪, pizza=🍕, pancake=🥞, yoghurt, cake=🍰, biscuit=🍪, ice cream=🍦, honey=🍯, cereal=🥣, sausage, pie=🥧, juice=🧃"),
        ("clothes", "Clothes", "👕", "shirt=👕, shorts=🩳, dress=👗, skirt, jumper, jacket=🧥, raincoat, hat=👒, beanie, scarf=🧣, gloves=🧤, socks=🧦, shoes=👟, gumboots, sandals=👡, thongs=🩴, pyjamas, bathers=🩱, nappy, backpack=🎒"),
        ("body", "My Body", "👋", "head, hair, eyes=👀, ears=👂, nose=👃, mouth=👄, teeth=🦷, tongue=👅, chin, neck, shoulders, arm=💪, hand=✋, fingers, tummy, back, leg=🦵, knee, foot=🦶, toes"),
        ("people", "My People", "👪", "mum, dad, baby=👶, sister, brother, grandma=👵, grandpa=👴, aunty, uncle, cousin, friend, teacher, doctor, nurse, firefighter, farmer, chef, builder, pilot, vet"),
        ("home", "At Home", "🏠", "house=🏠, door=🚪, window=🪟, roof, stairs, table, chair=🪑, couch=🛋️, lamp, clock=🕐, rug, bookshelf, television=📺, phone=📱, key=🔑, bin, broom=🧹, vacuum, fan, heater"),
        ("kitchen", "In the Kitchen", "🍽️", "cup=🥤, plate=🍽️, bowl=🥣, spoon=🥄, fork=🍴, tongs, bottle=🍼, jug, pot, pan=🍳, kettle, toaster, fridge, oven, sink, tap=🚰, lunchbox=🍱, tea towel, apron, whisk"),
        ("bath", "Bath and Bed", "🛁", "bed=🛏️, pillow, blanket, cot, teddy=🧸, night light, book=📖, bath=🛁, towel, soap=🧼, shampoo, toothbrush=🪥, toothpaste, comb, hairbrush, mirror=🪞, potty, toilet=🚽, sponge=🧽, rubber duck"),
        ("toys", "Toys", "🪀", "ball=⚽, blocks=🧱, doll=🪆, puzzle=🧩, kite=🪁, balloon=🎈, drum=🥁, yo-yo=🪀, robot=🤖, dinosaur=🦕, toy car, train set, skipping rope, bucket=🪣, spade, bubbles=🫧, crayon=🖍️, paint=🎨, playdough, swing"),
        ("vehicles", "Things That Go", "🚗", "car=🚗, bus=🚌, truck=🚚, van=🚐, ute=🛻, train=🚆, tram=🚋, bike=🚲, scooter=🛴, motorbike=🏍️, boat=⛵, ship=🚢, ferry=⛴️, aeroplane=✈️, helicopter=🚁, rocket=🚀, fire engine=🚒, ambulance=🚑, digger, tow truck"),
        ("outside", "Outside", "🌳", "tree=🌳, flower=🌸, grass, leaf=🍃, stick, rock=🪨, sand, mud, puddle, river, lake, beach=🏖️, wave=🌊, mountain=⛰️, hill, cave, forest=🌲, log=🪵, seed, gum tree"),
        ("sky", "Sky and Weather", "☀️", "sun=☀️, moon=🌙, star=⭐, cloud=☁️, rain=🌧️, rainbow=🌈, wind=💨, snow=❄️, storm, lightning=⚡, fog, sky, sunrise=🌅, sunset=🌇, umbrella=☂️, snowman=⛄, shadow, frost, hail, planet=🪐"),
        ("garden", "In the Garden", "🌻", "sunflower=🌻, rose=🌹, daisy=🌼, wattle, watering can, hose, wheelbarrow, rake, shovel, flowerpot=🪴, fence, gate, nest=🪺, birdbath, garden gnome, letterbox=📫, shed, lawnmower, compost bin, vegetable patch"),
        ("shapes", "Shapes", "🔷", "circle=⚪, square=🟨, triangle=🔺, rectangle, oval, heart=💜, diamond=🔷, crescent, cross, arrow, hexagon, pentagon, cube, cone, sphere, cylinder, pyramid, spiral=🌀, zigzag, dot"),
        ("places", "Places We Go", "🏫", "park, playground=🛝, shop=🏪, supermarket=🛒, library, school=🏫, kindy, hospital=🏥, zoo, farm, pool, cafe, bakery, post office=🏤, train station=🚉, airport, museum, cinema, bridge=🌉, lighthouse"),
        ("music", "Music", "🎵", "guitar=🎸, piano=🎹, violin=🎻, trumpet=🎺, flute, xylophone, tambourine, maracas, bell=🔔, whistle, harmonica, ukulele, cymbals, harp, saxophone=🎷, recorder, castanets, microphone=🎤, radio=📻, music box"),
        ("party", "Party Time", "🎉", "present=🎁, candle=🕯️, party hat, streamer, lolly=🍭, cupcake=🧁, donut=🍩, popcorn=🍿, jelly, lamington, fairy bread, sprinkles, ribbon=🎀, card, bunting, confetti=🎊, wand=🪄, crown=👑, mask, lantern=🏮"),
        ("build", "Fix and Build", "🔨", "hammer=🔨, spanner=🔧, screwdriver=🪛, saw=🪚, nail, screw=🔩, ladder=🪜, paintbrush=🖌️, tape measure, hard hat, toolbox=🧰, brick, plank, wheel=🛞, rope, torch=🔦, magnet=🧲, glue, scissors=✂️, crane=🏗️"),
    ]
}

/// Which words this child has heard. Saved on the device only (UserDefaults): no account, no network.
struct WordProgress: Equatable {
    static let key = "first500Words.heard"
    private(set) var heard: Set<String> = []

    /// Returns true the first time a word is heard.
    @discardableResult mutating func hear(_ word: String) -> Bool { heard.insert(word).inserted }
    func count(category c: Int) -> Int { WordBook.categories[c].words.filter { heard.contains($0.word) }.count }
    func fraction(category c: Int) -> CGFloat { CGFloat(count(category: c)) / CGFloat(max(1, WordBook.categories[c].words.count)) }
    func isComplete(category c: Int) -> Bool { count(category: c) == WordBook.categories[c].words.count }
    var total: Int { heard.count }

    static func load(from d: UserDefaults = .standard) -> WordProgress {
        var p = WordProgress()
        let known = Set(WordBook.categories.flatMap { $0.words.map(\.word) })
        p.heard = Set(d.stringArray(forKey: key) ?? []).intersection(known)       // ignore anything stale
        return p
    }
    func save(to d: UserDefaults = .standard) { d.set(heard.sorted(), forKey: Self.key) }
}

/// Screen layout from the window size and safe-area insets only (origin at the window centre, y up).
struct WordBookLayout {
    struct Insets { var top: CGFloat, bottom: CGFloat, left: CGFloat, right: CGFloat }
    static let buttonRadius: CGFloat = 36, buttonHit: CGFloat = 44

    var backButton = CGRect.zero
    var counter = CGPoint.zero                  // "star 37 / 500", in the free space right of the back button
    var counterScale: CGFloat = 1
    // shelf
    var cols = 5, rows = 5
    var cell: CGFloat = 80                      // grid pitch; the tile drawn is 88% of it
    var tiles: [CGPoint] = []
    // page
    var shelfButton = CGPoint.zero              // back to the shelf (top right)
    var nextButton = CGPoint.zero               // skip to the next four (bottom right)
    var dots = CGPoint.zero
    var basket = CGRect.zero
    var spawn: [CGPoint] = []
    var objectSize: CGFloat = 100

    static func compute(width W: CGFloat, height H: CGFloat, insets ins: Insets, categories n: Int) -> WordBookLayout {
        var L = WordBookLayout()
        let safe = CGRect(x: -W / 2 + ins.left, y: -H / 2 + ins.bottom, width: W - ins.left - ins.right, height: H - ins.top - ins.bottom)
        L.backButton = CGRect(x: safe.minX + 14, y: safe.maxY - 10 - 72, width: 72, height: 72)
        let bandY = L.backButton.midY                                    // header band shared with the back button
        L.shelfButton = CGPoint(x: safe.maxX - 14 - buttonRadius, y: bandY)
        let freeL = L.backButton.maxX + 10, freeR = L.shelfButton.x - buttonRadius - 10
        L.counter = CGPoint(x: (freeL + freeR) / 2, y: bandY)
        L.counterScale = min(1, (freeR - freeL) / 150)
        L.dots = L.counter

        // shelf grid: the pitch that gives the biggest tiles in the space below the header
        let grid = CGRect(x: safe.minX + 10, y: safe.minY + 10, width: safe.width - 20, height: safe.height - 10 - 92)
        var best: (cols: Int, cell: CGFloat) = (5, 0)
        for c in 3...13 {
            let r = (n + c - 1) / c
            let s = min(grid.width / CGFloat(c), grid.height / CGFloat(r), 150)
            if s > best.cell + 0.01 { best = (c, s) }
        }
        L.cols = best.cols; L.rows = (n + best.cols - 1) / best.cols; L.cell = best.cell
        let gw = CGFloat(L.cols) * L.cell, gh = CGFloat(L.rows) * L.cell
        let ox = grid.midX - gw / 2, oy = grid.maxY - (grid.height - gh) / 2
        L.tiles = (0..<n).map { i in CGPoint(x: ox + (CGFloat(i % L.cols) + 0.5) * L.cell, y: oy - (CGFloat(i / L.cols) + 0.5) * L.cell) }

        // page: basket at the bottom centre, next arrow bottom right, four things above
        let bw = min(safe.width * 0.46, 240, safe.height * 0.42), bh = bw * 0.5
        L.basket = CGRect(x: safe.midX - bw / 2, y: safe.minY + 14, width: bw, height: bh)
        L.nextButton = CGPoint(x: safe.maxX - 14 - buttonRadius, y: safe.minY + 14 + buttonRadius)
        let top = L.backButton.minY - 10, bottom = L.basket.maxY + 14
        let area = CGRect(x: safe.minX + 10, y: bottom, width: safe.width - 20, height: max(40, top - bottom))
        let wide = area.width > area.height * 1.6
        let c = wide ? 4 : 2, r = wide ? 1 : 2
        L.objectSize = min(min(W, H) * 0.26, area.width / CGFloat(c) * 0.86, area.height / CGFloat(r) * 0.86)
        L.spawn = (0..<4).map { k in
            CGPoint(x: area.minX + (CGFloat(k % c) + 0.5) * area.width / CGFloat(c), y: area.maxY - (CGFloat(k / c) + 0.5) * area.height / CGFloat(r))
        }
        return L
    }

    func tileIndex(at p: CGPoint) -> Int? {
        guard let i = tiles.indices.min(by: { hypot(tiles[$0].x - p.x, tiles[$0].y - p.y) < hypot(tiles[$1].x - p.x, tiles[$1].y - p.y) }) else { return nil }
        return max(abs(tiles[i].x - p.x), abs(tiles[i].y - p.y)) <= cell / 2 ? i : nil
    }
}
