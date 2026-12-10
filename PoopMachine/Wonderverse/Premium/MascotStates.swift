import SwiftUI
import QuartzCore

/// Oopsy's reusable animation states (the official mascot: purple and furry, golden horns, bronze aviator goggles with
/// blue lenses, big blue eyes, pink cheeks, one little tooth). Each state = which bundled frame to show + a gentle
/// motion curve. Pure data and math, so it is unit-tested; the view below only draws it. Under Reduce Motion every
/// state shows its frame without movement.
enum MascotState: String, CaseIterable {
    case idle, blink, wave, giggle, bellyLaugh, surprise, thinking, encourage, clap, jump, dance, celebrate, bounce, tapped

    /// Bundled frame (PoopMachine/Art/Onboarding). Blinks are added on top of idle-type states automatically.
    var frame: String {
        switch self {
        case .wave, .encourage: return "onb_oopsy_peek_wave"
        case .giggle, .bellyLaugh, .clap, .celebrate, .tapped: return "onb_oopsy_peek_giggle"
        case .thinking: return "onb_oopsy_peek_book"
        case .surprise: return "onb_oopsy_peek_shoe"
        case .blink: return "onb_oopsy_peek_blink"
        case .idle, .jump, .dance, .bounce: return "onb_oopsy_peek"
        }
    }
    var blinks: Bool { [.idle, .jump, .dance, .thinking, .bounce].contains(self) }
    /// Phase 5 (ChatGPT): the 8 full-body Oopsy poses (PoopMachine/Art/Oopsy/oopsy_pose_*), used by the in-game companion.
    /// nil = keep the frame above. Sleepy is bundled for quiet moments.
    var pose: String? {
        switch self {
        case .clap: return "oopsy_pose_claps"
        case .encourage: return "oopsy_pose_big_hug"
        case .celebrate, .dance: return "oopsy_pose_happy_dance"
        case .giggle, .bellyLaugh: return "oopsy_pose_giggling"
        case .thinking: return "oopsy_pose_curious"
        case .surprise: return "oopsy_pose_peekaboo"
        case .jump: return "oopsy_pose_super_proud"
        case .idle, .blink, .wave, .bounce, .tapped: return nil
        }
    }
    static let poses = ["oopsy_pose_happy_dance", "oopsy_pose_claps", "oopsy_pose_big_hug", "oopsy_pose_peekaboo",
                        "oopsy_pose_curious", "oopsy_pose_giggling", "oopsy_pose_super_proud", "oopsy_pose_sleepy"]
    /// How long the state plays before returning to idle (seconds); idle loops.
    var duration: Double {
        switch self {
        case .idle: return .infinity
        case .blink: return 0.14
        case .surprise, .clap, .jump: return 1.0
        case .bounce: return 0.9
        case .tapped: return 0.7
        case .wave, .giggle, .encourage, .thinking: return 1.6
        case .bellyLaugh, .dance: return 2.0
        case .celebrate: return 2.4
        }
    }

    struct Pose: Equatable { var scaleX: CGFloat = 1; var scaleY: CGFloat = 1; var rotation: Double = 0; var offsetY: CGFloat = 0 }

    /// Natural blinking: a quick blink every 3.7 s and a double blink every 11.1 s (clock time, so it never syncs up
    /// with the state's own motion).
    static func isBlinking(at t: Double) -> Bool {
        let a = t.truncatingRemainder(dividingBy: 3.7), b = t.truncatingRemainder(dividingBy: 11.1)
        return a < 0.14 || (b > 0.32 && b < 0.44)
    }

    /// Smooth hand-over between two states: eases from one pose to the other (smoothstep), used for 0.25 s after a
    /// state change so Oopsy never snaps.
    static let blendDuration: Double = 0.25
    static func blend(_ a: Pose, _ b: Pose, _ u: Double) -> Pose {
        let k = u <= 0 ? 0 : (u >= 1 ? 1 : u * u * (3 - 2 * u)), c = CGFloat(k)
        return Pose(scaleX: a.scaleX + (b.scaleX - a.scaleX) * c, scaleY: a.scaleY + (b.scaleY - a.scaleY) * c,
                    rotation: a.rotation + (b.rotation - a.rotation) * k, offsetY: a.offsetY + (b.offsetY - a.offsetY) * c)
    }

