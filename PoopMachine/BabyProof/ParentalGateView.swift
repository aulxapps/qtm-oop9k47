import SwiftUI
import UIKit
import StoreKit

/// Grown-ups only: an addition problem a toddler can't solve, then the parent settings.
struct ParentalGateView: View {
    let onClose: () -> Void
    @State private var unlocked = false

    var body: some View {
        Group {
            if unlocked {
                ParentSettingsView(onClose: onClose)
                    .transition(.opacity)
            } else {
                MathChallengeView(onSuccess: {
                    withAnimation { unlocked = true }
                    NotificationCenter.default.post(name: .parentGateUnlocked, object: nil)
                }, onCancel: onClose)
            }
        }
    }
}

// MARK: - Math challenge

struct MathChallengeView: View {
    let onSuccess: () -> Void
    let onCancel: () -> Void

    @State private var a = 14
    @State private var b = 9
    @State private var entry = ""
    @State private var shakes: CGFloat = 0
    private let keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "✓"]

    var body: some View {
        ZStack {
            LinearGradient(colors: [Color(red: 0.13, green: 0.15, blue: 0.24), Color(red: 0.06, green: 0.07, blue: 0.12)],
                           startPoint: .top, endPoint: .bottom)
                .ignoresSafeArea()

            VStack(spacing: 20) {
                HStack {
                    Spacer()
                    Button(action: onCancel) {
                        Image(systemName: "xmark")
                            .font(.title3.weight(.semibold))
                            .foregroundStyle(.white.opacity(0.85))
                            .frame(width: 44, height: 44)
                            .background(Color.white.opacity(0.12), in: Circle())
                    }
                    .accessibilityLabel("Back to play")
                }

                Image(systemName: "lock.shield.fill")
                    .font(.system(size: 44))
                    .foregroundStyle(.white)
                Text("Grown-ups only")
                    .font(.title.bold())
                    .foregroundStyle(.white)
                Text("Solve this to open parent settings.")
                    .font(.subheadline)
                    .foregroundStyle(.white.opacity(0.7))

                Text(verbatim: "\(a) + \(b) = \(entry.isEmpty ? "?" : entry)")
                    .font(.system(size: 46, weight: .bold, design: .rounded))
                    .monospacedDigit()
                    .foregroundStyle(.white)
                    .modifier(Shake(animatableData: shakes))
                    .padding(.vertical, 8)

                LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 14), count: 3), spacing: 14) {
                    ForEach(keys, id: \.self) { key in
                        Button { tap(key) } label: {
                            Text(key)
                                .font(.system(size: 28, weight: .semibold, design: .rounded))
                                .frame(maxWidth: .infinity)
                                .frame(height: 64)
                                .background(key == "✓" ? Color.green.opacity(0.85) : Color.white.opacity(0.12),
                                            in: RoundedRectangle(cornerRadius: 18, style: .continuous))
                                .foregroundStyle(.white)
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel(key == "⌫" ? "Delete" : (key == "✓" ? "Check answer" : key))
                    }
                }
                .frame(maxWidth: 360)

                Spacer(minLength: 0)
            }
            .padding(24)
        }
        .onAppear(perform: newProblem)
    }

    private func newProblem() {
        a = Int.random(in: 11...19)
        b = Int.random(in: 3...9)
        entry = ""
    }

    private func tap(_ key: String) {
        switch key {
        case "⌫":
            if !entry.isEmpty { entry.removeLast() }
        case "✓":
            check()
        default:
            guard entry.count < 3 else { return }
            entry += key
            if entry.count == String(a + b).count { check() }
        }
    }

    private func check() {
        guard !entry.isEmpty else { return }
        if Int(entry) == a + b {
            Haptics.success()
            onSuccess()
        } else {
            Haptics.error()
            withAnimation(.linear(duration: 0.4)) { shakes += 1 }
            Task { @MainActor in
                try? await Task.sleep(for: .milliseconds(450))
                newProblem()
            }
        }
    }
}

private struct Shake: GeometryEffect {
    var animatableData: CGFloat
    func effectValue(size: CGSize) -> ProjectionTransform {
        ProjectionTransform(CGAffineTransform(translationX: 12 * sin(animatableData * .pi * 4), y: 0))
    }
}

// MARK: - Parent settings

struct ParentSettingsView: View {
    let onClose: () -> Void

    @AppStorage(AppSettings.Keys.soundEnabled) private var soundEnabled = true
    @AppStorage(AppSettings.Keys.volume) private var volume = 0.8
    @AppStorage(AppSettings.Keys.hapticsEnabled) private var hapticsEnabled = true
    @AppStorage(AppSettings.Keys.keepAwake) private var keepAwake = true
    @AppStorage(AppSettings.Keys.musicEnabled) private var musicEnabled = true
    @AppStorage(AppSettings.Keys.voiceEnabled) private var voiceEnabled = true
    @AppStorage(AppSettings.Keys.sessionLimitMinutes) private var sessionLimit = 0
    @State private var guidedAccessOn = UIAccessibility.isGuidedAccessEnabled
    @ObservedObject private var store = Store.shared
    @State private var showRedeem = false

    @State private var showPlans = false
    @State private var showManage = false

