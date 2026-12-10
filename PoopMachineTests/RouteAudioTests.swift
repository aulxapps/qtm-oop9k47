import XCTest
@testable import PoopMachine

/// Route-specific audio for every game: one invitation per route, rare reactions, no overlapping voices.
final class RouteAudioTests: XCTestCase {
    private var routeIDs: Set<String> {
        Set(GameCatalog.all.compactMap { e -> String? in if case .prototype = e.kind { return nil }; return e.id })
    }

    func testEveryRouteHasItsOwnInvitation() {
        XCTAssertEqual(routeIDs.count, 89)
        XCTAssertEqual(Set(RouteAudio.lines.keys), routeIDs, "every catalogue route, and only those, has route audio lines")
        let invites = RouteAudio.lines.values.map(\.invite)
        XCTAssertEqual(Set(invites).count, invites.count, "no two games share an invitation")
        for (id, l) in RouteAudio.lines {
            XCTAssertFalse(l.invite.isEmpty, id)
            XCTAssertLessThanOrEqual(l.invite.split(separator: " ").count, 10, "\(id): invitations stay short")
        }
    }

    func testInvitationNeverOverlapsAGamesOwnLine() {
        XCTAssertTrue(RouteAudio.shouldInvite(startsSinceEntry: 0, speaking: false, allowed: true, paused: false))
        XCTAssertFalse(RouteAudio.shouldInvite(startsSinceEntry: 1, speaking: false, allowed: true, paused: false), "the game already spoke")
        XCTAssertFalse(RouteAudio.shouldInvite(startsSinceEntry: 0, speaking: true, allowed: true, paused: false), "a voice is speaking")
        XCTAssertFalse(RouteAudio.shouldInvite(startsSinceEntry: 0, speaking: false, allowed: false, paused: false), "Voice or Sound off")
        XCTAssertFalse(RouteAudio.shouldInvite(startsSinceEntry: 0, speaking: false, allowed: true, paused: true), "paused or backgrounded")
    }

    func testReactionsAreRareAndNeverOverlap() {
        let ok = { (now: TimeInterval, last: TimeInterval, count: Int, lastSpeech: TimeInterval, speaking: Bool) in
            RouteAudio.shouldReact(now: now, lastReaction: last, count: count, lastSpeech: lastSpeech, speaking: speaking, allowed: true, paused: false)
        }
        XCTAssertTrue(ok(100, -1000, 0, 50, false))
        XCTAssertFalse(ok(100, 100 - RouteAudio.reactionGap + 1, 1, 50, false), "too soon after the last reaction")
        XCTAssertFalse(ok(100, -1000, RouteAudio.maxReactions, 50, false), "visit cap reached")
        XCTAssertFalse(ok(100, -1000, 0, 99, false), "another line just started")
        XCTAssertFalse(ok(100, -1000, 0, 50, true), "a voice is speaking")
        XCTAssertFalse(RouteAudio.shouldReact(now: 100, lastReaction: -1000, count: 0, lastSpeech: 50, speaking: false, allowed: false, paused: false))
        XCTAssertGreaterThanOrEqual(RouteAudio.reactionGap, 15)
        XCTAssertLessThanOrEqual(RouteAudio.maxReactions, 4)
    }

    func testReplayIsGuarded() {
        XCTAssertTrue(RouteAudio.shouldReplay(now: 10, lastReplay: 0, allowed: true, paused: false))
        XCTAssertFalse(RouteAudio.shouldReplay(now: 10, lastReplay: 9.5, allowed: true, paused: false))
        XCTAssertFalse(RouteAudio.shouldReplay(now: 10, lastReplay: 0, allowed: true, paused: true))
    }

    func testTheTenSoundOnlyGamesHaveReactions() {
        for id in ["bubblePop", "piano", "soundboard", "fingerPaint", "balloon", "jelly", "peekaboo", "shapeCatcher", "spinningWheel", "kaleidoscope"] {
            XCTAssertGreaterThanOrEqual(RouteAudio.lines[id]?.reactions.count ?? 0, 2, id)
        }
    }

    func testSignatureSoundsCoverEveryCase() {
        XCTAssertEqual(RouteSound.allCases.count, 28, "12 synthesised cues + 16 game-specific clips")
        XCTAssertEqual(RouteSound.none.rawValue, "none")
    }
}

