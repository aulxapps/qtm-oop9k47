import SwiftUI
import UIKit

/// The owner's full homepage scene as one square plate (owner correction, 5 Dec 2026: "make exactly the same as with
/// glowing lights and stars"). Every interactive spot is measured on the 1254 px plate, so the transparent touch areas
/// sit exactly over the painted doors and buttons. Mirrored by scripts/check_oopsy.py. Developer-only, pending review.
enum OopsyPlate {
    static let art = "oopsy_home_plate"
    static let size: CGFloat = 1254
    static let funDoor = CGRect(x: 190, y: 615, width: 355, height: 485)      // the painted FUN leaf (hinge on its left)
    static let learnDoor = CGRect(x: 710, y: 620, width: 350, height: 480)    // the painted LEARNING leaf (hinge on its right)
    static let funRim = CGRect(x: 160, y: 580, width: 415, height: 530)       // gold glowing rim around the FUN door
    static let learnRim = CGRect(x: 685, y: 590, width: 415, height: 520)     // cyan glowing rim around the LEARNING door
    static let funPlay = CGPoint(x: 375, y: 1015), learnPlay = CGPoint(x: 900, y: 1015), playRadius: CGFloat = 60
    static let grownUps = CGPoint(x: 82, y: 82), settings = CGPoint(x: 1172, y: 82), cornerRadius: CGFloat = 62
    static let oopsy = CGRect(x: 450, y: 240, width: 380, height: 360)
    /// Where the slow twinkling stars sit: open sky and grass, never over the wordmark, doors or Oopsy's face.
    static let stars: [CGPoint] = [CGPoint(x: 250, y: 160), CGPoint(x: 1010, y: 230), CGPoint(x: 170, y: 520), CGPoint(x: 1120, y: 470),
                                   CGPoint(x: 330, y: 300), CGPoint(x: 960, y: 360), CGPoint(x: 90, y: 1180), CGPoint(x: 1160, y: 1150)]

    static func door(_ d: OopsyDoor) -> CGRect { d == .fun ? funDoor : learnDoor }
    static func rim(_ d: OopsyDoor) -> CGRect { d == .fun ? funRim : learnRim }
    static func play(_ d: OopsyDoor) -> CGPoint { d == .fun ? funPlay : learnPlay }
    static func hingeLeading(_ d: OopsyDoor) -> Bool { d == .fun }

    static var image: UIImage? { ArtLoader.image(art) }
    /// The painted leaf cut out of the plate itself (see OopsyHomeComposition.leaf).
    static func leaf(_ d: OopsyDoor) -> UIImage? { OopsyHomeComposition.square.leaf(d) }
}

/// The plate home: the painted scene at rest, gentle breathing glow on the door rims and play buttons, a few slow
/// twinkling stars (static under Reduce Motion), transparent touch areas over the painted doors and corner buttons,
/// and the same 1.4 s hinge-and-forward entrance using the leaf cut from the plate.
struct OopsyPlateHome: View {
    let plate: UIImage
    @State private var opening: OopsyDoor?
    @State private var leaf: CGFloat = 0
    @State private var zoom: CGFloat = 1
    @State private var veil: Double = 0
    @State private var breathe = false
    @State private var cycle = OopsyMomentCycle()
    @State private var moment: OopsyMoment?
    private static var greeted = false

