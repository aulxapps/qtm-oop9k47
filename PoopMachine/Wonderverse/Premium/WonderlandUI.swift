import SwiftUI
import UIKit

/// Visual language of the first-launch and premium screens: a soft 3D toy wonderland drawn in code (layered
/// gradients, glossy tiles, parallax clouds and stars) plus the Oopsy cutouts. Rich turquoise, mint, lilac, coral,
/// candy blue and gold; no cream backgrounds. Every moving part stops under Reduce Motion.
enum Wonder {
    static let deepTeal = Color(red: 0.04, green: 0.42, blue: 0.50)
    static let turquoise = Color(red: 0.10, green: 0.70, blue: 0.74)
    static let mint = Color(red: 0.50, green: 0.90, blue: 0.76)
    static let lilac = Color(red: 0.70, green: 0.58, blue: 0.98)
    static let violet = Color(red: 0.40, green: 0.27, blue: 0.74)
    static let coral = Color(red: 1.00, green: 0.55, blue: 0.48)
    static let candyBlue = Color(red: 0.42, green: 0.74, blue: 1.00)
    static let gold = Color(red: 1.00, green: 0.80, blue: 0.30)
    static let ink = Color(red: 0.20, green: 0.10, blue: 0.36)     // dark plum for text on light chips

    static func display(_ size: CGFloat) -> Font { .system(size: size, weight: .heavy, design: .rounded) }
    static func body(_ size: CGFloat, _ w: Font.Weight = .semibold) -> Font { .system(size: size, weight: w, design: .rounded) }

    /// True when motion should be still: the system setting or OOPSY's own calm-motion switch.
    static func calm(_ reduceMotion: Bool) -> Bool { reduceMotion || CalmMotion.enabled }
}

/// Full-bleed animated wonderland: gradient sky, a rainbow that opens, drifting clouds at three depths, twinkling
/// stars and floating ABC / 123 / shape toys. `open` (0…1) draws the rainbow; `tint` shifts the sky per scene.
struct WonderBackdrop: View {
    var open: CGFloat = 1
    var tint: Int = 0
    var showToys = true
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private var sky: [Color] {
        switch tint % 3 {
        case 0: return [Wonder.turquoise, Wonder.deepTeal.blend(with: Wonder.lilac, by: 0.4), Wonder.lilac]
        case 1: return [Wonder.violet, Wonder.lilac.opacity(0.95), Wonder.turquoise]
        default: return [Wonder.deepTeal, Wonder.candyBlue, Wonder.lilac]
        }
    }

    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let t = Wonder.calm(reduceMotion) ? 0 : ctx.date.timeIntervalSinceReferenceDate
            GeometryReader { g in
                let w = g.size.width, h = g.size.height
                ZStack {
                    LinearGradient(colors: sky, startPoint: .top, endPoint: .bottom)
                    RadialGradient(colors: [Wonder.gold.opacity(0.35), .clear], center: .init(x: 0.5, y: 0.42), startRadius: 4, endRadius: max(w, h) * 0.55)
                    Stars(t: t).allowsHitTesting(false)
                    Rainbow(progress: open)
                        .frame(width: min(w, h * 0.8) * 1.15, height: min(w, h * 0.8) * 1.15)
                        .position(x: w / 2, y: h * 0.62)
                    RainbowFalls(t: t).frame(width: w * 0.16, height: h * 0.9).position(x: w * 0.06, y: h * 0.55)
                    RainbowFalls(t: t + 1.3).frame(width: w * 0.16, height: h * 0.9).position(x: w * 0.94, y: h * 0.55)
                    ForEach(0..<3, id: \.self) { layer in
                        Clouds(t: t, layer: layer, width: w).position(x: w / 2, y: h * (0.18 + 0.27 * Double(layer)))
                    }
                    if showToys { FloatingToys(t: t, size: g.size) }
                    LinearGradient(colors: [.clear, Wonder.deepTeal.opacity(0.55)], startPoint: .center, endPoint: .bottom)
                }
            }
        }
        .ignoresSafeArea()
        .accessibilityHidden(true)
    }
}

