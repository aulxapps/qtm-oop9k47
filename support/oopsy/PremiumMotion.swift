import SwiftUI

/// Candidate motion primitives; integrate only on the intended mascot/decoration.
/// No animation changes hit targets or game physics. No timer survives the view.
enum OopsyPremiumMotion {
    static let press = Animation.spring(response: 0.28, dampingFraction: 0.72)
    static let reveal = Animation.spring(response: 0.44, dampingFraction: 0.76)
}

struct OopsySquishStyle: ButtonStyle {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(reduceMotion ? 1 : (configuration.isPressed ? 0.94 : 1))
            .opacity(configuration.isPressed ? 0.88 : 1)
            .animation(reduceMotion ? nil : OopsyPremiumMotion.press, value: configuration.isPressed)
    }
}

struct OopsyMascotIdle<Content: View>: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.scenePhase) private var scenePhase
    let active: Bool
    private let content: Content
    init(active: Bool = true, @ViewBuilder content: () -> Content) {
        self.active = active
        self.content = content()
    }
    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 24.0,
                                paused: reduceMotion || !active || scenePhase != .active)) { context in
            let t = context.date.timeIntervalSinceReferenceDate
            let enabled = !reduceMotion && active && scenePhase == .active
            let wave = enabled ? sin(t * 2.0) : 0.0
            content
                .scaleEffect(x: 1 + 0.012 * wave, y: 1 - 0.012 * wave, anchor: .bottom)
                .offset(y: enabled ? -2.0 * (1 + wave) : 0)
                .allowsHitTesting(false)
                .accessibilityHidden(true)
        }
    }
}