    var body: some View {
        GeometryReader { geo in
            let C = OopsyHomeComposition.pick(width: geo.size.width, height: geo.size.height)
            let L = OopsyPlateLayout.compute(width: geo.size.width, height: geo.size.height,
                                             top: SafeArea.top, bottom: SafeArea.bottom, leading: SafeArea.leading, trailing: SafeArea.trailing,
                                             composition: C)
            let art = C.image ?? plate
            let anchor = opening.map { d -> UnitPoint in let r = L.rect(C.door(d)); return UnitPoint(x: r.midX / max(1, geo.size.width), y: r.midY / max(1, geo.size.height)) } ?? .center
            ZStack(alignment: .topLeading) {
                ZStack(alignment: .topLeading) {
                    // The matching garden wherever the picture does not cover the window (sky above, lawn below, garden at the sides).
                    OopsyPlateExtension(plate: art, layout: L)
                        .frame(width: geo.size.width, height: geo.size.height).clipped()
                        .accessibilityHidden(true)
                    Image(uiImage: art).resizable()
                        .frame(width: L.size.width, height: L.size.height)
                        .modifier(OopsyFeather(layout: L))                                    // soft join with the garden
                        .position(x: L.frame.midX, y: L.frame.midY)
                        .accessibilityHidden(true)
                    ForEach(OopsyDoor.allCases) { d in glow(d, L) }
                    OopsyTwinkles(layout: L).allowsHitTesting(false).accessibilityHidden(true)
                    ForEach(OopsyDoor.allCases) { d in doorway(d, L) }
                    if let p = moment?.prop {
                        let r = L.rect(C.oopsy)
                        Text(p).font(.system(size: r.width * 0.3)).position(x: r.midX, y: r.minY + r.height * 0.08)
                            .allowsHitTesting(false).accessibilityHidden(true)
                    }
                    // Oopsy: a transparent touch area over the painted mascot.
                    let o = L.rect(C.oopsy)
                    Color.clear.contentShape(Rectangle())
                        .frame(width: o.width, height: o.height).position(x: o.midX, y: o.midY)
                        .onTapGesture { react() }
                        .accessibilityElement().accessibilityLabel("Oopsy").accessibilityHint("Tap to make Oopsy laugh.")
                        .accessibilityAddTraits(.isButton).accessibilityAction { react() }
                        .accessibilityIdentifier("oopsy.mascot")
                    // The two doors: transparent arch-shaped touch areas exactly over the painted doors.
                    ForEach(OopsyDoor.allCases) { d in
                        let r = L.rect(C.door(d))
                        Button { enter(d) } label: { Color.clear.contentShape(OopsyArch()) }
                            .buttonStyle(.plain)
                            .frame(width: r.width, height: r.height).position(x: r.midX, y: r.midY)
                            .disabled(opening != nil)                                 // no double taps while a door opens
                            .accessibilityLabel(d.label).accessibilityHint(d.hint)
                            .accessibilityIdentifier("oopsy.door.\(d.rawValue)")
                    }
                }
                .scaleEffect(zoom, anchor: anchor)
                // The painted corner buttons stay put: transparent 3-second-hold areas, then the existing parental gate.
                let g = L.corner(C.grownUps), s = L.corner(C.settings)
                OopsyGateButton(symbol: "person.2.fill", label: "Grown-ups", id: "oopsy.grownups", painted: true)
                    .frame(width: g.width, height: g.height).position(x: g.midX, y: g.midY)
                OopsyGateButton(symbol: "gearshape.fill", label: "Settings", id: "oopsy.settings", painted: true)
                    .frame(width: s.width, height: s.height).position(x: s.midX, y: s.midY)
                Color.clear.frame(width: 1, height: 1)
                    .accessibilityElement().accessibilityLabel("\(OopsyBrand.appName). \(OopsyBrand.tagline)").accessibilityAddTraits(.isHeader)
                Color.white.opacity(veil).allowsHitTesting(false)
            }
        }
        .ignoresSafeArea()
        .onAppear {
            opening = nil; leaf = 0; zoom = 1; veil = 0
            if !CalmMotion.enabled { withAnimation(.easeInOut(duration: 2.4).repeatForever(autoreverses: true)) { breathe = true } }
            if !Self.greeted {
                Self.greeted = true
                OopsyAudio.shared.play(.homeJingle)
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.4) { OopsyAudio.shared.play(.homeGreeting) }
            }
        }
    }

    /// Gentle steady breathing glow on the door rim and a white neon halo on the play button (no flashing).
    private func glow(_ d: OopsyDoor, _ L: OopsyPlateLayout) -> some View {
        let C = L.composition, rim = L.rect(C.rim(d)), p = L.point(C.play(d)), pr = C.playRadius * L.k
        let colour = d == .fun ? Color(red: 1.0, green: 0.78, blue: 0.25) : Color(red: 0.35, green: 0.90, blue: 1.0)
        let level = CalmMotion.enabled ? 0.45 : (breathe ? 0.65 : 0.3)
        return ZStack {
            OopsyArch().stroke(colour, lineWidth: max(3, 14 * L.k)).blur(radius: max(2, 18 * L.k))
                .frame(width: rim.width, height: rim.height).position(x: rim.midX, y: rim.midY)
            Circle().stroke(Color.white, lineWidth: max(2, 8 * L.k)).blur(radius: max(2, 10 * L.k))
                .frame(width: pr * 2.3, height: pr * 2.3).position(x: p.x, y: p.y)
        }
        .opacity(level)
        .blendMode(.screen)
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }

    /// While a door opens: the warm doorway behind it, and the painted leaf (cut from the plate) swinging on its hinge.
    @ViewBuilder private func doorway(_ d: OopsyDoor, _ L: OopsyPlateLayout) -> some View {
        if opening == d, let cut = L.composition.leaf(d) {
            let r = L.rect(L.composition.door(d))
            ZStack {
                if let inside = ArtLoader.image(d.interiorArt) {
                    Image(uiImage: inside).resizable().scaledToFill().frame(width: r.width, height: r.height).clipShape(OopsyArch())
                } else {
                    OopsyArch().fill(RadialGradient(colors: [.white, d == .fun ? Color(red: 1.0, green: 0.86, blue: 0.55) : Color(red: 0.70, green: 0.92, blue: 1.0)],
                                                    center: .center, startRadius: 2, endRadius: r.width))
                }
                Image(uiImage: cut).resizable().frame(width: r.width, height: r.height).clipShape(OopsyArch())
                    .rotation3DEffect(.degrees(Double(leaf) * (OopsyPlate.hingeLeading(d) ? -78 : 78)), axis: (x: 0, y: 1, z: 0),
                                      anchor: OopsyPlate.hingeLeading(d) ? .leading : .trailing, perspective: 0.55)
            }
            .frame(width: r.width, height: r.height).position(x: r.midX, y: r.midY)
            .allowsHitTesting(false).accessibilityHidden(true)
        }
    }

    private func react() {
        guard opening == nil else { return }
        let m = cycle.next(); moment = m
        Haptics.tap()
        OopsyAudio.shared.playMoment(m)
        if OopsyAudio.allowed(.voice) { OopsyAudio.shared.stopVoice(); Phonics.shared.say(m.line) }
        DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) { if moment == m { moment = nil } }
    }

    private func enter(_ d: OopsyDoor) {
        guard opening == nil else { return }
        opening = d
        Haptics.tap()
        OopsyAudio.shared.play(d == .fun ? .funDoor : .learningDoor)
        let done = { OopsyWelcome.shared.show(d); AppNav.shared.open(d.world) }
        if CalmMotion.enabled {
            withAnimation(.easeInOut(duration: OopsyHomeView.calmSeconds)) { veil = 1 }
            DispatchQueue.main.asyncAfter(deadline: .now() + OopsyHomeView.calmSeconds + 0.05, execute: done)
        } else {
            withAnimation(.easeInOut(duration: OopsyHomeView.leafSeconds)) { leaf = 1 }
            DispatchQueue.main.asyncAfter(deadline: .now() + OopsyHomeView.moveDelay) {
                withAnimation(.easeIn(duration: OopsyHomeView.moveSeconds)) { zoom = 3.4; veil = 0.85 }
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + OopsyHomeView.moveDelay + OopsyHomeView.moveSeconds + 0.05, execute: done)
        }
    }
}

