import SwiftUI

/// First launch: three wonderland welcome scenes → parent-guided questions (age, optional nickname, interests, skill)
/// → a real "preparing your world" moment built from the answers → the grown-up gate and OOPSY Premium. Shown once;
/// closing the paywall leaves the app locked (no free games). Everything stays on this device.
struct OnboardingFlow: View {
    static let doneKey = "oopsyOnboardingDone"
    static var isDone: Bool { UserDefaults.standard.bool(forKey: doneKey) }

    enum Step: Int, CaseIterable { case welcome1, welcome2, welcome3, age, nickname, interests, stage, world, premium }
    let onFinish: () -> Void

    @State private var step: Step = .welcome1
    @State private var profile = LearningProfile.load() ?? LearningProfile()
    @State private var nickname = ""
    @State private var react = 0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        ZStack {
            if step == .premium {
                PremiumFlow(startAtGate: true) { _ in finish() }.transition(.opacity)
            } else {
                WonderBackdrop(open: rainbowOpen, tint: step.rawValue % 3, showToys: step.rawValue <= Step.welcome3.rawValue)
                content.transition(.asymmetric(insertion: .move(edge: .trailing).combined(with: .opacity), removal: .opacity))
                    .id(step)
            }
        }
        .animation(Wonder.calm(reduceMotion) ? .none : .spring(response: 0.55, dampingFraction: 0.86), value: step)
        .onAppear { if !VoiceLibrary.shared.playIfRecorded("oopsy.hello") { FunnyVoice.shared.line("Hi! I'm Oopsy!", as: .oopsy) } }
    }

    private var rainbowOpen: CGFloat { step == .welcome1 ? 1 : 1 }

    @ViewBuilder private var content: some View {
        switch step {
        case .welcome1: OnboardingWelcomeScene(lead: "Little minds.", accent: "Big wonders.", example: .mascot, next: "Next", go: next)
        case .welcome2: OnboardingWelcomeScene(lead: "Turn curiosity", accent: "into confidence.", example: .learning, next: "Next", go: next)
        case .welcome3: OnboardingWelcomeScene(lead: "A whole new world", accent: "awaits.", example: .doors, next: "Let's set up", go: next)
        case .age: QuestionScaffold(step: 0, title: "How old is your little one?", subtitle: "For a grown-up to answer.", react: react, back: back, skip: nil, canContinue: true, go: next) {
            AgePicker(age: $profile.age) { bump() }
        }
        case .nickname: QuestionScaffold(step: 1, title: "What should Oopsy call them?", subtitle: "Optional. Saved only on this device.", react: react, back: back, skip: { nickname = ""; next() }, canContinue: true, go: next) {
            NicknameField(text: $nickname)
        }
        case .interests: QuestionScaffold(step: 2, title: "What do they love?", subtitle: "Pick as many as you like.", react: react, back: back, skip: { profile.interests = []; next() }, canContinue: true, go: next) {
            InterestPicker(selected: $profile.interests) { bump() }
        }
        case .stage: QuestionScaffold(step: 3, title: "Where are they now?", subtitle: "We'll start at the right level.", react: react, back: back, skip: nil, canContinue: true, go: next) {
            StagePicker(stage: $profile.stage) { bump() }
        }
        case .world: PreparedWorldView(profile: profile, go: next)
        case .premium: EmptyView()
        }
    }

    private func bump() { react += 1; Sfx.pop(); Haptics.tap() }

    private func next() {
        Sfx.sparkle()
        if step == .nickname {
            profile.nickname = LearningProfile.clean(nickname)
            // One source of truth for the name used in greetings and praise (on this device only, erasable in settings)
            if let n = profile.nickname, ChildName.save(n) { UserDefaults.standard.set(true, forKey: ChildName.remarksKey) }
            else { ChildName.clear() }
        }
        if step == .stage { profile.save() }                           // saved before the world is prepared
        if let n = Step(rawValue: step.rawValue + 1) { step = n }
    }
    private func back() { if let p = Step(rawValue: step.rawValue - 1) { step = p } }

    private func finish() {
        UserDefaults.standard.set(true, forKey: Self.doneKey)
        onFinish()
    }
}

