import SwiftUI
import StoreKit

/// Grown-up gate → paywall → Oopsy's wand (waiting for the real StoreKit result) → celebration (only after a newly
/// verified activation) → back to the app. Closing at any point leaves the app LOCKED: there is no free game.
struct PremiumFlow: View {
    enum Step: Equatable { case gate, paywall, processing, outcome }
    var startAtGate = true
    let onFinish: (_ activated: Bool) -> Void

    @ObservedObject private var store = Store.shared
    @State private var step: Step = .gate
    @State private var selected: String?

    var body: some View {
        ZStack {
            switch step {
            case .gate:
                MathChallengeView(onSuccess: { withAnimation { step = .paywall } }, onCancel: { onFinish(false) })
                    .transition(.opacity)
            case .paywall:
                PaywallView(selected: $selected, onBuy: buy, onClose: { onFinish(store.hasFullAccess) })
                    .transition(.opacity)
            case .processing:
                ProcessingView().transition(.opacity)
            case .outcome:
                OutcomeView(state: store.purchaseState,
                            onDone: { activated in store.resetPurchaseState(); onFinish(activated) },
                            onBack: { store.resetPurchaseState(); withAnimation { step = .paywall } })
                    .transition(.opacity)
            }
        }
        .onAppear { step = startAtGate ? .gate : .paywall; if !store.productsLoaded { Task { await store.loadProducts() } } }
        .onChange(of: store.purchaseState) { _, s in
            switch s {
            case .purchasing: withAnimation { step = .processing }
            case .cancelled: store.resetPurchaseState(); withAnimation { step = .paywall }      // quietly back, nothing charged
            case .pending, .failed, .activated: withAnimation { step = .outcome }
            case .idle: break
            }
        }
    }

    private func buy(_ p: Product) { Task { await store.buy(p) } }
}

// MARK: Paywall

struct PaywallView: View {
    @Binding var selected: String?
    let onBuy: (Product) -> Void
    let onClose: () -> Void
    @ObservedObject private var store = Store.shared
    @Environment(\.openURL) private var openURL

    private var chosen: Product? {
        if let s = selected, let p = store.products.first(where: { $0.id == s }) { return p }
        return store.quarterly ?? store.weekly                      // the 3-month plan is selected by default
    }

    var body: some View {
        GeometryReader { g in
            let wide = g.size.width > 700
            ZStack {
                WonderBackdrop(open: 1, tint: 1, showToys: false)
                ScrollView {
                    VStack(spacing: 18) {
                        HStack {
                            Spacer()
                            Button(action: onClose) {
                                Image(systemName: "xmark").font(.title3.weight(.bold)).foregroundStyle(.white)
                                    .frame(width: 44, height: 44).background(.white.opacity(0.18), in: Circle())
                            }
                            .accessibilityLabel("Close. Games stay locked.")
                        }
                        MarshmallowLogo(size: wide ? 84 : 62)
                        OopsyMascot(pose: .peek, waving: true).frame(height: wide ? 180 : 130)
                        WonderHeadline(lead: "Unlock every game", accent: "OOPSY Premium", size: wide ? 38 : 30)
                        Text("All LEARN and FUN games. No ads.")
                            .font(Wonder.body(18)).foregroundStyle(.white.opacity(0.92))
                        plans(wide: wide)
                        if let p = chosen { terms(for: p) }
                        WonderButton(title: cta, enabled: chosen != nil && !store.busy) { if let p = chosen { onBuy(p) } }
                        links
                    }
                    .padding(.horizontal, 22).padding(.vertical, 12)
                    .frame(maxWidth: 640)
                    .frame(maxWidth: .infinity)
                }
            }
        }
        .alert(store.message ?? "", isPresented: Binding(get: { store.message != nil }, set: { if !$0 { store.message = nil } })) {
            Button("OK", role: .cancel) {}
        }
    }

