import SwiftUI
import UIKit

/// The Oopsy home (owner direction 5 Dec 2026, made the home for everyone 11 Dec 2026): a bright garden, Oopsy peeking between two big arched doors.
/// Tapping a door swings its leaf open on the hinge, then the view moves forward through the doorway (about 1.4 s,
/// gentle easing; under Reduce Motion a short cross-fade instead), says the welcome and opens that world's library.
/// The home for every child; the old playroom home is shown only with `-devGames YES -devClassicHome YES`.
struct OopsyHomeView: View {
    static let leafSeconds = 0.6, moveDelay = 0.45, moveSeconds = 0.9, calmSeconds = 0.35
    static var totalSeconds: Double { CalmMotion.enabled ? calmSeconds + 0.05 : moveDelay + moveSeconds + 0.05 }
    var body: some View {
        if let plate = OopsyPlate.image { OopsyPlateHome(plate: plate) } else { OopsyDrawnHome() }   // the owner's full scene first
    }
}

/// Stand-in used only until the owner's full homepage plate is bundled.
struct OopsyDrawnHome: View {
    @State private var opening: OopsyDoor?
    @State private var leaf: CGFloat = 0          // 0 closed … 1 open
    @State private var zoom: CGFloat = 1
    @State private var veil: Double = 0
    @State private var cycle = OopsyMomentCycle()
    @State private var moment: OopsyMoment?
    @State private var reactTick = 0

    private typealias T = OopsyHomeView