// MARK: Welcome scenes

private enum WelcomeExample { case mascot, learning, doors }

private struct OnboardingWelcomeScene: View {
    let lead: String, accent: String
    let example: WelcomeExample
    let next: String
    let go: () -> Void
    var body: some View {
        GeometryReader { g in
            let wide = g.size.width > g.size.height
            VStack(spacing: 16) {
                Spacer(minLength: 8)
                illustration.frame(maxHeight: g.size.height * (wide ? 0.46 : 0.42))
                WonderHeadline(lead: lead, accent: accent, size: min(46, g.size.width * 0.085))
                Spacer(minLength: 8)
                WonderButton(title: next, action: go).padding(.horizontal, 28).padding(.bottom, 26)
            }
            .frame(width: g.size.width, height: g.size.height)
        }
    }

    @ViewBuilder private var illustration: some View {
        switch example {
        case .mascot: VStack(spacing: 4) { MarshmallowLogo(size: 64); OopsyMascot(pose: .peek, waving: true) }
        case .learning: LearningExamples()
        case .doors: DoorsPreview()
        }
    }
}

/// Visual examples of what is learned (pictures, not a playable demo).
private struct LearningExamples: View {
    var body: some View {
        HStack(spacing: 18) {
            example(tile: ToyTile(glyph: "A", shape: nil, color: Wonder.coral, side: 84), art: "obj_apple", word: "apple")
            example(tile: ToyTile(glyph: "3", shape: nil, color: Wonder.candyBlue, side: 84), art: "obj_star", word: "three stars")
            example(tile: ToyTile(glyph: nil, shape: .triangle, color: Wonder.mint, side: 84), art: nil, word: "triangle")
        }
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Examples: A for apple, three stars, a triangle")
    }
    private func example(tile: ToyTile, art: String?, word: String) -> some View {
        VStack(spacing: 10) {
            tile
            ZStack {
                Circle().fill(.white.opacity(0.22)).frame(width: 96, height: 96)
                if let a = art, let img = ArtLoader.image(a) { Image(uiImage: img).resizable().scaledToFit().frame(width: 76, height: 76) }
                else { ToyShapeView(shape: .triangle).fill(Wonder.gold).frame(width: 60, height: 54) }
            }
            Text(word).font(Wonder.body(16, .bold)).foregroundStyle(.white)
        }
    }
}

private struct DoorsPreview: View {
    var body: some View {
        HStack(spacing: 20) {
            door("oopsy_doorway_fun", "FUN")
            door("oopsy_doorway_learning", "LEARN")
        }
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Two doors: FUN and LEARN")
    }
    private func door(_ art: String, _ label: String) -> some View {
        VStack(spacing: 8) {
            if let img = ArtLoader.image(art) { Image(uiImage: img).resizable().scaledToFit().shadow(color: .black.opacity(0.25), radius: 10, y: 8) }
            Text(label).font(Wonder.display(22)).foregroundStyle(.white)
        }
    }
}

// MARK: Questions

private struct QuestionScaffold<Content: View>: View {
    let step: Int, title: String, subtitle: String, react: Int
    let back: () -> Void
    let skip: (() -> Void)?
    let canContinue: Bool
    let go: () -> Void
    @ViewBuilder let content: () -> Content
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        VStack(spacing: 14) {
            HStack {
                Button(action: back) { Image(systemName: "chevron.left").font(.title3.weight(.bold)).frame(width: 44, height: 44) }
                    .foregroundStyle(.white).accessibilityLabel("Back")
                Spacer()
                StepDots(count: 4, current: step)
                Spacer()
                if let s = skip { Button("Skip", action: s).font(Wonder.body(17, .bold)).foregroundStyle(.white).frame(minWidth: 44, minHeight: 44) }
                else { Color.clear.frame(width: 44, height: 44) }
            }
            .padding(.horizontal, 16)
            OopsyMascot(pose: .peek).frame(height: 96)
                .scaleEffect(Wonder.calm(reduceMotion) ? 1 : (react % 2 == 0 ? 1 : 1.08))
                .animation(.spring(response: 0.3, dampingFraction: 0.45), value: react)
            Text(title).font(Wonder.display(30)).foregroundStyle(.white).multilineTextAlignment(.center).minimumScaleFactor(0.7)
                .shadow(color: Wonder.violet, radius: 0, y: 3).shadow(color: .black.opacity(0.3), radius: 6, y: 4)
            Text(subtitle).font(Wonder.body(17, .bold)).foregroundStyle(.white).shadow(color: .black.opacity(0.35), radius: 3, y: 2)
            ScrollView { content().padding(.horizontal, 20).padding(.vertical, 8) }
            WonderButton(title: "Continue", enabled: canContinue, action: go).padding(.horizontal, 28).padding(.bottom, 22)
        }
        .frame(maxWidth: 760)
    }
}