struct Rainbow: View {
    var progress: CGFloat
    var body: some View {
        let bands: [Color] = [Wonder.coral, Wonder.gold, Wonder.mint, Wonder.candyBlue, Wonder.lilac]
        ZStack {
            ForEach(bands.indices, id: \.self) { i in
                Circle()
                    .trim(from: 0.5 + 0.25 * (1 - progress), to: 1 - 0.25 * (1 - progress))
                    .stroke(LinearGradient(colors: [bands[i].opacity(0.95), bands[i].opacity(0.7)], startPoint: .top, endPoint: .bottom),
                            style: StrokeStyle(lineWidth: 18, lineCap: .round))
                    .padding(CGFloat(i) * 17)
                    .shadow(color: bands[i].opacity(0.6), radius: 8)
            }
        }
    }
}

private struct Stars: View {
    let t: TimeInterval
    var body: some View {
        Canvas { c, size in
            for i in 0..<34 {
                let x = Double((i * 73) % 100) / 100 * size.width, y = Double((i * 37) % 60) / 100 * size.height
                let tw = 0.45 + 0.55 * (0.5 + 0.5 * sin(t * (1.2 + Double(i % 5) * 0.3) + Double(i)))
                let r = 1.6 + Double(i % 3) * 1.2
                c.fill(Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)), with: .color(.white.opacity(tw)))
                if i % 6 == 0 {
                    var p = Path(); p.move(to: CGPoint(x: x - r * 3, y: y)); p.addLine(to: CGPoint(x: x + r * 3, y: y))
                    p.move(to: CGPoint(x: x, y: y - r * 3)); p.addLine(to: CGPoint(x: x, y: y + r * 3))
                    c.stroke(p, with: .color(Wonder.gold.opacity(tw * 0.8)), lineWidth: 1.2)
                }
            }
        }
    }
}

/// Soft rainbow waterfalls tumbling down the sides of the sky, with drifting sparkle streaks.
private struct RainbowFalls: View {
    let t: TimeInterval
    var body: some View {
        Canvas { c, size in
            let bands: [Color] = [Wonder.coral, Wonder.gold, Wonder.mint, Wonder.candyBlue, Wonder.lilac]
            let bw = size.width / CGFloat(bands.count)
            for (i, col) in bands.enumerated() {
                let r = CGRect(x: CGFloat(i) * bw, y: 0, width: bw + 1, height: size.height)
                c.fill(Path(roundedRect: r, cornerRadius: bw / 2), with: .linearGradient(Gradient(colors: [col.opacity(0.0), col.opacity(0.75), col.opacity(0.35)]),
                                                                                       startPoint: CGPoint(x: 0, y: 0), endPoint: CGPoint(x: 0, y: size.height)))
                for k in 0..<4 {
                    let y = (t * 120 + Double(k) * Double(size.height) / 4 + Double(i) * 37).truncatingRemainder(dividingBy: Double(size.height))
                    c.fill(Path(roundedRect: CGRect(x: r.minX + bw * 0.3, y: y, width: bw * 0.4, height: 26), cornerRadius: bw * 0.2), with: .color(.white.opacity(0.45)))
                }
            }
        }
        .blur(radius: 1.2)
        .mask(LinearGradient(colors: [.clear, .black, .black, .clear], startPoint: .top, endPoint: .bottom))
    }
}

