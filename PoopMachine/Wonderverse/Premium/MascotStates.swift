import SwiftUI
import QuartzCore

/// Oopsy's reusable animation states (the official mascot: purple and furry, golden horns, bronze aviator goggles with
/// blue lenses, big blue eyes, pink cheeks, one little tooth). Each state = which bundled frame to show + a gentle
/// motion curve. Pure data and math, so it is unit-tested; the view below only draws it. Under Reduce Motion every
/// state shows its frame without movement.
enum MascotState: String, CaseIterable {
    case idle, blink, wave, giggle, bellyLaugh, surprise, thinking, encourage, clap, jump, dance, celebrate

    /// Bundled frame (PoopMachine/Art/Onboarding). Blinks are added on top of idle-type states automatically.
    var frame: String {
        switch self {
        case .wave, .encourage: return "onb_oopsy_peek_wave"
        case .giggle, .bellyLaugh, .clap, .celebrate: return "onb_oopsy_peek_giggle"
        case .thinking: return "onb_oopsy_peek_book"
        case .surprise: return "onb_oopsy_peek_shoe"
        case .blink: return "onb_oopsy_peek_blink"
        case .idle, .jump, .dance: return "onb_oopsy_peek"
        }
    }
    var blinks: Bool { [.idle, .jump, .dance, .thinking].contains(self) }
    /// How long the state plays before returning to idle (seconds); idle loops.
    var duration: Double {
        switch self {
        case .idle: return .infinity
        case .blink: return 0.14
        case .surprise, .clap, .jump: return 1.0
        case .wave, .giggle, .encourage, .thinking: return 1.6
        case .bellyLaugh, .dance: return 2.0
        case .celebrate: return 2.4
        }
    }

    struct Pose: Equatable { var scaleX: CGFloat = 1; var scaleY: CGFloat = 1; var rotation: Double = 0; var offsetY: CGFloat = 0 }

    /// The pose at time t (seconds since the state began). Small, bouncy, toddler-safe: no flashing, no fast spins.
    func pose(at t: Double, calm: Bool) -> Pose {
        if calm { return Pose() }
        let breath = 1 + 0.015 * CGFloat(sin(t * 2 * .pi / 2.4))
        switch self {
        case .idle, .blink, .wave, .encourage: return Pose(scaleX: 1, scaleY: breath)
        case .thinking: return Pose(scaleY: breath, rotation: 6 * sin(t * 1.2))
        case .giggle: return Pose(scaleX: 1 + 0.03 * CGFloat(abs(sin(t * 14))), scaleY: 1 - 0.03 * CGFloat(abs(sin(t * 14))))
        case .bellyLaugh: return Pose(scaleX: 1 + 0.05 * CGFloat(abs(sin(t * 10))), scaleY: 1 - 0.05 * CGFloat(abs(sin(t * 10))), rotation: 4 * sin(t * 5))
        case .surprise:
            let pop = t < 0.25 ? CGFloat(t / 0.25) : max(0, CGFloat(1 - (t - 0.25) / 0.75))
            return Pose(scaleX: 1 + 0.08 * pop, scaleY: 1 + 0.12 * pop, offsetY: -14 * pop)
        case .clap: return Pose(scaleX: 1 + 0.04 * CGFloat(abs(sin(t * 12))), scaleY: 1 - 0.02 * CGFloat(abs(sin(t * 12))))
        case .jump:
            let u = min(1, t / duration)
            return Pose(scaleY: u < 0.15 ? 0.9 : 1, offsetY: -CGFloat(sin(.pi * u)) * 40)
        case .dance: return Pose(scaleY: breath, rotation: 9 * sin(t * 9), offsetY: -CGFloat(abs(sin(t * 4.5))) * 18)
        case .celebrate: return Pose(scaleX: 1.04, scaleY: 1.04, rotation: 8 * sin(t * 8), offsetY: -CGFloat(abs(sin(t * 5))) * 24)
        }
    }
}