    /// The pose at time t (seconds since the state began). Small, bouncy, toddler-safe: no flashing, no fast spins.
    func pose(at t: Double, calm: Bool) -> Pose {
        if calm { return Pose() }
        let breath = 1 + 0.015 * CGFloat(sin(t * 2 * .pi / 2.4))
        switch self {
        case .idle:
            // alive at rest: breathing, a slow sway, and a tiny hop every 6.5 s (squash, lift, settle)
            let c = t.truncatingRemainder(dividingBy: 6.5)
            let hop = c < 0.5 ? CGFloat(sin(.pi * c / 0.5)) : 0
            let squash = c < 0.08 ? CGFloat(c / 0.08) * 0.04 : (c > 0.5 && c < 0.62 ? CGFloat(1 - (c - 0.5) / 0.12) * 0.04 : 0)
            return Pose(scaleX: 1 + squash, scaleY: breath - squash + 0.02 * hop, rotation: 1.2 * sin(t * 0.9), offsetY: -8 * hop)
        case .blink, .wave, .encourage: return Pose(scaleX: 1, scaleY: breath)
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
        case .bounce:
            // anticipation squash → stretched hop → landing squash → settle (volume kept roughly constant)
            let u = min(1, t / duration)
            if u < 0.15 { let k = CGFloat(u / 0.15); return Pose(scaleX: 1 + 0.08 * k, scaleY: 1 - 0.10 * k) }
            if u < 0.70 { let k = (u - 0.15) / 0.55; return Pose(scaleX: 0.95, scaleY: 1.06, offsetY: -32 * CGFloat(sin(.pi * k))) }
            let k = CGFloat((u - 0.70) / 0.30)
            let s = 0.08 * (1 - k) * CGFloat(cos(Double(k) * .pi * 1.5))
            return Pose(scaleX: 1 + s, scaleY: 1 - s)
        case .tapped:
            // a happy squish, then a damped springy wobble back to rest
            let s = 0.10 * CGFloat(exp(-6 * t) * cos(18 * t))
            return Pose(scaleX: 1 + 0.8 * s, scaleY: 1 - s, rotation: 4 * exp(-5 * t) * sin(14 * t))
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
    /// Use the full-body Phase 5 poses where a state has one (the in-game companion); Home and onboarding keep their frames.
    var usePoses = false
    private func art(_ s: MascotState) -> String { usePoses ? (s.pose.flatMap { ArtLoader.exists($0) ? $0 : nil } ?? s.frame) : s.frame }
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    // the state being left, blended out over MascotState.blendDuration (pose eased, frame cross-faded)
    @State private var previous: MascotState?
    @State private var lastState: MascotState?
    @State private var previousStartedAt = Date()
    @State private var lastStartedAt = Date()
    @State private var switchedAt = Date.distantPast

    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let calm = Wonder.calm(reduceMotion)
            let now = ctx.date
            let u = calm ? 1 : min(1, now.timeIntervalSince(switchedAt) / MascotState.blendDuration)
            let current = state.pose(at: now.timeIntervalSince(startedAt), calm: calm)
            let p = (previous != nil && u < 1) ? MascotState.blend(previous!.pose(at: now.timeIntervalSince(previousStartedAt), calm: calm), current, u) : current
            let posed = art(state) != state.frame
            let blink = state.blinks && !posed && !calm && MascotState.isBlinking(at: now.timeIntervalSinceReferenceDate)
            ZStack {
                if let prev = previous, u < 1, let img = ArtLoader.image(art(prev)) {
                    Image(uiImage: img).resizable().scaledToFit().opacity(1 - u)
                }
                if let img = ArtLoader.image(blink ? "onb_oopsy_peek_blink" : art(state)) {
                    Image(uiImage: img).resizable().scaledToFit().opacity(previous == nil ? 1 : u)
                }
            }
            .scaleEffect(x: p.scaleX, y: p.scaleY, anchor: .bottom)
            .rotationEffect(.degrees(p.rotation), anchor: .bottom)
            .offset(y: p.offsetY)
        }
        .accessibilityHidden(true)
        .onAppear { lastStartedAt = startedAt; lastState = state }
        .onChange(of: startedAt) { _, new in            // every state change comes with a new start time
            previous = lastState; lastState = state
            previousStartedAt = lastStartedAt; lastStartedAt = new; switchedAt = Date()
        }
    }
}

