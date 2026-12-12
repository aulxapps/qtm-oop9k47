import SwiftUI
import UIKit

// MARK: - UIKit-level baby proofing

/// Root view controller. These overrides are the reliable, UIKit-level way to:
/// • hide the status bar
/// • hide the home indicator
/// • defer ALL system edge gestures, so an accidental swipe from the top or bottom edge only
///   shows a grabber; a second, deliberate swipe is needed to leave the app
/// • follows the window size (no orientation lock; Info.plist lists the supported orientations)
final class BabyProofHostingController<Content: View>: UIHostingController<Content> {
    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
    override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { .all }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { .all }   // intersected with Info.plist

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        setNeedsStatusBarAppearanceUpdate()
        setNeedsUpdateOfHomeIndicatorAutoHidden()
        setNeedsUpdateOfScreenEdgesDeferringSystemGestures()
    }
}

// MARK: - SwiftUI container

enum ParentSheet: Identifiable {
    case gate, firstRunGuide, settings
    var id: Self { self }
}

/// Wraps the play area with the hidden parent button, the parental gate and first-run Guided Access
/// guide, and applies the SwiftUI equivalents of the controller overrides above as a second layer.
struct BabyProofContainerView<Content: View>: View {
    private let content: Content
    @State private var sheet: ParentSheet?
    @AppStorage(AppSettings.Keys.hasSeenGuidedAccessGuide) private var hasSeenGuide = false
    @AppStorage(AppSettings.Keys.keepAwake) private var keepAwake = true
    // scenePhase isn't delivered to SwiftUI hosted in a UIKit scene, so track activity directly.
    @State private var appActive = true
    @ObservedObject private var nav = AppNav.shared
    @AppStorage(AppSettings.Keys.sessionLimitMinutes) private var sessionLimit = 0
    @State private var playStart = Date()
    @State private var restTime = false
    @State private var lastInactive = Date.distantPast
    private let sessionTick = Timer.publish(every: 15, on: .main, in: .common).autoconnect()

    init(@ViewBuilder content: () -> Content) {
        self.content = content()
    }

    var body: some View {
        content
            .environment(\.gamesPaused, sheet != nil || !appActive || restTime)
            .overlay { if restTime { RestTimeView().transition(.opacity) } }
            .onReceive(sessionTick) { _ in
                guard sessionLimit > 0, appActive, sheet == nil, !restTime else { return }
                if Date().timeIntervalSince(playStart) >= Double(sessionLimit) * 60 {
                    withAnimation(.easeInOut(duration: 0.8)) { restTime = true }
                }
            }
            .onReceive(NotificationCenter.default.publisher(for: .parentGateUnlocked)) { _ in
                // Only a grown-up who passed the gate can end rest time; it also starts a fresh session.
                restTime = false
                playStart = Date()
            }
            .ignoresSafeArea()
            .overlay(alignment: .topTrailing) {
                // The homepage artwork has its own "Grown-ups" cloud (same 3-second hold), so the
                // generic lock is only shown on the other screens.
                if nav.screen != .home || LaunchOptions.forcedTemplate != nil || restTime {
                    ParentModeButton { sheet = .gate }
                        .padding(.top, 4)
                        .padding(.trailing, 10)
                }
            }
            .onReceive(NotificationCenter.default.publisher(for: .wonderOpenParentGate)) { _ in
                sheet = .gate
            }
            .statusBarHidden(true)
            .persistentSystemOverlays(.hidden)
            .defersSystemGestures(on: .all)
            .fullScreenCover(item: $sheet) { which in
                switch which {
                case .gate:
                    ParentalGateView { sheet = nil }
                case .settings:
                    ParentSettingsView { sheet = nil }
                case .firstRunGuide:
                    NavigationStack {
                        GuidedAccessGuideView(onDone: {
                            hasSeenGuide = true
                            sheet = nil
                        })
                    }
                }
            }
            .onAppear {
                switch LaunchOptions.openScreen ?? "" {
                case "gate": sheet = .gate; return
                case "settings": sheet = .settings; return
                case "guide": sheet = .firstRunGuide; return
                default: break
                }
                if !hasSeenGuide && !CalmMotion.uiTesting {         // UI tests: no unrelated sheet over the screen under test
                    Task { @MainActor in
                        try? await Task.sleep(for: .milliseconds(600))
                        sheet = .firstRunGuide
                    }
                }
            }
            .onChange(of: keepAwake, initial: true) { _, awake in
                UIApplication.shared.isIdleTimerDisabled = awake
            }
            .onReceive(NotificationCenter.default.publisher(for: UIApplication.didBecomeActiveNotification)) { _ in
                appActive = true
                if Date().timeIntervalSince(lastInactive) > 15 * 60, !restTime { playStart = Date() }   // long break = new session
                SoundEngine.shared.startEngineIfNeeded()
            }
            .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in
                appActive = false
                lastInactive = Date()
            }
    }
}

// MARK: - Parent button

/// A small, low-contrast lock in the top corner. Nothing happens on a tap: it must be held for
/// 3 seconds (a ring fills up) before the math gate even appears.
struct ParentModeButton: View {
    let action: () -> Void
    @State private var progress: CGFloat = 0
    @State private var pressing = false

    var body: some View {
        ZStack {
            Circle()
                .fill(Color.black.opacity(0.18))
                .frame(width: 40, height: 40)
            Image(systemName: "lock.fill")
                .font(.system(size: 15, weight: .semibold))
                .foregroundStyle(.white.opacity(0.55))
            Circle()
                .trim(from: 0, to: progress)
                .stroke(Color.white, style: StrokeStyle(lineWidth: 4, lineCap: .round))
                .rotationEffect(.degrees(-90))
                .frame(width: 40, height: 40)
        }
        .frame(width: 60, height: 60)
        .contentShape(Rectangle())
        .opacity(pressing ? 1 : 0.55)
        .onLongPressGesture(minimumDuration: 3, maximumDistance: 40) {
            progress = 0
            Haptics.success()
            action()
        } onPressingChanged: { isPressing in
            pressing = isPressing
            if isPressing {
                withAnimation(.linear(duration: 3)) { progress = 1 }
            } else {
                withAnimation(.easeOut(duration: 0.2)) { progress = 0 }
            }
        }
        .accessibilityLabel("Parent settings")
        .accessibilityHint("Press and hold for three seconds.")
    }
}
