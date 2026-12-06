import UIKit
import SwiftUI

/// UIKit app + scene lifecycle (instead of a SwiftUI `App`) so the root is our own
/// `BabyProofHostingController`, which is what makes status-bar hiding, home-indicator hiding
/// and system-edge-gesture deferral actually take effect.
@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        AppSettings.registerDefaults()
        #if DEBUG
        if UserDefaults.standard.bool(forKey: "resetOnboarding") {     // UI tests only: a genuine first launch
            UserDefaults.standard.removeObject(forKey: OnboardingFlow.doneKey); LearningProfile.forget()
        }
        #endif
        SoundEngine.shared.start()
        AccessState.fullAccess = LaunchOptions.unlockAll   // false in Release (see LaunchOptions)
        Store.shared.start()
        return true
    }

    func application(_ application: UIApplication,
                     configurationForConnecting connectingSceneSession: UISceneSession,
                     options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        let config = UISceneConfiguration(name: "Default", sessionRole: connectingSceneSession.role)
        config.delegateClass = SceneDelegate.self
        return config
    }

    func application(_ application: UIApplication,
                     supportedInterfaceOrientationsFor window: UIWindow?) -> UIInterfaceOrientationMask {
        .all          // Info.plist decides per device family; layouts adapt to the window size
    }
}

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }
        let window = UIWindow(windowScene: windowScene)
        // Hosting the unit-test bundle only: an empty root, so launch never touches speech, sound, music or the
        // home screen (on a fresh CI simulator those system services can stall launch until XCTest gives up:
        // "test runner hung before establishing connection", Codemagic build 6b1558e2). Real launches and UI tests
        // never set XCTestConfigurationFilePath, so they are unchanged.
        if SoundEngine.hostsUnitTests {
            window.rootViewController = UIViewController()
            window.makeKeyAndVisible()
            self.window = window
            return
        }
        window.rootViewController = BabyProofHostingController(rootView: BabyProofContainerView { AppRootView() })
        window.makeKeyAndVisible()
        self.window = window
    }

    func sceneDidBecomeActive(_ scene: UIScene) {
        guard !SoundEngine.hostsUnitTests else { return }
        SoundEngine.shared.startEngineIfNeeded()
        Task { await Store.shared.refresh(origin: .launch) }   // re-checks expiry/revocation on every return
    }
}

/// Welcome screen first, then the Wonderverse (homepage → LEARN / FUN libraries → games).
/// The screenshot pipeline (`-forceTemplate`) still uses the classic feed so existing captures keep working.
struct AppRootView: View {
    @State private var showWelcome = !LaunchOptions.skipWelcome && OnboardingFlow.isDone
    /// First launch: the OOPSY onboarding and Premium flow (once). Screenshot/UI-test launches skip it.
    @State private var showOnboarding = !OnboardingFlow.isDone && !LaunchOptions.skipWelcome && LaunchOptions.forcedTemplate == nil

    var body: some View {
        ZStack {
            if LaunchOptions.forcedTemplate != nil {
                GameFeedView()
            } else {
                WonderverseRootView()
            }
            if LaunchOptions.cartoonGallery {
                CartoonGalleryView().zIndex(2)
            }
            if showOnboarding {
                OnboardingFlow { withAnimation(.easeInOut(duration: 0.6)) { showOnboarding = false }; AppNav.shared.home() }
                    .transition(.opacity)
                    .zIndex(3)
            }
            if showWelcome {
                WelcomeView { withAnimation(.easeInOut(duration: 0.45)) { showWelcome = false } }
                    .transition(.asymmetric(insertion: .identity, removal: .scale(scale: 1.4).combined(with: .opacity)))
                    .zIndex(1)
            }
        }
    }
}