/// A small Oopsy that pops up in the corner of a game for a moment when something happens, then slips away. It never
/// takes touches, never covers the game for long (800 ms, at most once every 8 s — ChatGPT's Phase 5 rule), stays still under Reduce Motion and is hidden from
/// VoiceOver (the game's own spoken feedback carries the meaning).
struct MascotCompanion: View {
    @State private var state: MascotState = .idle
    @State private var since = Date()
    @State private var visible = false
    @State private var token = 0
    @State private var lastShown: CFTimeInterval = -100

    /// ChatGPT's Phase 5 rule: an Oopsy reaction at most once every 8 s and never longer than 800 ms (extra events are
    /// dropped, never queued), so he never hides the game.
    static func allows(now: CFTimeInterval, last: CFTimeInterval) -> Bool { now - last >= Phase5Polish.oopsyGap }
    static func showFor(_ s: MascotState) -> Double { min(s.duration, Phase5Polish.oopsyMaxLength) }

    var body: some View {
        GeometryReader { g in
            let side = min(150, min(g.size.width, g.size.height) * 0.2)
            ZStack(alignment: .bottomLeading) {
                Color.clear
                if visible {
                    MascotStateView(state: state, startedAt: since, usePoses: true)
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
        let now = CACurrentMediaTime()
        guard Self.allows(now: now, last: lastShown) else { return }
        lastShown = now
        token += 1; let mine = token
        state = s; since = Date()
        withAnimation(.spring(response: 0.35, dampingFraction: 0.75)) { visible = true }
        DispatchQueue.main.asyncAfter(deadline: .now() + Self.showFor(s)) {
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

/// Oopsy as a living, tappable character for the FUN and LEARN worlds (and anywhere a still mascot used to stand).
/// Waves on arrival, idles with breathing, sway, blinks and the odd hop, and reacts when tapped with a different
/// playful move each time (never the same twice running). Callers can ask for a reaction with `cue`/`reaction`
/// (e.g. a bounce when a game is picked). Sound effect only (no voice), so it never talks over anyone. Reduce Motion:
/// frames change, nothing moves. VoiceOver: a button "Oopsy" whose action makes him giggle.
struct OopsyCharacter: View {
    var reaction: MascotState = .wave
    var cue: Int = 0
    var tappable = true
    static let tapMoves: [MascotState] = [.tapped, .giggle, .bounce, .wave, .bellyLaugh, .dance]
    @State private var state: MascotState = .idle
    @State private var since = Date()
    @State private var token = 0
    @State private var nextMove = 0

    var body: some View {
        MascotStateView(state: state, startedAt: since)
            .contentShape(Rectangle())
            .onTapGesture { if tappable { tap() } }
            .accessibilityElement()
            .accessibilityLabel("Oopsy")
            .accessibilityAddTraits(tappable ? .isButton : [])
            .accessibilityHint(tappable ? "Makes Oopsy giggle" : "")
            .accessibilityAction { if tappable { tap() } }
            .onAppear { play(.wave) }
            .onChange(of: cue) { _, _ in play(reaction) }
    }

    /// The move for the n-th tap: cycles through tapMoves, so two taps in a row never repeat.
    static func move(forTap n: Int) -> MascotState { tapMoves[((n % tapMoves.count) + tapMoves.count) % tapMoves.count] }

    private func tap() {
        Haptics.tap(); Sfx.boing()
        play(Self.move(forTap: nextMove)); nextMove += 1
    }

    private func play(_ s: MascotState) {
        token += 1; let mine = token
        state = s; since = Date()
        guard s.duration.isFinite else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + s.duration) {
            guard token == mine else { return }
            state = .idle; since = Date()
        }
    }
}