    private var statusText: String {
        switch store.access {
        case .subscribed(_, let until, let trial):
            return (trial ? "Free trial until " : "Active until ") + until.formatted(date: .abbreviated, time: .omitted)
        case .legacyUnlock: return "Unlocked (earlier purchase)"
        case .legacyTrial(let until): return "Earlier trial until " + until.formatted(date: .abbreviated, time: .omitted)
        case .locked: return "Locked"
        }
    }

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    HStack {
                        Label("OOPSY Premium", systemImage: store.hasFullAccess ? "checkmark.seal.fill" : "lock.fill")
                        Spacer()
                        Text(statusText).foregroundStyle(store.hasFullAccess ? Color.green : Color.secondary)
                    }
                    if !store.hasFullAccess {
                        Button { showPlans = true } label: { Label("See plans", systemImage: "sparkles").fontWeight(.semibold) }
                    }
                    if case .subscribed = store.access {
                        Button { showManage = true } label: { Label("Manage subscription", systemImage: "creditcard") }
                    }
                    Button { Task { await store.restore() } } label: { Label("Restore purchases", systemImage: "arrow.clockwise") }
                        .disabled(store.busy)
                } header: {
                    Text("Membership")
                } footer: {
                    Text("Every LEARN and FUN game needs OOPSY Premium. Plans renew automatically until cancelled in your Apple ID settings at least 24 hours before renewal. Families who bought the earlier one-time unlock keep every game.")
                }

                Section {
                    Toggle(isOn: $soundEnabled) { Label("Sounds", systemImage: "speaker.wave.2.fill") }
                    if soundEnabled {
                        HStack(spacing: 12) {
                            Image(systemName: "speaker.fill")
                            Slider(value: $volume, in: 0.1...1)
                            Image(systemName: "speaker.wave.3.fill")
                        }
                        .foregroundStyle(.secondary)
                    }
                    Toggle(isOn: $musicEnabled) { Label("Background music", systemImage: "music.note") }
                    Toggle(isOn: $voiceEnabled) { Label("Funny talking voice", systemImage: "face.smiling") }
                    Toggle(isOn: $hapticsEnabled) { Label("Vibration", systemImage: "iphone.radiowaves.left.and.right") }
                } header: {
                    Text("Sound & feel")
                }

                CharacterVoicesSection()   // every game speaks its invitation in a character voice, so parents can always switch it off

                ChildNameSection()   // the optional nickname (set during first launch) can be changed or erased here

                Section {
                    Toggle(isOn: $keepAwake) { Label("Keep screen awake while playing", systemImage: "sun.max.fill") }
                    Picker(selection: $sessionLimit) {
                        Text("Off").tag(0)
                        ForEach([10, 15, 20, 30, 45], id: \.self) { Text("\($0) minutes").tag($0) }
                    } label: { Label("Play time limit", systemImage: "timer") }
                } header: {
                    Text("Play")
                } footer: {
                    Text("When the time is up, a calm \"rest time\" screen appears and play pauses. Open the grown-ups lock to continue.")
                }

                Section {
                    HStack {
                        Label("Guided Access", systemImage: "lock.iphone")
                        Spacer()
                        Text(guidedAccessOn ? "On" : "Off")
                            .foregroundStyle(guidedAccessOn ? Color.green : Color.secondary)
                    }
                    NavigationLink {
                        GuidedAccessGuideView(onDone: nil)
                    } label: {
                        Label("How to lock the screen", systemImage: "questionmark.circle")
                    }
                } header: {
                    Text("Lock the app")
                } footer: {
                    Text("Guided Access keeps little hands inside OOPSY until you unlock it with your passcode.")
                }

                Section {
                    Button {
                        showRedeem = true
                    } label: {
                        Label("Redeem a code", systemImage: "giftcard.fill")
                    }
                } header: {
                    Text("Gift code")
                } footer: {
                    Text("Got an offer code? Redeem it here.")
                }

                Section {
                    Label("No ads, no tracking, no accounts. Links only appear here, behind the grown-ups lock.", systemImage: "checkmark.shield")
                        .font(.footnote)
                } header: {
                    Text("Privacy")
                }
            }
            .navigationTitle("Parent Settings")
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Back to Play", action: onClose)
                        .fontWeight(.semibold)
                }
            }
            .onChange(of: volume) { SoundEngine.shared.applySettings() }
            .alert(store.message ?? "", isPresented: Binding(get: { store.message != nil }, set: { if !$0 { store.message = nil } })) {
                Button("OK", role: .cancel) {}
            }
            .task { await store.refresh(); if store.products.isEmpty { await store.loadProducts() } }
            .fullScreenCover(isPresented: $showPlans) { PremiumFlow(startAtGate: false) { _ in showPlans = false } }   // already behind the gate
            .manageSubscriptionsSheet(isPresented: $showManage)
            .offerCodeRedemption(isPresented: $showRedeem) { _ in
                Task { await store.refresh() }
            }
            .onReceive(NotificationCenter.default.publisher(for: UIAccessibility.guidedAccessStatusDidChangeNotification)) { _ in
                guidedAccessOn = UIAccessibility.isGuidedAccessEnabled
            }
        }
    }
}
