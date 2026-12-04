import Foundation

/// Rules of the Magical Alphabet Village loop, kept free of SpriteKit/UIKit so they can be unit-tested.
///
/// Two modes, both optional and never blocking:
/// • EXPLORE (default): open any door, play with anything; tapping an object says its name.
/// • SOUNDS: tapping an object teaches its letter sound in Australian English — but only when the word really
///   starts with that sound ("æ, æ, apple"). Words whose first sound differs ("aeroplane", "giraffe", "owl")
///   get the letter NAME instead ("A … aeroplane"), so a child never hears a wrong sound. X uses its true /ks/
///   sound at the END of words ("fox … ks").
enum AlphabetLoop {
    enum Mode: Equatable { case explore, sounds }

    enum Part: Equatable {
        case word(String)
        case sound(Character)          // the letter's main sound (Phonics.ipa)
        case letterName(Character)
    }

    /// Main sound of each letter, without length marks, as in Phonics.ipa.
    static func mainSound(_ letter: Character) -> String? {
        Phonics.ipa[Character(letter.lowercased())]?.replacingOccurrences(of: "ː", with: "")
    }

    /// First sound (IPA, Australian English) of every word whose onset is NOT simply its letter's main sound.
    /// Everything not listed starts with its letter's main sound.
    static let onsetExceptions: [String: String] = [
        "aeroplane": "eə", "eagle": "iː", "giraffe": "dʒ", "ice cream": "ɑe", "owl": "æɔ",
        "unicorn": "j", "UFO": "j",
    ]
    /// Letters taught by the sound at the end of the word.
    static let finalSoundLetters: Set<Character> = ["x"]

    static func onset(of word: String, in letter: Character) -> String? {
        if let e = onsetExceptions[word] { return e }
        return mainSound(letter)
    }

    static func startsWithLetterSound(_ word: String, letter: Character) -> Bool {
        guard let main = mainSound(letter), let o = onset(of: word, in: letter) else { return false }
        return o == main
    }

    /// What the voice says when a child taps an object.
    static func speech(for word: String, letter: Character, mode: Mode) -> [Part] {
        guard mode == .sounds else { return [.word(word)] }
        let l = Character(letter.lowercased())
        if finalSoundLetters.contains(l) { return [.word(word), .sound(l)] }
        if startsWithLetterSound(word, letter: l) { return [.sound(l), .sound(l), .word(word)] }
        return [.letterName(l), .word(word)]
    }

    /// What the voice says when a room opens. The first visit names everything in the room; return visits stay
    /// short (just the letter) so repeat play isn't a lecture.
    static func roomGreeting(letter: Character, words: [String], mode: Mode, firstVisit: Bool = true) -> [Part] {
        let l = Character(letter.lowercased())
        let intro: [Part] = mode == .sounds ? [.letterName(l), .sound(l)] : [.letterName(l)]
        return firstVisit ? intro + words.map { .word($0) } : intro
    }

    /// Toddlers tap the same thing again and again: the reaction always plays, but the same object only
    /// speaks again after a short rest, so speech never stutters ("æ-æ-æ…").
    static let repeatSpeechInterval: TimeInterval = 1.5
    static func shouldSpeak(now: TimeInterval, lastSpoken: TimeInterval?) -> Bool {
        guard let last = lastSpoken else { return true }
        return now - last >= repeatSpeechInterval
    }

    // MARK: Object-specific reactions

    enum Motion: Equatable { case hop, wiggle, spin, flip, stretch, shake, snap, none }

    struct Reaction: Equatable {
        var voice: String?             // AnimalVoice case name, e.g. "moo"
        var motion: Motion
        var line: String?              // a short, playful spoken line (Explore and Sounds)
    }