/// A few small stars that slowly twinkle and drift (each 3-5 s, never flashing). Static under Reduce Motion.
struct OopsyTwinkles: View {
    let layout: OopsyPlateLayout
    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 15, paused: CalmMotion.enabled)) { tl in
            let t = CalmMotion.enabled ? 0 : tl.date.timeIntervalSinceReferenceDate
            ZStack(alignment: .topLeading) {
                ForEach(Array(layout.composition.stars.enumerated()), id: \.offset) { i, s in
                    let p = layout.point(s), period = 3.0 + Double(i % 3), phase = Double(i) * 1.3
                    let level = CalmMotion.enabled ? 0.55 : 0.25 + 0.6 * (0.5 + 0.5 * sin((t + phase) * 2 * .pi / period))
                    Image(systemName: "sparkle")
                        .font(.system(size: max(8, 26 * layout.k * (i % 2 == 0 ? 1 : 0.7)), weight: .bold))
                        .foregroundStyle(i % 2 == 0 ? Color(red: 1.0, green: 0.88, blue: 0.40) : .white)
                        .opacity(level)
                        .position(x: p.x, y: p.y + CGFloat(CalmMotion.enabled ? 0 : 4 * sin((t + phase) / period)) * layout.k * 3)
                }
            }
        }
    }
}

