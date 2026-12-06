import SwiftUI
import UIKit

/// OOPSY dimensional design system (owner-approved premium 3D direction, 6 Dec 2026): thick rounded beveled enamel
/// slabs, a raised magenta call to action, gold ribbons and medallions, a glossy marshmallow logo. Every card, button,
/// question and library tile uses these pieces; nothing is a flat generic card. Pure SwiftUI (no images needed).
enum Enamel {
    static let mint = [Color(red: 0.70, green: 0.97, blue: 0.86), Color(red: 0.36, green: 0.84, blue: 0.70)]
    static let lavender = [Color(red: 0.88, green: 0.80, blue: 1.00), Color(red: 0.62, green: 0.50, blue: 0.95)]
    static let magenta = [Color(red: 1.00, green: 0.40, blue: 0.72), Color(red: 0.86, green: 0.12, blue: 0.56)]
    static let gold = [Color(red: 1.00, green: 0.93, blue: 0.55), Color(red: 0.96, green: 0.68, blue: 0.16)]
    static let sky = [Color(red: 0.62, green: 0.86, blue: 1.00), Color(red: 0.32, green: 0.62, blue: 0.98)]
    static let coral = [Color(red: 1.00, green: 0.74, blue: 0.64), Color(red: 0.98, green: 0.47, blue: 0.42)]
    static func darker(_ c: [Color]) -> Color { (c.last ?? .gray).opacity(1).blend(with: .black, by: 0.28) }
}

extension Color {
    /// Simple sRGB blend. Named `blend`, not `mix`: SwiftUI has `Color.mix(with:by:in:)` from iOS 18 only, which would be
    /// ambiguous or unavailable at our iOS 17 deployment target.
    func blend(with other: Color, by f: CGFloat) -> Color {
        let a = UIColor(self), b = UIColor(other)
        var r1: CGFloat = 0, g1: CGFloat = 0, b1: CGFloat = 0, a1: CGFloat = 0, r2: CGFloat = 0, g2: CGFloat = 0, b2: CGFloat = 0, a2: CGFloat = 0
        a.getRed(&r1, green: &g1, blue: &b1, alpha: &a1); b.getRed(&r2, green: &g2, blue: &b2, alpha: &a2)
        return Color(red: r1 + (r2 - r1) * f, green: g1 + (g2 - g1) * f, blue: b1 + (b2 - b1) * f, opacity: a1 + (a2 - a1) * f)
    }
}

/// A thick beveled enamel slab: extruded side, glossy face, inner top highlight, crisp rim, soft drop shadow.
struct EnamelSlab<S: InsettableShape>: View {
    let shape: S
    let face: [Color]
    var depth: CGFloat = 10
    var selected = false
    var body: some View {
        ZStack {
            shape.fill(Enamel.darker(face)).offset(y: depth)                                        // the side wall
            shape.fill(LinearGradient(colors: face, startPoint: .top, endPoint: .bottom))           // the face
            shape.inset(by: 5).stroke(LinearGradient(colors: [.white.opacity(0.85), .white.opacity(0)], startPoint: .top, endPoint: .center), lineWidth: 5)
            shape.stroke(selected ? Enamel.gold[1] : Color.white.opacity(0.75), lineWidth: selected ? 6 : 2.5)
        }
        .shadow(color: .black.opacity(0.28), radius: depth * 1.2, y: depth * 1.4)
    }
}

extension View {
    /// Puts the view on an enamel slab (rounded rectangle).
    func enamel(_ face: [Color], corner: CGFloat = 30, depth: CGFloat = 10, selected: Bool = false) -> some View {
        background(EnamelSlab(shape: RoundedRectangle(cornerRadius: corner, style: .continuous), face: face, depth: depth, selected: selected))
            .padding(.bottom, depth)
    }
}