private struct Clouds: View {
    static let pink = Color(red: 1.0, green: 0.80, blue: 0.90)
    let t: TimeInterval; let layer: Int; let width: CGFloat
    var body: some View {
        let speed = 6.0 + Double(layer) * 7, scale = 0.7 + 0.25 * Double(layer)
        let shift = CGFloat((t * speed).truncatingRemainder(dividingBy: Double(width + 300))) - 150
        HStack(spacing: width * 0.35) {
            ForEach(0..<3, id: \.self) { _ in
                ZStack {
                    Capsule().fill(LinearGradient(colors: [.white, Self.pink], startPoint: .top, endPoint: .bottom)).frame(width: 150 * scale, height: 46 * scale)
                    Circle().fill(LinearGradient(colors: [.white, Self.pink], startPoint: .top, endPoint: .bottom)).frame(width: 70 * scale).offset(x: -20 * scale, y: -18 * scale)
                    Circle().fill(LinearGradient(colors: [.white, Self.pink], startPoint: .top, endPoint: .bottom)).frame(width: 52 * scale).offset(x: 28 * scale, y: -12 * scale)
                }
                .blur(radius: CGFloat(2 - layer) * 1.5)
                .opacity(0.55 + 0.15 * Double(layer))
            }
        }
        .offset(x: shift - width * 0.4)
    }
}

/// Glossy toy tiles (letters, numbers, shapes) drifting gently: an example of what children learn, not a game.
struct FloatingToys: View {
    let t: TimeInterval; let size: CGSize
    private static let items: [(String?, ToyShape?, Color, CGFloat, CGFloat)] = [
        ("A", nil, Wonder.coral, 0.12, 0.30), ("B", nil, Wonder.candyBlue, 0.86, 0.26), ("C", nil, Wonder.mint, 0.80, 0.70),
        ("1", nil, Wonder.gold, 0.18, 0.72), ("2", nil, Wonder.lilac, 0.90, 0.48), ("3", nil, Wonder.coral, 0.08, 0.52),
        (nil, .star, Wonder.gold, 0.30, 0.14), (nil, .circle, Wonder.mint, 0.70, 0.12), (nil, .triangle, Wonder.candyBlue, 0.25, 0.88),
        (nil, .heart, Wonder.coral, 0.74, 0.88),
    ]
    var body: some View {
        let side = min(size.width, size.height) * 0.12
        ForEach(Self.items.indices, id: \.self) { i in
            let it = Self.items[i]
            let bob = CGFloat(sin(t * 0.9 + Double(i) * 1.3)) * side * 0.18
            let tilt = Angle.degrees(sin(t * 0.6 + Double(i)) * 8)
            ToyTile(glyph: it.0, shape: it.1, color: it.2, side: side)
                .rotationEffect(tilt)
                .position(x: size.width * it.3, y: size.height * it.4 + bob)
        }
    }
}

enum ToyShape { case star, circle, triangle, heart }

struct ToyTile: View {
    let glyph: String?; let shape: ToyShape?; let color: Color; let side: CGFloat
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: side * 0.28)
                .fill(LinearGradient(colors: [color.opacity(1), color.opacity(0.72)], startPoint: .topLeading, endPoint: .bottomTrailing))
                .overlay(RoundedRectangle(cornerRadius: side * 0.28).stroke(.white.opacity(0.55), lineWidth: side * 0.04))
                .overlay(alignment: .topLeading) {
                    Capsule().fill(.white.opacity(0.45)).frame(width: side * 0.45, height: side * 0.12).offset(x: side * 0.14, y: side * 0.12)
                }
                .shadow(color: .black.opacity(0.22), radius: side * 0.08, x: 0, y: side * 0.08)
            if let g = glyph {
                Text(g).font(Wonder.display(side * 0.62)).foregroundStyle(.white).shadow(color: .black.opacity(0.2), radius: 2, y: 2)
            } else if let s = shape {
                ToyShapeView(shape: s).fill(.white).frame(width: side * 0.55, height: side * 0.55).shadow(color: .black.opacity(0.15), radius: 2, y: 2)
            }
        }
        .frame(width: side, height: side)
    }
}