/// The matching garden around the picture wherever it does not cover the window: open sky and clouds above, lawn
/// and stepping stones below, the garden at the sides. Without the garden picture, blurred copies of the plate itself.
struct OopsyPlateExtension: View {
    let plate: UIImage
    let layout: OopsyPlateLayout
    var body: some View {
        let L = layout, W = L.window.width, H = L.window.height, F = L.frame
        ZStack(alignment: .topLeading) {
            if let garden = ArtLoader.image("oopsy_home_bg") {
                Image(uiImage: garden).resizable().scaledToFill().frame(width: W, height: H).clipped().blur(radius: 6)
                // Sky and lawn bands only where the picture spans the full width (tall windows); wide windows keep the
                // blurred garden at the sides, so no band ever crosses the margins.
                let spansWidth = F.minX <= 1 && F.maxX >= W - 1
                if spansWidth, F.minY > 1, let sky = OopsyGardenCrop.sky(garden) {
                    Image(uiImage: sky).resizable().scaledToFill().frame(width: W, height: F.minY + L.featherWidth).clipped()
                }
                if spansWidth, F.maxY < H - 1, let lawn = OopsyGardenCrop.lawn(garden) {
                    let h = H - F.maxY + L.featherWidth
                    Image(uiImage: lawn).resizable().scaledToFill().frame(width: W, height: h, alignment: .bottom).clipped()
                        .offset(y: H - h)
                }
            } else {
                Image(uiImage: plate).resizable().scaledToFill().frame(width: W, height: H).clipped().blur(radius: 40)
            }
            Color.white.opacity(0.10)
        }
        .frame(width: W, height: H, alignment: .topLeading)
    }
}

/// Fixed regions of the garden picture (fractions of its size): open sky without the tree house or rainbow, and the lawn.
enum OopsyGardenCrop {
    static let skyRegion = CGRect(x: 0.28, y: 0, width: 0.44, height: 0.30)
    static let lawnRegion = CGRect(x: 0, y: 0.66, width: 1, height: 0.34)
    private static var cache: [String: UIImage] = [:]
    static func sky(_ g: UIImage) -> UIImage? { crop(g, skyRegion, "sky") }
    static func lawn(_ g: UIImage) -> UIImage? { crop(g, lawnRegion, "lawn") }
    private static func crop(_ g: UIImage, _ r: CGRect, _ key: String) -> UIImage? {
        if let c = cache[key] { return c }
        guard let cg = g.cgImage else { return nil }
        let w = CGFloat(cg.width), h = CGFloat(cg.height)
        guard let cut = cg.cropping(to: CGRect(x: r.minX * w, y: r.minY * h, width: r.width * w, height: r.height * h)) else { return nil }
        let u = UIImage(cgImage: cut); cache[key] = u; return u
    }
}