    @ViewBuilder private func plans(wide: Bool) -> some View {
        if let err = store.productsError, store.products.isEmpty {
            VStack(spacing: 12) {
                Text(err).font(Wonder.body(17, .bold)).foregroundStyle(Wonder.ink).multilineTextAlignment(.center)
                WonderButton(title: "Try again", primary: false) { Task { await store.loadProducts() } }
                if let t = store.internalTesterUnlock {
                    Text("INTERNAL TESTFLIGHT BUILD").font(Wonder.body(12, .black)).kerning(1.2).foregroundStyle(Enamel.magenta[1])
                    WonderButton(title: "Tester unlock (sandbox, free)") { onBuy(t) }
                }
            }
            .padding(18).enamel(Enamel.lavender, corner: 28, depth: 8)
        } else if !store.productsLoaded {
            ProgressView().tint(.white).padding(30).accessibilityLabel("Loading plans")
        } else {
            let layout = wide ? AnyLayout(HStackLayout(spacing: 14)) : AnyLayout(VStackLayout(spacing: 14))
            layout {
                if let q = store.quarterly { planCard(q, quarterly: true) }
                if let w = store.weekly { planCard(w, quarterly: false) }
            }
        }
    }

    private func planCard(_ p: Product, quarterly: Bool) -> some View {
        let isOn = chosen?.id == p.id
        let trial = quarterly ? store.quarterlyTrialDays : nil          // only when StoreKit confirms eligibility
        return Button { Haptics.tap(); Sfx.pop(); selected = p.id } label: {
            VStack(alignment: .leading, spacing: 6) {
                Text(quarterly ? "3 months" : "Weekly").font(Wonder.display(26)).foregroundStyle(Wonder.ink)
                Text("\(p.displayPrice) every \(Store.periodText(p.subscription?.subscriptionPeriod))")
                    .font(Wonder.body(19, .heavy)).foregroundStyle(Wonder.ink)
                if let d = trial {
                    Text("\(d)-day free trial").font(Wonder.body(16, .heavy)).foregroundStyle(Enamel.magenta[1])
                }
            }
            .padding(.horizontal, 22).padding(.vertical, 20).padding(.top, quarterly ? 14 : 0)
            .frame(maxWidth: .infinity, alignment: .leading)
            .enamel(quarterly ? Enamel.mint : Enamel.lavender, corner: 34, depth: isOn ? 12 : 8, selected: isOn)
            .overlay(alignment: .top) { if quarterly { GoldRibbon(text: "BEST VALUE").offset(y: -16) } }
            .overlay(alignment: .topTrailing) {
                if quarterly, let pct = store.savingsPercent { GoldMedallion(top: "SAVE", big: "\(pct)%", size: 84).offset(x: 10, y: -24) }
            }
            .scaleEffect(isOn ? 1.03 : 1)
            .animation(.spring(response: 0.3, dampingFraction: 0.65), value: isOn)
        }
        .buttonStyle(.plain)
        .padding(.top, quarterly ? 18 : 0)
        .accessibilityLabel(quarterly ? "Three month plan, best value, \(p.displayPrice)" + (store.savingsPercent.map { ", save about \($0) percent compared with 13 weeks of the weekly plan" } ?? "") + (trial.map { ", \($0)-day free trial" } ?? "")
                                      : "Weekly plan, \(p.displayPrice) every week")
        .accessibilityAddTraits(isOn ? .isSelected : [])
    }

    private var cta: String {
        guard let p = chosen else { return "Plans unavailable" }
        let trial = p.id == store.quarterly?.id ? store.quarterlyTrialDays : nil
        return EntitlementRules.callToAction(trialDays: trial, price: p.displayPrice, period: Store.periodText(p.subscription?.subscriptionPeriod))
    }

    private func terms(for p: Product) -> some View {
        let trial = p.id == store.quarterly?.id ? store.quarterlyTrialDays : nil
        return Text(EntitlementRules.renewalTerms(planName: "OOPSY Premium", price: p.displayPrice,
                                                  period: Store.periodText(p.subscription?.subscriptionPeriod), trialDays: trial))
            .font(Wonder.body(14, .semibold)).foregroundStyle(Wonder.ink).multilineTextAlignment(.center)
            .padding(16).enamel(Enamel.lavender.map { $0.opacity(0.95) }, corner: 22, depth: 5)
    }