/// A large illustrated choice: a glossy toy on a bright glass card.
private struct ChoiceCard: View {
    let title: String
    var detail: String? = nil
    let isOn: Bool
    let art: AnyView
    let action: () -> Void
    var body: some View {
        Button(action: action) {
            VStack(spacing: 8) {
                art.frame(height: 76)
                Text(title).font(Wonder.body(19, .heavy)).foregroundStyle(Wonder.ink).multilineTextAlignment(.center)
                if let d = detail { Text(d).font(Wonder.body(14)).foregroundStyle(Wonder.ink.opacity(0.75)).multilineTextAlignment(.center) }
            }
            .padding(16).frame(maxWidth: .infinity, minHeight: 150)
            .enamel(isOn ? Enamel.mint : Enamel.lavender, corner: 30, depth: isOn ? 12 : 8, selected: isOn)
            .overlay(alignment: .topTrailing) {
                if isOn { Image(systemName: "checkmark.circle.fill").font(.title2).foregroundStyle(Enamel.magenta[1]).padding(10) }
            }
            .scaleEffect(isOn ? 1.03 : 1)
        }
        .buttonStyle(.plain)
        .accessibilityLabel(title + (detail.map { ", " + $0 } ?? ""))
        .accessibilityAddTraits(isOn ? [.isButton, .isSelected] : .isButton)
    }
}

private let grid = [GridItem(.adaptive(minimum: 150, maximum: 260), spacing: 14)]

/// Age: 3D birthday balloons with dancing friends. Tapping a balloon only selects the age.
private struct AgePicker: View {
    @Binding var age: Int?
    let reacted: () -> Void
    @State private var other = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    private let faces = [Enamel.coral, Enamel.gold, Enamel.mint, Enamel.sky]
    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let t = Wonder.calm(reduceMotion) ? 0 : ctx.date.timeIntervalSinceReferenceDate
            VStack(spacing: 6) {
                HStack(alignment: .bottom, spacing: 12) {
                    ForEach(Array(LearningProfile.ages), id: \.self) { a in
                        Button { other = false; age = a; reacted() } label: { Balloon3D(label: "\(a)", face: faces[a - 2], selected: age == a && !other, t: t) }
                            .buttonStyle(.plain)
                            .accessibilityLabel("\(a) years old").accessibilityAddTraits(age == a && !other ? .isSelected : [])
                    }
                }
                HStack(alignment: .bottom) {
                    DancingCharacter(art: "panda_wave").frame(height: 120)
                    Spacer()
                    Button { other = true; age = nil; reacted() } label: {
                        Text("Another age").font(Wonder.body(18, .heavy)).foregroundStyle(Wonder.ink)
                            .padding(.horizontal, 22).padding(.vertical, 14).enamel(other ? Enamel.mint : Enamel.lavender, corner: 24, depth: 7, selected: other)
                    }
                    .buttonStyle(.plain).accessibilityAddTraits(other ? .isSelected : [])
                    Spacer()
                    DancingCharacter(art: "obj_dinosaur", phase: 0.7).frame(height: 120)
                }
            }
        }
        .onAppear { if age == nil && !other { age = 3 } }
    }
}

