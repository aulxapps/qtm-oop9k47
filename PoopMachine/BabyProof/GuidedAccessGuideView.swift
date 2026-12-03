import SwiftUI
import UIKit

/// Friendly parent walkthrough for iOS Guided Access, which physically locks the device to this app.
/// Shown once on first launch, and any time from Parent Settings.
struct GuidedAccessGuideView: View {
    var onDone: (() -> Void)?
    @State private var isOn = UIAccessibility.isGuidedAccessEnabled

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                VStack(spacing: 10) {
                    Text("🔒💩")
                        .font(.system(size: 56))
                    Text("Lock Poop Machine on screen")
                        .font(.title2.bold())
                        .multilineTextAlignment(.center)
                    Text("Little ones love to tap everything, including the gestures that leave an app. iPhone and iPad have a built-in feature called Guided Access that keeps them inside the game until you unlock it.")
                        .font(.callout)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                }
                .frame(maxWidth: .infinity)

                HStack(spacing: 12) {
                    Image(systemName: isOn ? "checkmark.seal.fill" : "info.circle.fill")
                        .font(.title2)
                        .foregroundStyle(isOn ? Color.green : Color.orange)
                    Text(isOn ? "Guided Access is running right now. You're all set!"
                              : "Guided Access isn't running. It takes about a minute to set up.")
                        .font(.subheadline.weight(.medium))
                }
                .padding(14)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color.secondary.opacity(0.12), in: RoundedRectangle(cornerRadius: 16, style: .continuous))

                GuideStep(number: 1, icon: "gearshape.fill", title: "Turn it on (one time)",
                          detail: "Open the Settings app, go to Accessibility › Guided Access, and switch it on.")
                GuideStep(number: 2, icon: "key.fill", title: "Choose a passcode",
                          detail: "Still in Guided Access, tap Passcode Settings › Set Guided Access Passcode. You can also allow Face ID or Touch ID to end a session.")
                GuideStep(number: 3, icon: "button.programmable", title: "Start a play session",
                          detail: "Open Poop Machine, then quickly press the side button three times (the Home button on devices that have one). Tap Start in the top corner.")
                GuideStep(number: 4, icon: "lock.open.fill", title: "Finish playtime",
                          detail: "Triple-press the same button again, enter your passcode (or use Face ID / Touch ID), and tap End.")

                Label {
                    Text("Tip: in the Guided Access options you can also set a Time Limit, so playtime ends on its own.")
                } icon: {
                    Image(systemName: "timer")
                }
                .font(.footnote)
                .foregroundStyle(.secondary)

                if onDone != nil {
                    HStack(alignment: .top, spacing: 12) {
                        Image(systemName: "gift.fill").font(.title2).foregroundStyle(Color.pink)
                        Text("Try all 26 games free for 7 days: press and hold the 🔒 in the top corner for 3 seconds, solve the sum, then tap **Start 7-day free trial**. No subscription; unlock forever later with one payment if you love it.")
                            .font(.subheadline)
                    }
                    .padding(14)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.pink.opacity(0.1), in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                }

                if let onDone {
                    Button(action: onDone) {
                        Text("Got it, let's play!")
                            .font(.headline)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 8)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(Color(hue: 0.08, saturation: 0.7, brightness: 0.55))
                    .padding(.top, 6)
                }
            }
            .padding(24)
        }
        .navigationTitle(onDone == nil ? "Lock the Screen" : "")
        .navigationBarTitleDisplayMode(.inline)
        .onReceive(NotificationCenter.default.publisher(for: UIAccessibility.guidedAccessStatusDidChangeNotification)) { _ in
            isOn = UIAccessibility.isGuidedAccessEnabled
        }
    }
}

private struct GuideStep: View {
    let number: Int
    let icon: String
    let title: String
    let detail: String

    var body: some View {
        HStack(alignment: .top, spacing: 14) {
            ZStack {
                Circle().fill(Color.accentColor.opacity(0.15))
                Image(systemName: icon).foregroundStyle(Color.accentColor)
            }
            .frame(width: 44, height: 44)
            VStack(alignment: .leading, spacing: 4) {
                Text("Step \(number): \(title)")
                    .font(.headline)
                Text(detail)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }
}