    private var links: some View {
        HStack(spacing: 18) {
            Button("Restore purchases") { Task { await store.restore() } }
            Button("Terms of Use") { openURL(SubscriptionConfig.termsURL) }
            if let privacy = SubscriptionConfig.privacyPolicyURL { Button("Privacy Policy") { openURL(privacy) } }
        }
        .font(Wonder.body(15, .heavy)).foregroundStyle(Wonder.ink)
        .padding(.horizontal, 18).padding(.vertical, 10).enamel(Enamel.mint, corner: 22, depth: 5).padding(.bottom, 8)
    }
}

// MARK: Processing (Oopsy's wand) and outcomes

struct ProcessingView: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    var body: some View {
        ZStack {
            WonderBackdrop(open: 1, tint: 2, showToys: false)
            VStack(spacing: 22) {
                ZStack {
                    SwirlingStars().frame(width: 300, height: 300)
                    OopsyMascot(pose: .front).frame(height: 230)
                    MagicWand().frame(width: 110, height: 110).offset(x: 110, y: -40)
                }
                Text("Asking the App Store…").font(Wonder.display(26)).foregroundStyle(.white)
                Text("Please follow the steps on screen.").font(Wonder.body(16)).foregroundStyle(.white.opacity(0.85))
            }
        }
        .onAppear { Sfx.sparkle() }
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Waiting for the App Store")
    }
}

private struct MagicWand: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var wave = false
    var body: some View {
        ZStack(alignment: .topTrailing) {
            Capsule().fill(LinearGradient(colors: [Wonder.violet, Wonder.lilac], startPoint: .bottom, endPoint: .top))
                .frame(width: 10, height: 90).rotationEffect(.degrees(40), anchor: .bottom).offset(x: -30, y: 10)
            ToyShapeView(shape: .star).fill(Wonder.gold).frame(width: 40, height: 40).shadow(color: Wonder.gold, radius: 10)
        }
        .rotationEffect(.degrees(wave ? 18 : -14), anchor: .bottomLeading)
        .onAppear {
            guard !Wonder.calm(reduceMotion) else { return }
            withAnimation(.easeInOut(duration: 0.5).repeatForever(autoreverses: true)) { wave = true }
        }
    }
}

private struct SwirlingStars: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let t = Wonder.calm(reduceMotion) ? 0 : ctx.date.timeIntervalSinceReferenceDate
            Canvas { c, size in
                for i in 0..<14 {
                    let a = t * 1.4 + Double(i) * .pi * 2 / 14, r = size.width * (0.32 + 0.1 * sin(t + Double(i)))
                    let p = CGPoint(x: size.width / 2 + cos(a) * r, y: size.height / 2 + sin(a) * r * 0.8)
                    let col: [Color] = [Wonder.gold, .white, Wonder.mint, Wonder.lilac]
                    c.fill(ToyShapeView(shape: .star).path(in: CGRect(x: p.x - 9, y: p.y - 9, width: 18, height: 18)), with: .color(col[i % 4]))
                }
            }
        }
        .accessibilityHidden(true)
    }
}

struct OutcomeView: View {
    let state: Store.PurchaseState
    let onDone: (_ activated: Bool) -> Void
    let onBack: () -> Void

    var body: some View {
        switch state {
        case .activated(let celebrate):
            if celebrate { CelebrationView { onDone(true) } } else { ActivatedQuietlyView { onDone(true) } }
        case .pending:
            message(title: "Waiting for approval", text: "The purchase needs a grown-up's approval (for example Ask to Buy). Games stay locked until it is approved; OOPSY unlocks by itself when it is.",
                    primary: ("OK", { onDone(false) }), secondary: nil)
        case .failed(let why):
            message(title: "That didn't work", text: why, primary: ("Try again", onBack), secondary: ("Not now", { onDone(false) }))
        default:
            Color.clear.onAppear(perform: onBack)
        }
    }