    var body: some View {
        GeometryReader { geo in
            let L = OopsyHomeLayout.compute(width: geo.size.width, height: geo.size.height,
                                            top: SafeArea.top, bottom: SafeArea.bottom, leading: SafeArea.leading, trailing: SafeArea.trailing)
            let anchor = opening.map { d in UnitPoint(x: L.door(d).midX / max(1, geo.size.width), y: L.door(d).midY / max(1, geo.size.height)) } ?? .center
            ZStack(alignment: .topLeading) {
                // Everything the "camera" moves through.
                ZStack(alignment: .topLeading) {
                    OopsyGardenBackground()
                        .frame(width: geo.size.width, height: geo.size.height)
                    OopsyMascotView(moment: moment, tick: reactTick)
                        .frame(width: L.oopsy.width, height: L.oopsy.height)
                        .position(x: L.oopsy.midX, y: L.oopsy.midY)
                        .contentShape(Rectangle())
                        .onTapGesture { react() }
                        .accessibilityElement()
                        .accessibilityLabel("Oopsy")
                        .accessibilityHint("Tap to make Oopsy laugh.")
                        .accessibilityAddTraits(.isButton)
                        .accessibilityAction { react() }
                        .accessibilityIdentifier("oopsy.mascot")
                    ForEach(OopsyDoor.allCases) { d in
                        OopsyDoorView(door: d, open: opening == d ? leaf : 0) { enter(d) }
                            .frame(width: L.door(d).width, height: L.door(d).height)
                            .position(x: L.door(d).midX, y: L.door(d).midY)
                            .disabled(opening != nil)                       // no double taps while a door opens
                    }
                }
                .scaleEffect(zoom, anchor: anchor)
                // Grown-ups and settings stay put in the corners; both go through the existing parental gate.
                OopsyGateButton(symbol: "person.2.fill", label: "Grown-ups", id: "oopsy.grownups")
                    .frame(width: L.grownUps.width, height: L.grownUps.height)
                    .position(x: L.grownUps.midX, y: L.grownUps.midY)
                OopsyGateButton(symbol: "gearshape.fill", label: "Settings", id: "oopsy.settings")
                    .frame(width: L.settings.width, height: L.settings.height)
                    .position(x: L.settings.midX, y: L.settings.midY)
                Group {
                    if let logo = ArtLoader.image("oopsy_logo") {
                        Image(uiImage: logo).resizable().scaledToFit()              // painted wordmark, once approved
                            .accessibilityLabel("\(OopsyBrand.appName). \(OopsyBrand.tagline)")
                    } else {
                        titleText
                    }
                }
                .frame(width: L.title.width, height: L.title.height)
                .position(x: L.title.midX, y: L.title.midY)
                .accessibilityAddTraits(.isHeader)
                Color.white.opacity(veil).allowsHitTesting(false)
            }
        }
        .ignoresSafeArea()
        .onAppear {
            opening = nil; leaf = 0; zoom = 1; veil = 0
            if !Self.greeted {                                     // jingle and greeting once per launch
                Self.greeted = true
                OopsyAudio.shared.play(.homeJingle)
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.4) { OopsyAudio.shared.play(.homeGreeting) }
            }
        }
    }
    private static var greeted = false

    private var titleText: some View {
        VStack(spacing: 2) {
            Text(OopsyBrand.appName)
                .font(.system(.title2, design: .rounded).weight(.heavy))
                .foregroundStyle(Color(red: 0.42, green: 0.25, blue: 0.70))
            Text(OopsyBrand.tagline)
                .font(.system(.subheadline, design: .rounded).weight(.bold))
                .foregroundStyle(Color(red: 0.86, green: 0.48, blue: 0.20))
        }
        .lineLimit(1).minimumScaleFactor(0.5)
        .accessibilityElement(children: .combine)
    }

    private func react() {
        guard opening == nil else { return }
        let m = cycle.next(); moment = m; reactTick += 1
        Haptics.tap()
        OopsyAudio.shared.playMoment(m)      // a funny sound or the giggle (sound effects switch)
        if OopsyAudio.allowed(.voice) { OopsyAudio.shared.stopVoice(); Phonics.shared.say(m.line) }
    }

    private func enter(_ d: OopsyDoor) {
        guard opening == nil else { return }
        opening = d
        Haptics.tap()
        OopsyAudio.shared.play(d == .fun ? .funDoor : .learningDoor)   // boing and giggle / magical chime
        let done = { OopsyWelcome.shared.show(d); AppNav.shared.open(d.world) }
        if CalmMotion.enabled {
            withAnimation(.easeInOut(duration: T.calmSeconds)) { veil = 1 }
            DispatchQueue.main.asyncAfter(deadline: .now() + T.calmSeconds + 0.05, execute: done)
        } else {
            withAnimation(.easeInOut(duration: T.leafSeconds)) { leaf = 1 }
            DispatchQueue.main.asyncAfter(deadline: .now() + T.moveDelay) {
                withAnimation(.easeIn(duration: T.moveSeconds)) { zoom = 3.4; veil = 0.85 }
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + T.moveDelay + T.moveSeconds + 0.05, execute: done)
        }
    }
}

/// The welcome said and shown once the child walks through a door. The heading never takes touches, so the
/// library's back button always works straight away.
final class OopsyWelcome: ObservableObject {
    static let shared = OopsyWelcome()
    @Published private(set) var heading: String?
    private var token = 0

    static func line(_ d: OopsyDoor) -> String { d.welcome }

    func show(_ d: OopsyDoor) {
        let text = Self.line(d)
        token += 1; let mine = token
        withAnimation(.easeOut(duration: 0.3)) { heading = text }
        OopsyAudio.shared.play(d == .fun ? .welcomeFun : .welcomeLearning)   // follows the voice switch; never overlaps
        UIAccessibility.post(notification: .announcement, argument: text)
        DispatchQueue.main.asyncAfter(deadline: .now() + 3.5) { [weak self] in
            guard let self, self.token == mine else { return }
            withAnimation(.easeIn(duration: 0.4)) { self.heading = nil }
        }
    }
}