/// Optional nickname: the bunny holds up a magical nameplate. Stored only on this device.
private struct NicknameField: View {
    @Binding var text: String
    @FocusState private var focused: Bool
    var body: some View {
        VStack(spacing: -18) {
            DancingCharacter(art: "obj_bunny").frame(height: 150).zIndex(1)
            VStack(spacing: 10) {
                HStack(spacing: 6) {
                    ToyShapeView(shape: .star).fill(Enamel.gold[1]).frame(width: 18, height: 18)
                    Text("NAMEPLATE").font(Wonder.body(13, .black)).kerning(1.5).foregroundStyle(Wonder.violet)
                    ToyShapeView(shape: .star).fill(Enamel.gold[1]).frame(width: 18, height: 18)
                }
                TextField("Nickname (optional)", text: $text)
                    .font(Wonder.display(28)).multilineTextAlignment(.center)
                    .textInputAutocapitalization(.words).autocorrectionDisabled().textContentType(.nickname)
                    .focused($focused).foregroundStyle(Wonder.ink)
                    .padding(14).enamel([.white, Enamel.lavender[0]], corner: 22, depth: 5)
                    .onChange(of: text) { _, v in if v.count > 16 { text = String(v.prefix(16)) } }
            }
            .padding(22).padding(.top, 12)
            .enamel(Enamel.gold, corner: 34, depth: 12)
            Text("Only used for friendly greetings. Never shared, never uploaded.")
                .font(Wonder.body(15, .bold)).foregroundStyle(.white).shadow(color: .black.opacity(0.35), radius: 3, y: 2).padding(.top, 30)
        }
        .frame(maxWidth: 480)
    }
}

private struct InterestPicker: View {
    @Binding var selected: Set<LearningProfile.Interest>
    let reacted: () -> Void
    var body: some View {
        VStack(spacing: 8) {
        HStack { DancingCharacter(art: "panda_laugh").frame(height: 90); Spacer(); DancingCharacter(art: "obj_dinosaur", phase: 1.1).frame(height: 90) }
        LazyVGrid(columns: grid, spacing: 18) {
            ForEach(LearningProfile.Interest.allCases) { i in
                ChoiceCard(title: i.title, isOn: selected.contains(i), art: AnyView(art(i))) {
                    if selected.contains(i) { selected.remove(i) } else { selected.insert(i) }
                    reacted()
                }
            }
        }
        }
    }
    @ViewBuilder private func art(_ i: LearningProfile.Interest) -> some View {
        switch i {
        case .lettersWords: HStack(spacing: -12) { ToyTile(glyph: "A", shape: nil, color: Wonder.coral, side: 58); ToyTile(glyph: "b", shape: nil, color: Wonder.candyBlue, side: 58).offset(y: 10) }
        case .numbersShapes: HStack(spacing: -12) { ToyTile(glyph: "1", shape: nil, color: Wonder.gold, side: 58); ToyTile(glyph: nil, shape: .triangle, color: Wonder.mint, side: 58).offset(y: 10) }
        case .creativity: orb("paintpalette.fill", Enamel.coral)
        case .memoryProblems: orb("puzzlepiece.extension.fill", Enamel.lavender)
        }
    }
    /// A sculpted toy: a glossy enamel puck with the toy's shape pressed into it.
    private func orb(_ symbol: String, _ c: [Color]) -> some View {
        ZStack {
            Circle().fill(Enamel.darker(c)).offset(y: 6).frame(width: 74, height: 74)
            Circle().fill(RadialGradient(colors: c, center: .topLeading, startRadius: 2, endRadius: 60)).frame(width: 74, height: 74)
                .overlay(Circle().inset(by: 4).stroke(LinearGradient(colors: [.white.opacity(0.85), .clear], startPoint: .top, endPoint: .center), lineWidth: 4))
            Image(systemName: symbol).font(.system(size: 32, weight: .black)).foregroundStyle(.white).shadow(color: Enamel.darker(c), radius: 0, y: 2)
        }
        .shadow(color: .black.opacity(0.2), radius: 5, y: 6)
    }
}

