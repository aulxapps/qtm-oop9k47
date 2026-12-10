import Foundation

/// Feelings Village (`feelingsVillage`): the table of rounds for the shared QuizGame. Something happens to a villager: how do they feel?
enum FeelingsVillageGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`feelings_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["happy": "😊", "sad": "😢", "sleepy": "😴", "surprised": "😮", "gift": "🎁", "broken": "🧸", "bedtime": "🛏️", "jackbox": "🎉", "hug": "🤗", "birthday": "🎂", "rainpicnic": "🌧️", "yawn": "🥱", "balloon": "🎈", "lost": "🔍"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "gift": "Bunny got a present. How does bunny feel?",
        "broken": "Bear's toy broke. How does bear feel?",
        "bedtime": "It is bedtime for kitten. How does kitten feel?",
        "jackbox": "Pop! A surprise jumped out. How does puppy feel?",
        "hug": "Duck gets a big hug. How does duck feel?",
        "birthday": "It is mouse's birthday! How does mouse feel?",
        "rainpicnic": "Rain fell on the picnic. How does fox feel?",
        "yawn": "Owl is yawning. How does owl feel?",
        "balloon": "The balloon went pop! How does frog feel?",
        "lost": "Bunny cannot find teddy. How does bunny feel?",
    ]
    static let names: [String: String] = [:]
    static let answers: [String: String] = [
        "gift": "happy",
        "broken": "sad",
        "bedtime": "sleepy",
        "jackbox": "surprised",
        "hug": "happy",
        "birthday": "happy",
        "rainpicnic": "sad",
        "yawn": "sleepy",
        "balloon": "surprised",
        "lost": "sad",
    ]
    static let rounds: [QuizRound] = [
        .init("gift", ["happy", "sad", "sleepy"], 0),
        .init("broken", ["surprised", "sad", "happy"], 1),
        .init("bedtime", ["happy", "surprised", "sleepy"], 2),
        .init("jackbox", ["surprised", "sleepy", "sad"], 0),
        .init("hug", ["sad", "happy", "sleepy"], 1),
        .init("birthday", ["sleepy", "happy", "sad"], 1),
        .init("rainpicnic", ["sad", "happy", "surprised"], 0),
        .init("yawn", ["surprised", "happy", "sleepy"], 2),
        .init("balloon", ["sleepy", "surprised", "happy"], 1),
        .init("lost", ["sad", "sleepy", "happy"], 0),
    ]
}

extension FeelingsVillageGame {
    /// What happens in the phase 1 world once the child names the feeling: a comfort for the hard feelings (a hug and
    /// hearts for sad), joy for the happy ones (stars), a soft sleepy glow and drifting Zzz for sleepy.
    static let response: [String: String] = ["happy": "stars", "surprised": "stars", "sad": "hearts", "sleepy": "sun"]
    /// Feelings that get a comforting hug.
    static let comforted: Set<String> = ["sad"]
}