struct OopsyWelcomeBanner: View {
    @ObservedObject private var welcome = OopsyWelcome.shared
    var body: some View {
        VStack {
            if let h = welcome.heading {
                Text(h)
                    .font(.system(.title3, design: .rounded).weight(.heavy))
                    .foregroundStyle(Color(red: 0.42, green: 0.25, blue: 0.70))
                    .multilineTextAlignment(.center)
                    .padding(.horizontal, 20).padding(.vertical, 10)
                    .background(Capsule().fill(Color.white.opacity(0.92)))
                    .padding(.top, SafeArea.top + 76)
                    .padding(.horizontal, 24)
                    .accessibilityAddTraits(.isHeader)
                    .accessibilityIdentifier("oopsy.welcome")
                    .transition(.move(edge: .top).combined(with: .opacity))
            }
            Spacer()
        }
        .allowsHitTesting(false)
    }
}

// MARK: - Pieces (drawn stand-ins until the painted layers in docs/OOPSY_HOME.md arrive)

struct OopsyArch: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path(); let rad = r.width / 2
        p.move(to: CGPoint(x: r.minX, y: r.maxY))
        p.addLine(to: CGPoint(x: r.minX, y: r.minY + rad))
        p.addArc(center: CGPoint(x: r.midX, y: r.minY + rad), radius: rad, startAngle: .degrees(180), endAngle: .degrees(0), clockwise: false)
        p.addLine(to: CGPoint(x: r.maxX, y: r.maxY))
        p.closeSubpath(); return p
    }
}

struct OopsyDoorView: View {
    let door: OopsyDoor
    let open: CGFloat
    let action: () -> Void

    private var colours: [Color] {
        door == .fun ? [Color(red: 1.0, green: 0.74, blue: 0.30), Color(red: 0.96, green: 0.55, blue: 0.22)]
                     : [Color(red: 0.55, green: 0.80, blue: 0.98), Color(red: 0.36, green: 0.62, blue: 0.93)]
    }

    var body: some View {
        Button(action: action) {
            GeometryReader { g in
                let w = g.size.width, h = g.size.height
                ZStack {
                    // Frame (stays put), the warm doorway behind the leaf, then the leaf on its hinge.
                    layer(door.frameArt) { OopsyArch().fill(Color(red: 1.0, green: 0.84, blue: 0.42)) }
                    layer(door.interiorArt) {
                        OopsyArch().fill(RadialGradient(colors: [.white, Color(red: 1.0, green: 0.93, blue: 0.75)], center: .center, startRadius: 2, endRadius: w))
                            .padding(w * 0.07)
                    }
                    layer(door.leafArt) {
                        ZStack {
                            OopsyArch().fill(LinearGradient(colors: colours, startPoint: .top, endPoint: .bottom))
                            VStack(spacing: h * 0.03) {
                                if door == .fun {
                                    Image(systemName: door.symbol).font(.system(size: w * 0.30, weight: .bold))
                                    Image(systemName: "play.fill").font(.system(size: w * 0.14, weight: .bold))
                                } else {
                                    Image(systemName: door.symbol).font(.system(size: w * 0.28, weight: .bold))
                                    Text("ABC 123").font(.system(size: w * 0.12, weight: .heavy, design: .rounded))
                                }
                                Text(door.title).font(.system(size: w * 0.15, weight: .heavy, design: .rounded))
                                    .lineLimit(1).minimumScaleFactor(0.5)
                            }
                            .foregroundStyle(.white)
                            .shadow(color: Color(red: 0.42, green: 0.25, blue: 0.70).opacity(0.35), radius: 2, y: 1)
                            .padding(.top, h * 0.12)
                        }
                        .padding(w * 0.07)
                    }
                    .rotation3DEffect(.degrees(Double(open) * (door == .fun ? -78 : 78)), axis: (x: 0, y: 1, z: 0),
                                      anchor: door == .fun ? .leading : .trailing, perspective: 0.55)
                }
                .frame(width: w, height: h)
            }
            .contentShape(OopsyArch())
        }
        .buttonStyle(OopsyPressStyle())
        .accessibilityLabel(door.label)
        .accessibilityHint(door.hint)
        .accessibilityIdentifier("oopsy.door.\(door.rawValue)")
    }

