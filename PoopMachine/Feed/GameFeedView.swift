import SwiftUI
import UIKit

// MARK: - Feed model

/// Owns the infinite card index, a small cache of live games, and routes raw touches.
/// Every finger goes to the current game immediately (instant feedback). A finger that
/// starts in a swipe-allowed area and moves mostly sideways is promoted to the "card drag"
/// finger: the game gets a cancel for it and the card follows it Tinder-style.
@MainActor
final class FeedModel: ObservableObject {
    @Published private(set) var index = 0
    @Published var dragX: CGFloat = 0
    @Published private(set) var isFlying = false

    var containerSize: CGSize = .zero
    let sessionSeed = LaunchOptions.fixedSeed ?? UInt64.random(in: 1...UInt64.max)

    private var cache: [Int: MiniGame] = [:]
    private var touches: [Int: Tracked] = [:]
    private var accessObserver: NSObjectProtocol?

    init() {
        accessObserver = NotificationCenter.default.addObserver(forName: AccessState.changed, object: nil, queue: .main) { [weak self] _ in
            MainActor.assumeIsolated {
                guard let self else { return }
                self.cache.removeAll()
                self.touches.removeAll()
                self.navTouch = nil
                self.objectWillChange.send()
            }
        }
    }
    private var navTouch: Int?

    private struct Tracked {
        var start: CGPoint
        var last: CGPoint
        var lastTime: TimeInterval
        var velocityX: CGFloat = 0
        var navEligible: Bool
        var gameIndex: Int?      // nil = not delivered to any game
    }

    func game(at i: Int) -> MiniGame {
        if let g = cache[i] { return g }
        let g = ProceduralGameEngine.makeGame(index: i, sessionSeed: sessionSeed)
        cache[i] = g
        return g
    }

    private var currentGame: MiniGame { game(at: index) }

    private func local(_ p: CGPoint) -> CGPoint { CGPoint(x: p.x - dragX, y: p.y) }

    // MARK: Touch routing

    func touchBegan(id: Int, at p: CGPoint, time t: TimeInterval) {
        guard !isFlying else {
            touches[id] = Tracked(start: p, last: p, lastTime: t, navEligible: false, gameIndex: nil)
            return
        }
        let g = currentGame
        let eligible = navTouch == nil && g.allowsNavigationSwipe(fromScreen: local(p))
        touches[id] = Tracked(start: p, last: p, lastTime: t, navEligible: eligible, gameIndex: index)
        g.handleTouchBegan(id: id, at: local(p))
    }

    func touchMoved(id: Int, to p: CGPoint, time t: TimeInterval) {
        guard var tr = touches[id] else { return }
        let dt = max(t - tr.lastTime, 1.0 / 240)
        tr.velocityX = 0.6 * tr.velocityX + 0.4 * (p.x - tr.last.x) / CGFloat(dt)
        tr.last = p
        tr.lastTime = t
        touches[id] = tr

        if navTouch == nil, tr.navEligible, tr.gameIndex == index, !isFlying {
            let dx = p.x - tr.start.x
            let dy = p.y - tr.start.y
            if abs(dx) > 26, abs(dx) > abs(dy) * 1.3 {
                navTouch = id
                currentGame.handleTouchCancelled(id: id)
            }
        }

        if navTouch == id {
            dragX = p.x - tr.start.x
        } else if tr.gameIndex == index {
            currentGame.handleTouchMoved(id: id, to: local(p))
        }
    }

    func touchEnded(id: Int, at p: CGPoint, time t: TimeInterval, cancelled: Bool) {
        guard let tr = touches.removeValue(forKey: id) else { return }
        if navTouch == id {
            navTouch = nil
            let w = max(containerSize.width, 1)
            let dx = p.x - tr.start.x
            let v = tr.velocityX
            let farEnough = abs(dx) > w * 0.28
            let flung = abs(v) > 650 && abs(dx) > 50 && (v < 0) == (dx < 0)
            if !cancelled && (farEnough || flung) {
                commit(direction: dx < 0 ? 1 : -1)
            } else {
                withAnimation(.spring(response: 0.35, dampingFraction: 0.72)) { dragX = 0 }
            }
        } else if tr.gameIndex == index {
            if cancelled { currentGame.handleTouchCancelled(id: id) } else { currentGame.handleTouchEnded(id: id, at: local(p)) }
        }
    }

    /// direction +1 = next card (swiped left), -1 = previous card (swiped right). Never ends.
    private func commit(direction: Int) {
        isFlying = true
        let old = currentGame
        for (id, tr) in touches where tr.gameIndex == index { old.handleTouchCancelled(id: id) }
        SoundEngine.shared.play(.whoosh)
        Haptics.tap()
        let w = max(containerSize.width, 1)
        withAnimation(.easeIn(duration: 0.2)) {
            dragX = CGFloat(-direction) * w * 1.35
        } completion: { [weak self] in
            MainActor.assumeIsolated { self?.finishCommit(direction: direction) }
        }
    }