/// The raised magenta call to action: presses down into its own side wall.
struct RaisedButtonStyle: ButtonStyle {
    var face: [Color] = Enamel.magenta
    var depth: CGFloat = 9
    func makeBody(configuration: Configuration) -> some View {
        let down = configuration.isPressed
        configuration.label
            .font(Wonder.body(22, .heavy))
            .foregroundStyle(.white)
            .shadow(color: Enamel.darker(face).opacity(0.9), radius: 0, x: 0, y: 2)
            .padding(.horizontal, 26).frame(maxWidth: 560).frame(minHeight: 64)
            .background {
                ZStack {
                    Capsule().fill(Enamel.darker(face)).offset(y: down ? 2 : depth)
                    Capsule().fill(LinearGradient(colors: face, startPoint: .top, endPoint: .bottom))
                    Capsule().inset(by: 5).stroke(LinearGradient(colors: [.white.opacity(0.8), .clear], startPoint: .top, endPoint: .center), lineWidth: 5)
                    Capsule().stroke(.white.opacity(0.8), lineWidth: 2.5)
                }
                .shadow(color: face[1].opacity(0.55), radius: down ? 4 : 16, y: down ? 2 : 10)
            }
            .offset(y: down ? depth - 2 : 0)
            .padding(.bottom, depth)
            .animation(.spring(response: 0.2, dampingFraction: 0.6), value: down)
    }
}

/// Gold folded ribbon ("BEST VALUE").
struct GoldRibbon: View {
    let text: String
    var body: some View {
        Text(text)
            .font(Wonder.body(15, .black)).kerning(1.2)
            .foregroundStyle(Color(red: 0.45, green: 0.25, blue: 0.02))
            .padding(.horizontal, 22).padding(.vertical, 8)
            .background {
                ZStack {
                    RibbonShape().fill(Color(red: 0.78, green: 0.48, blue: 0.06)).offset(y: 4)
                    RibbonShape().fill(LinearGradient(colors: Enamel.gold, startPoint: .top, endPoint: .bottom))
                    RibbonShape().stroke(.white.opacity(0.8), lineWidth: 1.5)
                }
                .shadow(color: .black.opacity(0.25), radius: 5, y: 4)
            }
            .accessibilityLabel(text.capitalized)
    }
}

struct RibbonShape: Shape {
    func path(in r: CGRect) -> Path {
        let n = r.height * 0.45
        var p = Path()
        p.move(to: CGPoint(x: r.minX, y: r.minY)); p.addLine(to: CGPoint(x: r.maxX, y: r.minY))
        p.addLine(to: CGPoint(x: r.maxX - n, y: r.midY)); p.addLine(to: CGPoint(x: r.maxX, y: r.maxY))
        p.addLine(to: CGPoint(x: r.minX, y: r.maxY)); p.addLine(to: CGPoint(x: r.minX + n, y: r.midY)); p.closeSubpath()
        return p
    }
}

/// Scalloped gold medallion ("SAVE 57%"). The number is computed from real StoreKit prices, never typed in.
struct GoldMedallion: View {
    let top: String, big: String
    var size: CGFloat = 92
    var body: some View {
        ZStack {
            Scallop().fill(Color(red: 0.78, green: 0.48, blue: 0.06)).offset(y: 4)
            Scallop().fill(RadialGradient(colors: Enamel.gold, center: .topLeading, startRadius: 4, endRadius: size))
            Scallop().stroke(.white.opacity(0.85), lineWidth: 2)
            Circle().stroke(Color(red: 0.85, green: 0.55, blue: 0.08).opacity(0.6), lineWidth: 2).padding(size * 0.14)
            VStack(spacing: -2) {
                Text(top).font(Wonder.body(size * 0.16, .black))
                Text(big).font(Wonder.display(size * 0.3))
            }
            .foregroundStyle(Color(red: 0.45, green: 0.25, blue: 0.02))
        }
        .frame(width: size, height: size)
        .rotationEffect(.degrees(-8))
        .shadow(color: .black.opacity(0.25), radius: 6, y: 5)
        .accessibilityElement().accessibilityLabel("\(top) \(big)")
    }
}