    @ViewBuilder private func layer<Fallback: View>(_ art: String, @ViewBuilder fallback: () -> Fallback) -> some View {
        if let img = ArtLoader.image(art) { Image(uiImage: img).resizable().scaledToFit() } else { fallback() }
    }
}

struct OopsyPressStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed && !CalmMotion.enabled ? 0.96 : 1)
            .animation(.easeOut(duration: 0.12), value: configuration.isPressed)
    }
}

/// Press and hold for three seconds, like the existing grown-ups button; then the existing parental gate opens.
struct OopsyGateButton: View {
    let symbol: String
    let label: String
    let id: String
    /// Over the owner's painted button: only the hold ring shows (while held), the painting stays visible.
    var painted: Bool = false
    @State private var progress: CGFloat = 0
    @State private var pressing = false

    var body: some View {
        ZStack {
            if !painted {
                Circle().fill(Color.white.opacity(0.75)).frame(width: 46, height: 46)
                Image(systemName: symbol).font(.system(size: 18, weight: .semibold))
                    .foregroundStyle(Color(red: 0.42, green: 0.25, blue: 0.70))
            }
            Circle().trim(from: 0, to: progress)
                .stroke(Color(red: 0.42, green: 0.25, blue: 0.70), style: StrokeStyle(lineWidth: 4, lineCap: .round))
                .rotationEffect(.degrees(-90)).frame(width: painted ? nil : 46, height: painted ? nil : 46)
                .padding(painted ? 4 : 0)
        }
        .contentShape(Rectangle())
        .opacity(painted ? 1 : (pressing ? 1 : 0.8))
        .onLongPressGesture(minimumDuration: 3, maximumDistance: 40) {
            progress = 0
            Haptics.success()
            NotificationCenter.default.post(name: .wonderOpenParentGate, object: nil)
        } onPressingChanged: { isPressing in
            pressing = isPressing
            if isPressing { withAnimation(.linear(duration: 3)) { progress = 1 } } else { withAnimation(.easeOut(duration: 0.2)) { progress = 0 } }
        }
        .accessibilityLabel(label)
        .accessibilityHint("For grown-ups: press and hold for three seconds.")
        .accessibilityIdentifier(id)
    }
}

struct OopsyGardenBackground: View {
    var body: some View {
        if let img = ArtLoader.image("oopsy_home_bg") {
            Image(uiImage: img).resizable().scaledToFill()
        } else {
            GeometryReader { g in
                let w = g.size.width, h = g.size.height
                ZStack {
                    LinearGradient(colors: [Color(red: 0.62, green: 0.85, blue: 1.0), Color(red: 0.93, green: 0.97, blue: 1.0)], startPoint: .top, endPoint: .center)
                    Ellipse().fill(Color(red: 0.62, green: 0.86, blue: 0.62)).frame(width: w * 1.6, height: h * 0.7).position(x: w * 0.2, y: h * 0.98)
                    Ellipse().fill(Color(red: 0.55, green: 0.82, blue: 0.58)).frame(width: w * 1.5, height: h * 0.6).position(x: w * 0.9, y: h * 1.02)
                    ForEach(0..<9, id: \.self) { i in
                        let c: [Color] = [Color(red: 1.0, green: 0.70, blue: 0.80), Color(red: 1.0, green: 0.85, blue: 0.35), Color(red: 0.80, green: 0.70, blue: 1.0)]
                        Circle().fill(c[i % 3]).frame(width: 18, height: 18)
                            .position(x: w * CGFloat(0.06 + Double(i) * 0.11), y: h * CGFloat(0.88 + 0.04 * sin(Double(i) * 1.7)))
                    }
                }
            }
        }
    }
}

/// Oopsy, drawn until the painted layers arrive: fluffy purple, big blue eyes, golden horns, amber goggles.
struct OopsyMascotView: View {
    let moment: OopsyMoment?
    let tick: Int
    @State private var bounce: CGFloat = 0
    @State private var turn: Double = 0
    @State private var grow: CGFloat = 1