/// Skill level: three 3D stepping stones, each a little higher. Oopsy hops onto the chosen one.
private struct StagePicker: View {
    @Binding var stage: LearningProfile.Stage
    let reacted: () -> Void
    private let faces = [Enamel.mint, Enamel.sky, Enamel.lavender]
    var body: some View {
        HStack(alignment: .bottom, spacing: 14) {
            ForEach(Array(LearningProfile.Stage.allCases.enumerated()), id: \.element.id) { k, s in
                Button { stage = s; reacted() } label: {
                    VStack(spacing: 6) {
                        if stage == s { OopsyMascot(pose: .front).frame(height: 90).transition(.scale.combined(with: .opacity)) }
                        else { Color.clear.frame(height: 90) }
                        Text(s.title).font(Wonder.body(18, .heavy)).foregroundStyle(.white).shadow(color: .black.opacity(0.35), radius: 3, y: 2)
                        Text(s.detail).font(Wonder.body(13, .bold)).foregroundStyle(.white.opacity(0.95)).multilineTextAlignment(.center)
                            .shadow(color: .black.opacity(0.35), radius: 3, y: 2).frame(height: 36)
                        SteppingStone(face: faces[k], height: CGFloat(20 + k * 34), selected: stage == s).frame(height: CGFloat(76 + k * 34))
                    }
                    .frame(maxWidth: 220)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("\(s.title), \(s.detail)").accessibilityAddTraits(stage == s ? .isSelected : [])
            }
        }
        .animation(.spring(response: 0.4, dampingFraction: 0.6), value: stage)
    }
}

// MARK: Prepared world

/// A real, short transition: the picks below are computed from the answers (and only from games this child can see),
/// then revealed one by one. No progress bar, no pretend loading.
private struct PreparedWorldView: View {
    let profile: LearningProfile
    let go: () -> Void
    @State private var shown = 0
    @State private var start = Date()
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    private var picks: [CatalogEntry] { Recommender.picks(from: Recommender.visibleEntries(), profile: profile, limit: 4) }

    var body: some View {
        ZStack {
        RainbowConfetti(start: start).ignoresSafeArea()
        VStack(spacing: 18) {
            Spacer(minLength: 10)
            ZStack {
                RainbowPortal().frame(width: 300, height: 300)
                OopsyMascot(pose: .front, dancing: true).frame(height: 190)
                DancingCharacter(art: "panda_laugh").frame(height: 100).offset(x: -150, y: 70)
                DancingCharacter(art: "obj_bunny", phase: 0.5).frame(height: 100).offset(x: 150, y: 70)
            }
            WonderHeadline(lead: profile.nickname.map { "\($0)'s world" } ?? "Your world", accent: "is ready!", size: 36)
            Text("Picked for these answers").font(Wonder.body(17)).foregroundStyle(.white.opacity(0.9))
            VStack(spacing: 10) {
                ForEach(Array(picks.enumerated()), id: \.element.id) { i, e in
                    if i < shown {
                        HStack(spacing: 12) {
                            Circle().fill(e.world == .learn ? Wonder.mint : Wonder.coral).frame(width: 14, height: 14)
                            Text(e.title).font(Wonder.body(19, .bold)).foregroundStyle(Wonder.ink)
                            Spacer()
                            Text(e.world.title).font(Wonder.body(13, .heavy)).foregroundStyle(Wonder.violet)
                        }
                        .padding(.horizontal, 18).padding(.vertical, 12)
                        .enamel(e.world == .learn ? Enamel.mint : Enamel.lavender, corner: 26, depth: 6)
                        .transition(.scale.combined(with: .opacity))
                    }
                }
            }
            .frame(maxWidth: 520).padding(.horizontal, 24)
            Spacer(minLength: 10)
            WonderButton(title: "Through the portal", enabled: shown >= picks.count, action: go).padding(.horizontal, 28).padding(.bottom, 24)
        }
        }
        .onAppear {
            if Wonder.calm(reduceMotion) { shown = picks.count; return }
            for k in 0..<picks.count {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.35 + Double(k) * 0.35) {
                    withAnimation(.spring(response: 0.4, dampingFraction: 0.7)) { shown = k + 1 }; Sfx.chime(80 + k * 3)
                }
            }
        }
        .accessibilityElement(children: .contain)
    }
}