struct Scallop: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path(); let n = 16
        for k in 0...(n * 2) {
            let a = Double(k) * .pi / Double(n) - .pi / 2, rad = (k % 2 == 0 ? 0.5 : 0.44) * r.width
            let pt = CGPoint(x: r.midX + CGFloat(cos(a)) * rad, y: r.midY + CGFloat(sin(a)) * rad)
            k == 0 ? p.move(to: pt) : p.addLine(to: pt)
        }
        p.closeSubpath(); return p
    }
}

/// Glossy sculpted marshmallow "OOPSY" wordmark with a fluffy tagline, drawn as extruded text (original, in code).
struct MarshmallowLogo: View {
    var size: CGFloat = 76
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var bounce = false
    private let letters: [(String, [Color])] = [("O", Enamel.coral), ("O", Enamel.gold), ("P", Enamel.mint), ("S", Enamel.sky), ("Y", Enamel.magenta)]
    var body: some View {
        VStack(spacing: size * 0.02) {
            HStack(spacing: -size * 0.04) {
                ForEach(letters.indices, id: \.self) { i in
                    puffy(letters[i].0, letters[i].1)
                        .offset(y: bounce && !Wonder.calm(reduceMotion) ? (i % 2 == 0 ? -6 : 6) : 0)
                        .rotationEffect(.degrees(Double(i - 2) * 3))
                        .animation(.easeInOut(duration: 0.9).repeatForever(autoreverses: true).delay(Double(i) * 0.12), value: bounce)
                }
            }
            Text("Oops! I'm learning!")
                .font(Wonder.display(size * 0.3))
                .foregroundStyle(.white)
                .shadow(color: Color(red: 0.55, green: 0.38, blue: 0.95), radius: 0, x: 0, y: 3)
                .shadow(color: Color(red: 0.55, green: 0.38, blue: 0.95), radius: 2)
                .shadow(color: .black.opacity(0.2), radius: 6, y: 5)
        }
        .onAppear { bounce = true }
        .accessibilityElement().accessibilityLabel("OOPSY. Oops! I'm learning!")
    }
    private func puffy(_ s: String, _ c: [Color]) -> some View {
        ZStack {
            ForEach(1..<7, id: \.self) { d in                                  // extrusion
                Text(s).font(Wonder.display(size)).foregroundStyle(Enamel.darker(c)).offset(y: CGFloat(d))
            }
            Text(s).font(Wonder.display(size)).foregroundStyle(LinearGradient(colors: c, startPoint: .top, endPoint: .bottom))
            Text(s).font(Wonder.display(size)).foregroundStyle(LinearGradient(colors: [.white.opacity(0.75), .clear], startPoint: .top, endPoint: .center))
                .mask(Text(s).font(Wonder.display(size)).offset(y: -size * 0.06))
        }
        .shadow(color: .black.opacity(0.25), radius: 5, y: 7)
    }
}

/// A 3D party balloon with its number (age selector). Not a game: a tap only selects.
struct Balloon3D: View {
    let label: String
    let face: [Color]
    var selected = false
    var t: TimeInterval = 0
    var body: some View {
        VStack(spacing: 0) {
            ZStack {
                Ellipse().fill(RadialGradient(colors: [face[0], face[1], Enamel.darker(face)], center: UnitPoint(x: 0.35, y: 0.3), startRadius: 4, endRadius: 80))
                Ellipse().fill(.white.opacity(0.55)).frame(width: 22, height: 34).rotationEffect(.degrees(-25)).offset(x: -22, y: -26)
                Text(label).font(Wonder.display(46)).foregroundStyle(.white).shadow(color: Enamel.darker(face), radius: 0, y: 3)
            }
            .frame(width: 112, height: 134)
            .overlay(Ellipse().stroke(selected ? Enamel.gold[1] : .white.opacity(0.6), lineWidth: selected ? 6 : 2))
            Triangle().fill(Enamel.darker(face)).frame(width: 16, height: 12)
            Path { p in p.move(to: CGPoint(x: 8, y: 0)); p.addCurve(to: CGPoint(x: 8, y: 60), control1: CGPoint(x: 22, y: 20), control2: CGPoint(x: -6, y: 40)) }
                .stroke(.white.opacity(0.8), lineWidth: 2).frame(width: 16, height: 60)
        }
        .offset(y: CGFloat(sin(t * 1.4 + Double(label.hashValue % 7))) * 6)
        .scaleEffect(selected ? 1.12 : 1)
        .shadow(color: .black.opacity(0.22), radius: 8, y: 10)
    }
}