struct ToyShapeView: Shape {
    let shape: ToyShape
    func path(in r: CGRect) -> Path {
        var p = Path()
        switch shape {
        case .circle: p.addEllipse(in: r)
        case .triangle: p.move(to: CGPoint(x: r.midX, y: r.minY)); p.addLine(to: CGPoint(x: r.maxX, y: r.maxY)); p.addLine(to: CGPoint(x: r.minX, y: r.maxY)); p.closeSubpath()
        case .star:
            for k in 0..<10 {
                let a = Double(k) * .pi / 5 - .pi / 2, rad = (k % 2 == 0 ? 0.5 : 0.22) * r.width
                let pt = CGPoint(x: r.midX + CGFloat(cos(a)) * rad, y: r.midY + CGFloat(sin(a)) * rad)
                k == 0 ? p.move(to: pt) : p.addLine(to: pt)
            }
            p.closeSubpath()
        case .heart:
            p.move(to: CGPoint(x: r.midX, y: r.maxY))
            p.addCurve(to: CGPoint(x: r.minX, y: r.minY + r.height * 0.3), control1: CGPoint(x: r.midX - r.width * 0.1, y: r.maxY - r.height * 0.2), control2: CGPoint(x: r.minX, y: r.midY))
            p.addArc(center: CGPoint(x: r.minX + r.width * 0.25, y: r.minY + r.height * 0.3), radius: r.width * 0.25, startAngle: .degrees(180), endAngle: .degrees(0), clockwise: false)
            p.addArc(center: CGPoint(x: r.maxX - r.width * 0.25, y: r.minY + r.height * 0.3), radius: r.width * 0.25, startAngle: .degrees(180), endAngle: .degrees(0), clockwise: false)
            p.addCurve(to: CGPoint(x: r.midX, y: r.maxY), control1: CGPoint(x: r.maxX, y: r.midY), control2: CGPoint(x: r.midX + r.width * 0.1, y: r.maxY - r.height * 0.2))
        }
        return p
    }
}

/// Oopsy, alive: breathes, blinks every few seconds, waves (peek pose) or wiggle-dances (full body).
struct OopsyMascot: View {
    enum Pose { case peek, front }
    var pose: Pose = .peek
    var waving = false
    var dancing = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let t = Wonder.calm(reduceMotion) ? 0 : ctx.date.timeIntervalSinceReferenceDate
            let blink = !Wonder.calm(reduceMotion) && MascotState.isBlinking(at: t)              // natural single + double blinks
            let waveUp = waving && !Wonder.calm(reduceMotion) && t.truncatingRemainder(dividingBy: 1.1) < 0.55
            let breath = 1 + 0.015 * CGFloat(sin(t * 2 * .pi / 2.4))
            let wiggle = dancing && !Wonder.calm(reduceMotion) ? sin(t * 9) * 9 : 0
            let hop = dancing && !Wonder.calm(reduceMotion) ? abs(sin(t * 4.5)) * 18 : 0
            Group {
                if let img = ArtLoader.image(frameName(blink: blink, waveUp: waveUp)) {
                    Image(uiImage: img).resizable().scaledToFit()
                } else {
                    Circle().fill(Wonder.lilac)             // never shipped: the art is bundled
                }
            }
            .scaleEffect(x: 1, y: breath, anchor: .bottom)
            .rotationEffect(.degrees(wiggle), anchor: .bottom)
            .offset(y: -hop)
            .shadow(color: .black.opacity(0.18), radius: 10, y: 8)
        }
        .accessibilityElement()
        .accessibilityLabel(dancing ? "Oopsy is dancing" : (waving ? "Oopsy waves hello" : "Oopsy"))
    }

    private func frameName(blink: Bool, waveUp: Bool) -> String {
        switch pose {
        case .front: return blink ? "onb_oopsy_reference_front_blink" : "onb_oopsy_reference_front"
        case .peek: return waveUp ? "onb_oopsy_peek_wave" : (blink ? "onb_oopsy_peek_blink" : "onb_oopsy_peek")
        }
    }
}