    private func finishCommit(direction: Int) {
        index += direction
        dragX = 0
        isFlying = false
        // Fingers still down belonged to the old card; they no longer drive any game.
        for id in touches.keys { touches[id]?.gameIndex = nil }
        let current = index
        cache = cache.filter { abs($0.key - current) <= 2 }
    }
}

// MARK: - Feed view

struct GameFeedView: View {
    @StateObject private var model = FeedModel()
    @Environment(\.gamesPaused) private var paused

    var body: some View {
        GeometryReader { geo in
            let w = max(geo.size.width, 1)
            let progress = min(abs(model.dragX) / w, 1)
            let neighbor = model.index + (model.dragX < 0 ? 1 : -1)
            let cardRound = min(progress * 6, 1)

            ZStack {
                Color.black

                if model.dragX != 0 {
                    GameCanvasView(game: model.game(at: neighbor), paused: paused)
                        .clipShape(RoundedRectangle(cornerRadius: 36, style: .continuous))
                        .scaleEffect(0.88 + 0.12 * progress)
                        .opacity(0.55 + 0.45 * progress)
                        .id(neighbor)
                }

                GameCanvasView(game: model.game(at: model.index), paused: paused)
                    .clipShape(RoundedRectangle(cornerRadius: 36 * cardRound, style: .continuous))
                    .shadow(color: .black.opacity(0.35 * cardRound), radius: 20)
                    .rotationEffect(.degrees(Double(model.dragX / w) * 14), anchor: .bottom)
                    .offset(x: model.dragX)
                    .id(model.index)

                TouchCaptureView(model: model)
            }
            .onAppear { model.containerSize = geo.size }
            .onChange(of: geo.size) { _, newSize in model.containerSize = newSize }
        }
        .ignoresSafeArea()
        .accessibilityElement()
        .accessibilityLabel("Play area. Tap anywhere. Swipe left or right for a new game.")
    }
}

/// Steps and draws one game every display frame.
struct GameCanvasView: View {
    let game: MiniGame
    var paused: Bool = false

    var body: some View {
        TimelineView(.animation(minimumInterval: nil, paused: paused)) { timeline in
            Canvas(opaque: true, rendersAsynchronously: false) { ctx, size in
                game.step(to: timeline.date.timeIntervalSinceReferenceDate, size: size)
                game.render(in: ctx)
            }
        }
    }
}

// MARK: - Raw multi-touch capture

/// SwiftUI gestures can't track many simultaneous independent fingers well, so a plain UIView
/// captures every UITouch (including coalesced samples for smooth painting) and forwards them.
final class TouchCaptureUIView: UIView {
    weak var model: FeedModel?
    private var ids: [ObjectIdentifier: Int] = [:]
    private var nextID = 1

    override init(frame: CGRect) {
        super.init(frame: frame)
        isMultipleTouchEnabled = true
        isExclusiveTouch = false
        backgroundColor = .clear
    }

    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        for t in touches {
            let id = nextID
            nextID += 1
            ids[ObjectIdentifier(t)] = id
            model?.touchBegan(id: id, at: t.location(in: self), time: t.timestamp)
        }
    }

    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        for t in touches {
            guard let id = ids[ObjectIdentifier(t)] else { continue }
            let samples = event?.coalescedTouches(for: t) ?? [t]
            for s in samples {
                model?.touchMoved(id: id, to: s.location(in: self), time: s.timestamp)
            }
        }
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) { finish(touches, cancelled: false) }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { finish(touches, cancelled: true) }

    private func finish(_ touches: Set<UITouch>, cancelled: Bool) {
        for t in touches {
            guard let id = ids.removeValue(forKey: ObjectIdentifier(t)) else { continue }
            model?.touchEnded(id: id, at: t.location(in: self), time: t.timestamp, cancelled: cancelled)
        }
    }
}

struct TouchCaptureView: UIViewRepresentable {
    let model: FeedModel

    func makeUIView(context: Context) -> TouchCaptureUIView {
        let v = TouchCaptureUIView(frame: .zero)
        v.model = model
        return v
    }

    func updateUIView(_ uiView: TouchCaptureUIView, context: Context) {
        uiView.model = model
    }
}

// MARK: - Pause environment

private struct GamesPausedKey: EnvironmentKey {
    static let defaultValue = false
}

extension EnvironmentValues {
    var gamesPaused: Bool {
        get { self[GamesPausedKey.self] }
        set { self[GamesPausedKey.self] = newValue }
    }
}
