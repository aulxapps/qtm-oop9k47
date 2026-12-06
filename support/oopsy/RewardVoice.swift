import Foundation

/// Candidate: keep one instance per active learning session.
/// The game supplies a truthful, grammatical achievement (e.g. "matched the blue circle").
/// Never derives achievements from guesses or sends a nickname to any service.
struct OopsyRewardVoice {
    private var recent: [String] = []
    private let limit = 24
    private var recentOpenings: [String] = []
    private let openings = [
        "Wow!", "Wonderful!", "Brilliant!", "Hooray!", "Look at that!",
        "Amazing work!", "Lovely!", "Fantastic!", "Well done!", "You did it!",
        "Beautiful work!", "What a clever try!", "Super!", "That's it!",
        "What a great job!", "Woohoo!", "You figured it out!", "Sweet!"
    ]
    private let closings = [
        "You worked it out.", "You kept trying.", "That was lovely.",
        "Look what you learned.", "You made that happen.", "You can feel proud.",
        "Look at your wonderful work.", "You found the answer.", "Nice work today.",
        "Let's enjoy your success!"
    ]
    private let retries = [
        "Let's try another way.", "Take your time.", "You're learning.",
        "Let's look closely together.", "That's okay. Try once more.",
        "Here is a little hint.", "We can try again when you're ready.",
        "Let's have another look."
    ]

    mutating func success(achievement: String, nickname: String? = nil,
                          useName: Bool = false) -> String {
        let action = achievement.trimmingCharacters(in: .whitespacesAndNewlines)
        let name = nickname?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        let context = action.isEmpty ? "" : " You \(action)."
        let fresh = openings.filter { !recentOpenings.contains($0) }
        let opening = (fresh.isEmpty ? openings : fresh).randomElement() ?? "Well done!"
        recentOpenings.append(opening)
        if recentOpenings.count > 6 { recentOpenings.removeFirst() }
        let greeting = useName && !name.isEmpty
            ? "\(opening.trimmingCharacters(in: CharacterSet(charactersIn: "!.?"))), \(String(name.prefix(32)))!"
            : opening
        let choices = closings.map { "\(greeting)\(context) \($0)" }
        return choose(choices)
    }

    mutating func retry(hint: String? = nil) -> String {
        let clean = hint?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        return choose(retries.map { clean.isEmpty ? $0 : "\($0) \(clean)" })
    }

    private mutating func choose(_ choices: [String]) -> String {
        let available = choices.filter { !recent.contains($0) }
        let result = (available.isEmpty ? choices : available).randomElement() ?? "Well done!"
        recent.append(result)
        if recent.count > limit { recent.removeFirst(recent.count - limit) }
        return result
    }
}
