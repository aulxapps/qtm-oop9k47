import SwiftUI

extension Notification.Name {
    /// Posted when a grown-up passes the parental gate's maths challenge.
    static let parentGateUnlocked = Notification.Name("ParentGateUnlocked")
}

/// Calm "rest time" screen shown when the parent's optional play-time limit is reached.
/// Play is paused underneath; only the grown-ups lock (parental gate) continues.
struct RestTimeView: View {
    @State private var breathe = false

    var body: some View {
        ZStack {
            LinearGradient(colors: [Color(red: 0.71, green: 0.60, blue: 0.91), Color(red: 1.0, green: 0.94, blue: 0.85)],
                           startPoint: .top, endPoint: .bottom)
                .ignoresSafeArea()
            VStack(spacing: 22) {
                if let img = ArtLoader.image("panda_sleepy") {
                    Image(uiImage: img).resizable().scaledToFit()
                        .frame(maxHeight: 280)
                        .scaleEffect(breathe ? 1.03 : 0.98)
                }
                Text("Time for a rest!")
                    .font(.system(size: 40, weight: .black, design: .rounded))
                    .foregroundStyle(Color(red: 0.44, green: 0.21, blue: 0.72))
                Text("Panda is having a little sleep.\nSee you next time!")
                    .font(.system(size: 20, weight: .heavy, design: .rounded))
                    .multilineTextAlignment(.center)
                    .foregroundStyle(Color(red: 0.44, green: 0.21, blue: 0.72).opacity(0.8))
            }
            .padding(30)
        }
        .onAppear {
            Phonics.shared.say("Time for a rest. Panda is having a little sleep. See you next time!")
            if !UIAccessibility.isReduceMotionEnabled {
                withAnimation(.easeInOut(duration: 2.4).repeatForever()) { breathe = true }
            }
        }
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Time for a rest. Ask a grown-up to continue.")
    }
}
