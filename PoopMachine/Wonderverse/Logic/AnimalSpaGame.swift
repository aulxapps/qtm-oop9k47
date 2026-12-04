import Foundation

/// Animal Spa (`animalSpa`): the plans for the shared StepsGame. Wash, dry and pamper a puppy, a kitten and a bunny.
enum AnimalSpaGame {
    static let standIns: [String: String] = ["towel": "🧺", "brush": "🪥", "bow": "🎀", "soap": "🧼", "sponge": "🧽"]
    static let plans: [[MakeStep]] = [
        [.tap("wash", 3), .carry("dryoff", ["towel", "brush"]), .tap("dry", 2), .carry("pretty", ["bow"])],
        [.carry("lather", ["soap", "sponge"]), .tap("rinse", 3), .carry("wrap", ["towel"]), .tap("comb", 2)],
        [.carry("bath", ["soap", "sponge", "towel"]), .tap("fluff", 3), .carry("finish", ["bow", "brush"])],
    ]
    static let lines: [String: String] = [
        "wash": "Puppy is muddy! Press the shower to wash.",
        "dryoff": "Bring the towel and the brush.",
        "dry": "Press the dryer. Whoosh!",
        "pretty": "A bow for puppy!",
        "lather": "Kitten wants a bath. Bring the soap and the sponge.",
        "rinse": "Press the shower to rinse.",
        "wrap": "Wrap kitten in the towel.",
        "comb": "Press to comb the fur.",
        "bath": "Bunny is next! Bring the soap, the sponge and the towel.",
        "fluff": "Press the dryer to fluff bunny up.",
        "finish": "A bow and a brush to finish.",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["wash": "shower", "rinse": "shower", "dry": "dryer", "fluff": "dryer", "comb": "comb"]
    static let toolStandIns: [String: String] = ["shower": "🚿", "dryer": "💨", "comb": "🪮"]
}