    private func message(title: String, text: String, primary: (String, () -> Void), secondary: (String, () -> Void)?) -> some View {
        ZStack {
            WonderBackdrop(open: 1, tint: 1, showToys: false)
            VStack(spacing: 20) {
                OopsyMascot(pose: .peek).frame(height: 180)
                Text(title).font(Wonder.display(30)).foregroundStyle(.white)
                Text(text).font(Wonder.body(17)).foregroundStyle(.white.opacity(0.92)).multilineTextAlignment(.center).frame(maxWidth: 520)
                WonderButton(title: primary.0, action: primary.1)
                if let s = secondary { WonderButton(title: s.0, primary: false, action: s.1) }
            }
            .padding(24)
        }
    }
}

private struct ActivatedQuietlyView: View {
    let onDone: () -> Void
    var body: some View {
        Color.clear.onAppear(perform: onDone)
    }
}

/// The Oopsy Wiggle: only after a NEW verified activation. Rainbow confetti, giggles, optional name greeting, then the
/// doors. Under Reduce Motion the dance and falling confetti become a still, sparkly frame.
struct CelebrationView: View {
    let onDone: () -> Void
    @State private var start = Date()
    @State private var showButton = false
    private var name: String? { LearningProfile.load()?.nickname }

    var body: some View {
        ZStack {
            WonderBackdrop(open: 1, tint: 0, showToys: true)
            RainbowConfetti(start: start).ignoresSafeArea()
            VStack(spacing: 18) {
                Spacer()
                OopsyMascot(pose: .front, dancing: true).frame(height: 300)
                WonderHeadline(lead: name.map { "Hooray, \($0)!" } ?? "Hooray!", accent: "Let's play!", size: 38)
                Spacer()
                if showButton { WonderButton(title: "Open the doors") { onDone() }.transition(.opacity).padding(.bottom, 30) }
            }
            .padding(24)
        }
        .onAppear {
            start = Date()
            Sfx.tada()
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { Sfx.giggle() }
            if name != nil || !VoiceLibrary.shared.playIfRecorded("oopsy.hooray") { FunnyVoice.shared.line(name.map { "Hooray, \($0)! Let's play!" } ?? "Hooray! Let's play!", as: .oopsy) }   // a name is always device speech
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.2) { withAnimation { showButton = true } }
        }
    }
}

/// Shown instead of any game when there is no active plan (covers deep links and launch arguments too).
struct LockedGameView: View {
    var body: some View {
        ZStack {
            WonderBackdrop(open: 1, tint: 1, showToys: false)
            VStack(spacing: 18) {
                OopsyMascot(pose: .peek).frame(height: 190)
                Text("This game is locked").font(Wonder.display(30)).foregroundStyle(.white)
                Text("Ask a grown-up to unlock OOPSY.").font(Wonder.body(18)).foregroundStyle(.white.opacity(0.9))
                WonderButton(title: "Back") { AppNav.shared.home() }
            }
            .padding(24)
        }
    }
}

/// A small pill for grown-ups, shown only while OOPSY is locked. A 3-second hold, then the maths gate, then plans.
struct GrownUpUnlockPill: View {
    let onOpen: () -> Void
    @State private var holding = false
    var body: some View {
        HStack(spacing: 8) {
            Image(systemName: "lock.fill")
            Text("Grown-ups: hold to unlock").font(Wonder.body(15, .bold))
        }
        .foregroundStyle(.white)
        .padding(.horizontal, 16).padding(.vertical, 11)
        .background(Capsule().fill(Wonder.violet.opacity(0.85)).overlay(Capsule().stroke(.white.opacity(0.6), lineWidth: 1.5)))
        .scaleEffect(holding ? 0.94 : 1)
        .onLongPressGesture(minimumDuration: 3, maximumDistance: 40, perform: onOpen, onPressingChanged: { p in withAnimation { holding = p } })
        .accessibilityLabel("Grown-ups: unlock OOPSY")
        .accessibilityHint("Touch and hold for three seconds, then answer a question.")
        .accessibilityAction { onOpen() }
    }
}