/// Rainbow confetti and stars, falling once. Under Reduce Motion: a still sparkle frame instead.
struct RainbowConfetti: View {
    let start: Date
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    private static let colors: [Color] = [Wonder.coral, Wonder.gold, Wonder.mint, Wonder.candyBlue, Wonder.lilac, .white]
    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 40, paused: Wonder.calm(reduceMotion))) { ctx in
            let e = Wonder.calm(reduceMotion) ? 0.9 : ctx.date.timeIntervalSince(start)
            Canvas { c, size in
                for i in 0..<90 {
                    let seed = Double(i)
                    let x = (seed * 61).truncatingRemainder(dividingBy: 100) / 100 * size.width + CGFloat(sin(e * 2 + seed)) * 20
                    let y = -20 + (e * (160 + (seed * 13).truncatingRemainder(dividingBy: 140))) - (seed * 7).truncatingRemainder(dividingBy: 200)
                    guard y < size.height + 20 else { continue }
                    let col = Self.colors[i % Self.colors.count]
                    var ctx2 = c; ctx2.translateBy(x: x, y: y); ctx2.rotate(by: .radians(e * 3 + seed))
                    if i % 4 == 0 { ctx2.fill(ToyShapeView(shape: .star).path(in: CGRect(x: -7, y: -7, width: 14, height: 14)), with: .color(col)) }
                    else { ctx2.fill(Path(roundedRect: CGRect(x: -5, y: -3, width: 10, height: 6), cornerRadius: 2), with: .color(col)) }
                }
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }
}

/// Big dimensional button from the shared design system: primary = raised magenta enamel, secondary = mint enamel.
struct WonderButton: View {
    let title: String
    var primary = true
    var enabled = true
    let action: () -> Void
    var body: some View {
        Button {
            Haptics.tap(); action()
        } label: {
            Text(title).lineLimit(1).minimumScaleFactor(0.7)
        }
        .buttonStyle(RaisedButtonStyle(face: primary ? Enamel.magenta : Enamel.mint, depth: primary ? 9 : 6))
        .disabled(!enabled)
        .opacity(enabled ? 1 : 0.5)
        .accessibilityLabel(title)
    }
}

/// Headline with a shimmering gold accent word, sized to the window (iPhone, iPad, split view).
struct WonderHeadline: View {
    let lead: String
    let accent: String
    var size: CGFloat = 40
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var glow = false
    var body: some View {
        VStack(spacing: 4) {
            Text(lead).font(Wonder.display(size)).foregroundStyle(.white)
            Text(accent).font(Wonder.display(size * 1.08))
                .foregroundStyle(LinearGradient(colors: [Wonder.gold, .white, Wonder.gold], startPoint: .leading, endPoint: .trailing))
                .scaleEffect(glow ? 1.04 : 1)
                .shadow(color: Wonder.gold.opacity(glow ? 0.7 : 0.3), radius: glow ? 14 : 6)
        }
        .multilineTextAlignment(.center)
        .minimumScaleFactor(0.6)
        .shadow(color: .black.opacity(0.25), radius: 6, y: 3)
        .accessibilityElement(children: .combine)
        .onAppear {
            guard !Wonder.calm(reduceMotion) else { return }
            withAnimation(.easeInOut(duration: 1.6).repeatForever(autoreverses: true)) { glow = true }
        }
    }
}

/// Step dots for the parent-guided questions.
struct StepDots: View {
    let count: Int; let current: Int
    var body: some View {
        HStack(spacing: 8) {
            ForEach(0..<count, id: \.self) { i in
                Capsule().fill(i == current ? Wonder.gold : .white.opacity(i < current ? 0.8 : 0.35))
                    .frame(width: i == current ? 26 : 10, height: 10)
            }
        }
        .animation(.spring(response: 0.35, dampingFraction: 0.8), value: current)
        .accessibilityElement()
        .accessibilityLabel("Step \(current + 1) of \(count)")
    }
}