    /// Every object in the village has its own response. Unknown words fall back to a gentle wiggle.
    static let reactions: [String: Reaction] = [
        "apple": .init(voice: nil, motion: .wiggle, line: "Crunchy!"),
        "aeroplane": .init(voice: nil, motion: .flip, line: "Zoom!"),
        "ant": .init(voice: "buzz", motion: .hop, line: nil),
        "alligator": .init(voice: nil, motion: .snap, line: "Snap snap!"),
        "banana": .init(voice: nil, motion: .wiggle, line: nil),
        "bear": .init(voice: "roar", motion: .stretch, line: "Big bear hug!"),
        "ball": .init(voice: nil, motion: .spin, line: "Bounce!"),
        "butterfly": .init(voice: nil, motion: .flip, line: "Flutter!"),
        "cake": .init(voice: nil, motion: .wiggle, line: "Yummy cake!"),
        "cow": .init(voice: "moo", motion: .shake, line: nil),
        "cat": .init(voice: "meow", motion: .stretch, line: nil),
        "car": .init(voice: "honk", motion: .shake, line: "Beep beep!"),
        "donut": .init(voice: nil, motion: .spin, line: nil),
        "dog": .init(voice: "woof", motion: .hop, line: nil),
        "duck": .init(voice: "quack", motion: .wiggle, line: nil),
        "drum": .init(voice: nil, motion: .shake, line: nil),
        "elephant": .init(voice: "trumpet", motion: .stretch, line: nil),
        "egg": .init(voice: nil, motion: .shake, line: "Tap tap… crack!"),
        "eagle": .init(voice: "tweet", motion: .flip, line: nil),
        "frog": .init(voice: "ribbit", motion: .hop, line: nil),
        "fish": .init(voice: "bloop", motion: .wiggle, line: nil),
        "flower": .init(voice: nil, motion: .spin, line: "Sniff… lovely!"),
        "fox": .init(voice: nil, motion: .hop, line: nil),
        "grapes": .init(voice: nil, motion: .wiggle, line: nil),
        "goat": .init(voice: "baa", motion: .hop, line: nil),
        "giraffe": .init(voice: nil, motion: .stretch, line: "So tall!"),
        "guitar": .init(voice: nil, motion: .shake, line: nil),
        "honey": .init(voice: "buzz", motion: .wiggle, line: nil),
        "hippo": .init(voice: nil, motion: .stretch, line: "Big yawn!"),
        "helicopter": .init(voice: nil, motion: .spin, line: nil),
        "horse": .init(voice: "neigh", motion: .hop, line: nil),
        "ice cream": .init(voice: nil, motion: .wiggle, line: "Brr, cold!"),
        "iguana": .init(voice: nil, motion: .stretch, line: nil),
        "insect": .init(voice: "buzz", motion: .hop, line: nil),
        "jellyfish": .init(voice: "bloop", motion: .wiggle, line: nil),
        "juice": .init(voice: nil, motion: .shake, line: "Slurp!"),
        "jeep": .init(voice: "honk", motion: .shake, line: nil),
        "kiwi fruit": .init(voice: nil, motion: .spin, line: nil),
        "koala": .init(voice: nil, motion: .stretch, line: "Sleepy koala!"),
        "kangaroo": .init(voice: nil, motion: .hop, line: "Boing boing!"),
        "kite": .init(voice: nil, motion: .flip, line: "Up, up!"),
        "lemon": .init(voice: nil, motion: .shake, line: "Sour!"),
        "lion": .init(voice: "roar", motion: .stretch, line: nil),
        "ladybird": .init(voice: nil, motion: .flip, line: nil),
        "leaf": .init(voice: nil, motion: .spin, line: nil),
        "mango": .init(voice: nil, motion: .wiggle, line: nil),
        "monkey": .init(voice: nil, motion: .flip, line: "Ooh ooh ah ah!"),
        "mouse": .init(voice: "squeak", motion: .hop, line: nil),
        "moon": .init(voice: nil, motion: .spin, line: "Goodnight moon!"),
        "nuts": .init(voice: nil, motion: .shake, line: nil),
        "nest": .init(voice: "tweet", motion: .wiggle, line: nil),
        "noodles": .init(voice: nil, motion: .wiggle, line: "Slurp!"),
        "orange": .init(voice: nil, motion: .spin, line: nil),
        "otter": .init(voice: nil, motion: .flip, line: "Splash!"),
        "octopus": .init(voice: "bloop", motion: .wiggle, line: nil),
        "owl": .init(voice: "tweet", motion: .shake, line: "Twit twoo!"),
        "pear": .init(voice: nil, motion: .wiggle, line: nil),
        "pig": .init(voice: "oink", motion: .wiggle, line: nil),
        "penguin": .init(voice: nil, motion: .wiggle, line: "Waddle waddle!"),
        "parrot": .init(voice: "tweet", motion: .flip, line: nil),
        "queen's crown": .init(voice: nil, motion: .spin, line: "Sparkly!"),
        "quail": .init(voice: "cluck", motion: .hop, line: nil),
        "rice ball": .init(voice: nil, motion: .spin, line: nil),
        "rabbit": .init(voice: nil, motion: .hop, line: "Hop hop!"),
        "rocket": .init(voice: nil, motion: .flip, line: "Blast off!"),
        "rainbow": .init(voice: nil, motion: .stretch, line: nil),
        "strawberry": .init(voice: nil, motion: .wiggle, line: nil),
        "snake": .init(voice: nil, motion: .wiggle, line: "Sssss!"),
        "snail": .init(voice: nil, motion: .stretch, line: "Slow and steady!"),
        "sun": .init(voice: nil, motion: .spin, line: "Sunny day!"),
        "tomato": .init(voice: nil, motion: .wiggle, line: nil),
        "turtle": .init(voice: nil, motion: .stretch, line: nil),
        "train": .init(voice: "honk", motion: .shake, line: "Choo choo!"),
        "teddy": .init(voice: nil, motion: .stretch, line: "Cuddle!"),
        "umbrella": .init(voice: nil, motion: .spin, line: nil),
        "unicorn": .init(voice: "neigh", motion: .hop, line: "Magic!"),
        "UFO": .init(voice: nil, motion: .spin, line: "Beep boop!"),
        "violin": .init(voice: nil, motion: .shake, line: nil),
        "van": .init(voice: "honk", motion: .shake, line: nil),
        "volcano": .init(voice: nil, motion: .shake, line: "Rumble!"),
        "watermelon": .init(voice: nil, motion: .wiggle, line: nil),
        "whale": .init(voice: "bloop", motion: .stretch, line: "Big splash!"),
        "worm": .init(voice: nil, motion: .wiggle, line: "Wiggle wiggle!"),
        "box": .init(voice: nil, motion: .shake, line: "What's inside?"),
        "T-rex": .init(voice: "roar", motion: .stretch, line: nil),
        "yoghurt": .init(voice: nil, motion: .wiggle, line: nil),
        "yak": .init(voice: "moo", motion: .shake, line: nil),
        "yo-yo": .init(voice: nil, motion: .spin, line: nil),
        "yacht": .init(voice: nil, motion: .wiggle, line: nil),
        "zucchini": .init(voice: nil, motion: .wiggle, line: nil),
        "zebra": .init(voice: "neigh", motion: .hop, line: nil),
    ]

    static func reaction(for word: String) -> Reaction {
        reactions[word] ?? .init(voice: nil, motion: .wiggle, line: nil)
    }
}