struct Triangle: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path(); p.move(to: CGPoint(x: r.midX, y: r.minY)); p.addLine(to: CGPoint(x: r.maxX, y: r.maxY)); p.addLine(to: CGPoint(x: r.minX, y: r.maxY)); p.closeSubpath(); return p
    }
}

/// A 3D stepping stone (skill level). Higher stones for further steps.
struct SteppingStone: View {
    let face: [Color]
    let height: CGFloat
    var selected = false
    var body: some View {
        ZStack(alignment: .top) {
            RoundedRectangle(cornerRadius: 40).fill(LinearGradient(colors: [Enamel.darker(face), Enamel.darker(face).opacity(0.8)], startPoint: .top, endPoint: .bottom))
                .frame(height: height + 50).offset(y: 22)
            Ellipse().fill(LinearGradient(colors: face, startPoint: .top, endPoint: .bottom)).frame(height: 56)
                .overlay(Ellipse().inset(by: 6).stroke(LinearGradient(colors: [.white.opacity(0.85), .clear], startPoint: .top, endPoint: .center), lineWidth: 5))
                .overlay(Ellipse().stroke(selected ? Enamel.gold[1] : .white.opacity(0.7), lineWidth: selected ? 6 : 2))
        }
        .shadow(color: .black.opacity(0.25), radius: 10, y: 12)
    }
}

/// A rainbow portal that swirls open (after the questions, before the grown-up gate).
struct RainbowPortal: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let t = Wonder.calm(reduceMotion) ? 0 : ctx.date.timeIntervalSinceReferenceDate
            ZStack {
                ForEach(0..<6, id: \.self) { i in
                    Circle().stroke(AngularGradient(colors: [Wonder.coral, Wonder.gold, Wonder.mint, Wonder.candyBlue, Wonder.lilac, Enamel.magenta[0], Wonder.coral], center: .center),
                                    lineWidth: 14)
                        .padding(CGFloat(i) * 20)
                        .rotationEffect(.radians(t * (i % 2 == 0 ? 0.8 : -0.6) + Double(i)))
                        .opacity(1 - Double(i) * 0.1)
                }
                Circle().fill(RadialGradient(colors: [.white, Wonder.gold.opacity(0.6), .clear], center: .center, startRadius: 2, endRadius: 90)).padding(110)
            }
        }
        .accessibilityHidden(true)
    }
}

/// An existing character cutout that bops to the music (selector scenes only; nothing to play).
struct DancingCharacter: View {
    let art: String
    var phase: Double = 0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 30, paused: Wonder.calm(reduceMotion))) { ctx in
            let t = Wonder.calm(reduceMotion) ? 0 : ctx.date.timeIntervalSinceReferenceDate + phase
            Group {
                if let img = ArtLoader.image(art) { Image(uiImage: img).resizable().scaledToFit() } else { Color.clear }
            }
            .rotationEffect(.degrees(sin(t * 4) * 6), anchor: .bottom)
            .offset(y: -abs(sin(t * 4)) * 10)
            .shadow(color: .black.opacity(0.2), radius: 8, y: 8)
        }
        .accessibilityHidden(true)
    }
}