extension RouteAudioTests {
    func testAGameLineThatStartsLateCutsTheRouteLine() {
        XCTAssertTrue(RouteAudio.handsOver(now: 10, ownLineUntil: 12, emitting: false), "the game's teaching wins")
        XCTAssertFalse(RouteAudio.handsOver(now: 10, ownLineUntil: 12, emitting: true), "RouteAudio's own start is not a hand-over")
        XCTAssertFalse(RouteAudio.handsOver(now: 13, ownLineUntil: 12, emitting: false), "nothing of ours is playing")
    }
}

// Lifecycle audit 2026-12-06: the name is no longer cut by enter(); a late onDisappear never ends the next game;
// a route line holds off the engine's tap chatter for its own length.
extension RouteAudioTests {
    func testALateExitNeverEndsTheNextGame() {
        XCTAssertTrue(RouteAudio.shouldLeave(current: "piano", leaving: "piano"))
        XCTAssertFalse(RouteAudio.shouldLeave(current: "jelly", leaving: "piano"), "piano's onDisappear arrived after jelly appeared")
        XCTAssertFalse(RouteAudio.shouldLeave(current: nil, leaving: "piano"))
        let a = RouteAudio.shared
        a.enter("piano", name: "Piano", paused: true)        // paused: nothing scheduled, nothing spoken by the test host's switches
        a.enter("jelly", name: "Jelly", paused: true)
        XCTAssertFalse(a.leave("piano"), "stale exit ignored")
        XCTAssertEqual(a.route, "jelly")
        XCTAssertTrue(a.leave("jelly"))
        XCTAssertNil(a.route)
    }

    func testRouteLinesHoldOffChatterForTheirLength() {
        XCTAssertGreaterThan(FunnyVoice.chatterHold(for: "Wow, what a beautiful tune!"), 2)
        XCTAssertLessThan(FunnyVoice.chatterHold(for: "Pop!"), 1.2)
    }
}

extension RouteAudioTests {
    func testNicknameGreetsOncePerSession() {
        XCTAssertEqual(RouteAudio.welcome("Pop the bubbles!", name: "Mia", alreadyGreeted: false), "Hi, Mia! Pop the bubbles!")
        XCTAssertEqual(RouteAudio.welcome("Pop the bubbles!", name: "Mia", alreadyGreeted: true), "Pop the bubbles!")
        XCTAssertEqual(RouteAudio.welcome("Pop the bubbles!", name: nil, alreadyGreeted: false), "Pop the bubbles!")
    }
}

// Reactions for all 89 games (ChatGPT per-game review, 10 Dec 2026): the kits speak the game's line in place of their
// generic cheer; other games react after a run of play once the child pauses.
extension RouteAudioTests {
    func testEveryGameHasItsOwnReactions() {
        XCTAssertEqual(RouteAudio.lines.count, 89)
        for (id, l) in RouteAudio.lines {
            XCTAssertGreaterThanOrEqual(l.reactions.count, 2, id)
            XCTAssertEqual(Set(l.reactions).count, l.reactions.count, "\(id): repeated reaction")
            XCTAssertFalse(l.reactions.contains(l.invite), "\(id): a reaction repeats the invitation")
            for r in l.reactions { XCTAssertLessThanOrEqual(r.split(separator: " ").count, 8, "\(id): \(r)") }
        }
    }

    func testTheKitTakesAReactionOnlyWithinTheCapAndSpacing() {
        XCTAssertTrue(RouteAudio.shouldTake(now: 100, lastReaction: -1000, count: 0, allowed: true, paused: false))
        XCTAssertFalse(RouteAudio.shouldTake(now: 100, lastReaction: 90, count: 1, allowed: true, paused: false), "too soon after the last one")
        XCTAssertFalse(RouteAudio.shouldTake(now: 100, lastReaction: -1000, count: RouteAudio.maxReactions, allowed: true, paused: false), "cap")
        XCTAssertFalse(RouteAudio.shouldTake(now: 100, lastReaction: -1000, count: 0, allowed: false, paused: false), "voice off")
        XCTAssertFalse(RouteAudio.shouldTake(now: 100, lastReaction: -1000, count: 0, allowed: true, paused: true), "paused")
    }
}
