import Foundation

/// Oopsy's shared win / try-again voice (owner, 6 Dec 2026 16:33): full, expressive sentences with stable keys, so each
/// can be a real recording (VoiceLibrary, exact words) and is otherwise said by the device voice, offline.
///
/// Bounded and honest by construction:
/// - each list is spoken only from the kit event it belongs to (a right answer, a finished step, a finished trip,
///   something made, a wrong choice), so a celebration can never follow a wrong answer;
/// - lines never repeat within the last few uses, and right answers only get an extra cheer every second time;
/// - retries are kind and a little silly, never "wrong", never shaming, and nothing is lost;
/// - the kits play the game's own line and the cheer as one ordered sequence (Phonics.play), so voices never overlap;
/// - nicknames are never recorded: a turn with the child's name uses the device voice (PraiseBank.named).
enum FeedbackVoice {
    typealias Line = (key: String, text: String)

    static let correct: [Line] = [
        ("feedback.correct.0", "You did it! That was brilliant!"),
        ("feedback.correct.1", "Yes! You're a super clever learner!"),
        ("feedback.correct.2", "Woohoo! You got it right!"),
        ("feedback.correct.3", "Wow, you really know your stuff!"),
        ("feedback.correct.4", "That's it! Give yourself a big clap!"),
        ("feedback.correct.5", "Spot on! What a clever cookie!"),
        ("feedback.correct.6", "Amazing! You found the right one!"),
        ("feedback.correct.7", "Hooray! You're getting so good at this!"),
        ("feedback.correct.8", "Yes, yes, yes! That's the one!"),
        ("feedback.correct.9", "Brilliant thinking! I'm so proud of you!"),
    ]
    static let retry: [Line] = [
        ("feedback.retry.0", "Oopsy daisy! Let's try another one!"),
        ("feedback.retry.1", "Hmm, not that one. Have another look!"),
        ("feedback.retry.2", "Ooh, so close! Try again!"),
        ("feedback.retry.3", "That's a tricky one! Have another go!"),
        ("feedback.retry.4", "That one's hiding! Let's look again!"),
        ("feedback.retry.5", "No worries! Try a different one!"),
    ]
    static let stepDone: [Line] = [
        ("feedback.step.0", "Great work! On to the next bit!"),
        ("feedback.step.1", "Ta-da! That part's done!"),
        ("feedback.step.2", "Nice one! Let's keep going!"),
        ("feedback.step.3", "You did that part all by yourself!"),
    ]
    static let trip: [Line] = [
        ("feedback.trip.0", "You finished the whole round! Hip hip hooray!"),
        ("feedback.trip.1", "That was amazing! You got through them all!"),
        ("feedback.trip.2", "What a superstar! Let's do some more!"),
        ("feedback.trip.3", "Woohoo! You did it!"),                        // the same words as mascot.celebrate.1: one recording serves both
    ]
    static let made: [Line] = [
        ("feedback.made.0", "Look what you made! It's wonderful!"),
        ("feedback.made.1", "Ta-da! You made it all by yourself!"),
        ("feedback.made.2", "Wow! You made something really special!"),
        ("feedback.made.3", "Hooray! All finished. What a clever maker!"),
    ]
    static var all: [Line] { correct + retry + stepDone + trip + made }

    /// Remembers recent lines per app run (nothing stored about the child).
    final class Recent {
        private(set) var lines: [String] = []
        var spoken = 0
        func add(_ s: String) { lines.append(s); if lines.count > 4 { lines.removeFirst() }; spoken += 1 }
        func contains(_ s: String) -> Bool { lines.contains(s) }
    }
    static let recent = Recent()

    /// A line from `list` that was not used recently.
    static func pick(_ list: [Line], recent r: Recent = recent, pick: (Int) -> Int = { Int.random(in: 0..<$0) }) -> String {
        let fresh = list.filter { !r.contains($0.text) }
        let pool = fresh.isEmpty ? list : fresh
        let t = pool[pick(pool.count)].text
        r.add(t)
        return t
    }

    /// For the original learning games (their own engine): the game's own success line, and on every second success
    /// (always when everything is finished) Oopsy's cheer after it, as one ordered sequence. Chatter is held off and
    /// any silly voice stopped first, so nothing overlaps. Voice off: just the game's line, as before.
    private(set) static var legacyWins = 0
    static func legacyWin(_ line: String, finished: Bool = false) {
        legacyWins += 1
        guard AppSettings.voiceEnabled, finished || legacyWins % 2 == 0 else { FunnyVoice.shared.teach(line); return }
        let cheer = finished ? pick(trip) : correctLine(name: ChildName.forRemarks())
        FunnyVoice.shared.stop()
        FunnyVoice.shared.holdChatter(1.5 + Double(line.count + cheer.count) * 0.07)
        Phonics.shared.play([.line(line), .line(cheer)])
    }

    /// The extra cheer after a right answer; every third one uses the child's nickname (device voice only).
    static func correctLine(name: String?, recent r: Recent = recent, pick: (Int) -> Int = { Int.random(in: 0..<$0) }) -> String {
        if let n = name, !n.isEmpty, r.spoken % 3 == 2 {
            let t = PraiseBank.named.map { $0.replacingOccurrences(of: "%N", with: n) }[pick(PraiseBank.named.count)]
            r.add(t); return t
        }
        return Self.pick(correct, recent: r, pick: pick)
    }
}