    var body: some View {
        GeometryReader { g in
            let s = min(g.size.width, g.size.height)
            ZStack {
                if let img = ArtLoader.image("oopsy_peek") {
                    Image(uiImage: img).resizable().scaledToFit()
                } else {
                    drawn(s)
                }
                if let prop = moment?.prop {
                    Text(prop).font(.system(size: s * 0.28)).offset(y: -s * 0.44)
                }
            }
            .frame(width: g.size.width, height: g.size.height)
            .offset(y: bounce)
            .rotationEffect(.degrees(turn))
            .scaleEffect(grow)
        }
        .onChange(of: tick) { _, _ in play(moment?.motion.calm ?? .hop) }
    }

    private func drawn(_ s: CGFloat) -> some View {
        let purple = Color(red: 0.66, green: 0.42, blue: 0.92), gold = Color(red: 1.0, green: 0.80, blue: 0.25), amber = Color(red: 0.93, green: 0.58, blue: 0.20)
        return ZStack {
            ForEach([-1.0, 1.0], id: \.self) { side in                        // golden horns
                Capsule().fill(gold).frame(width: s * 0.12, height: s * 0.26).rotationEffect(.degrees(side * 25)).offset(x: side * s * 0.25, y: -s * 0.33)
            }
            Circle().fill(purple).frame(width: s * 0.8, height: s * 0.8).offset(y: s * 0.06)       // fluffy round body
            ForEach([-1.0, 1.0], id: \.self) { side in
                ZStack {                                                        // big blue eyes
                    Circle().fill(.white).frame(width: s * 0.2, height: s * 0.2)
                    Circle().fill(Color(red: 0.30, green: 0.55, blue: 0.95)).frame(width: s * 0.12, height: s * 0.12)
                    Circle().fill(.white).frame(width: s * 0.04, height: s * 0.04).offset(x: -s * 0.02, y: -s * 0.02)
                }
                .offset(x: side * s * 0.13, y: s * 0.0)
            }
            Capsule().fill(amber).frame(width: s * 0.56, height: s * 0.08).offset(y: -s * 0.2)     // goggles strap
            ForEach([-1.0, 1.0], id: \.self) { side in
                Circle().strokeBorder(amber, lineWidth: s * 0.03).background(Circle().fill(Color(red: 1.0, green: 0.86, blue: 0.55)))
                    .frame(width: s * 0.17, height: s * 0.17).offset(x: side * s * 0.11, y: -s * 0.2)
            }
            Capsule().fill(Color(red: 0.98, green: 0.62, blue: 0.72)).frame(width: s * 0.16, height: s * 0.07).offset(y: s * 0.17)   // smile
        }
    }

    private func play(_ m: OopsyMotion) {
        switch m {
        case .bounce, .hop:
            withAnimation(.easeOut(duration: 0.18)) { bounce = m == .hop ? -6 : -18 }
            withAnimation(.easeIn(duration: 0.22).delay(0.18)) { bounce = 0 }
        case .wiggle:
            withAnimation(.easeInOut(duration: 0.15).repeatCount(4, autoreverses: true)) { turn = 8 }
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.62) { withAnimation(.easeOut(duration: 0.1)) { turn = 0 } }
        case .pulse:
            withAnimation(.easeOut(duration: 0.15)) { grow = 1.12 }
            withAnimation(.spring(response: 0.3, dampingFraction: 0.5).delay(0.15)) { grow = 1 }
        case .tumble:
            withAnimation(.easeInOut(duration: 0.7)) { turn = 360 }
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.72) { turn = 0 }
        case .tilt:
            withAnimation(.easeOut(duration: 0.2)) { turn = -14 }
            withAnimation(.easeInOut(duration: 0.3).delay(0.9)) { turn = 0 }
        }
    }
}