/// Game events every game can report. One mapping decides how Oopsy reacts, so games never pick animations themselves.
enum MascotEvent: String, CaseIterable {
    case enterGame, correct, retry, roundComplete, tripComplete, madeSomething, idleHint, funMoment, oops
    var state: MascotState {
        switch self {
        case .enterGame: return .wave
        case .correct: return .clap
        case .retry: return .encourage            // never sad, never shaming: an encouraging wave
        case .roundComplete: return .jump
        case .tripComplete: return .celebrate
        case .madeSomething: return .bellyLaugh
        case .idleHint: return .thinking
        case .funMoment: return .giggle
        case .oops: return .surprise
        }
    }
    /// Oopsy's own recorded reactions for fun moments and oopses, where the game itself is usually quiet. Recordings only: with no
    /// approved file nothing is said (no extra device chatter). Correct/retry/enter are left to the game's own words.
    var voiceKeys: [String] {
        switch self {
        case .funMoment: return ["mascot.giggle.0", "mascot.giggle.1", "mascot.giggle.2", "mascot.laugh.0", "mascot.laugh.1", "mascot.celebrate.0", "mascot.celebrate.2"]
        case .oops: return ["mascot.surprise.0", "mascot.surprise.1", "mascot.surprise.2"]
        // the kits speak FeedbackVoice for these themselves (in order with the game's line), so Oopsy stays quiet here
        case .enterGame, .correct, .retry, .idleHint, .roundComplete, .tripComplete, .madeSomething: return []
        }
    }
    static let notification = Notification.Name("OopsyMascotEvent")
    /// Games call this (SpriteKit scenes and SwiftUI alike); the companion overlay listens.
    func post() { NotificationCenter.default.post(name: Self.notification, object: nil, userInfo: ["event": rawValue]) }
}

/// Draws a state. Used by the first-launch screens and the in-game companion.
struct MascotStateView: View {
    let state: MascotState
    var startedAt: Date = Date()
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let calm = Wonder.calm(reduceMotion)
            let t = ctx.date.timeIntervalSince(startedAt)
            let p = state.pose(at: t, calm: calm)
            let blink = state.blinks && !calm && ctx.date.timeIntervalSinceReferenceDate.truncatingRemainder(dividingBy: 3.7) < 0.14
            Group {
                if let img = ArtLoader.image(blink ? "onb_oopsy_peek_blink" : state.frame) { Image(uiImage: img).resizable().scaledToFit() }
                else { Color.clear }
            }
            .scaleEffect(x: p.scaleX, y: p.scaleY, anchor: .bottom)
            .rotationEffect(.degrees(p.rotation), anchor: .bottom)
            .offset(y: p.offsetY)
        }
        .accessibilityHidden(true)
    }
}

/// A small Oopsy that pops up in the corner of a game for a moment when something happens, then slips away. It never
/// takes touches, never covers the game for long (under 2.5 s), stays still under Reduce Motion and is hidden from
/// VoiceOver (the game's own spoken feedback carries the meaning).
struct MascotCompanion: View {
    @State private var state: MascotState = .idle
    @State private var since = Date()
    @State private var visible = false
    @State private var token = 0

    var body: some View {
        GeometryReader { g in
            let side = min(150, min(g.size.width, g.size.height) * 0.2)
            ZStack(alignment: .bottomLeading) {
                Color.clear
                if visible {
                    MascotStateView(state: state, startedAt: since)
                        .frame(width: side, height: side * 1.1)
                        .padding(.leading, 8).padding(.bottom, max(8, g.safeAreaInsets.bottom))
                        .transition(.move(edge: .bottom).combined(with: .opacity))
                }
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
        .onReceive(NotificationCenter.default.publisher(for: MascotEvent.notification)) { note in
            guard let raw = note.userInfo?["event"] as? String, let e = MascotEvent(rawValue: raw) else { return }
            show(e.state)
            MascotVoice.react(to: e)
        }
    }

    private func show(_ s: MascotState) {
        token += 1; let mine = token
        state = s; since = Date()
        withAnimation(.spring(response: 0.35, dampingFraction: 0.75)) { visible = true }
        DispatchQueue.main.asyncAfter(deadline: .now() + min(s.duration, 2.4)) {
            guard mine == token else { return }                 // a newer event is showing
            withAnimation(.easeIn(duration: 0.25)) { visible = false }
        }
    }
}

/// Speaks one of Oopsy's recorded reactions after a short beat, only if nobody is talking (one voice at a time; the
/// game's own words always win) and at most once every 8 seconds. Sound and voice switches are honoured by VoiceLibrary.
enum MascotVoice {
    private static var last: CFTimeInterval = -100
    static func shouldSpeak(now: CFTimeInterval, last: CFTimeInterval, speaking: Bool) -> Bool { !speaking && now - last >= 8 }
    static func react(to e: MascotEvent) {
        let keys = e.voiceKeys
        guard !keys.isEmpty else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.7) {
            let now = CACurrentMediaTime()
            guard Self.shouldSpeak(now: now, last: Self.last, speaking: RouteAudio.anyoneSpeaking) else { return }
            for k in keys.shuffled() where VoiceLibrary.shared.playIfRecorded(k) { Self.last = now; return }
        }
    }
}

