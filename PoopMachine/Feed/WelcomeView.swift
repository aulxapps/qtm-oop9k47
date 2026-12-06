import SwiftUI

/// The toddler-facing title screen on later launches, in the Oopsy 3D wonderland style: the marshmallow OOPSY logo,
/// Oopsy waving and breathing over the rainbow, and a big raised "Tap to play". Tap anywhere to start. No words needed.
/// (The earlier machine scene below is kept for reference but no longer shown.)
struct WelcomeView: View {
    let onStart: () -> Void
    @State private var leaving = false

    var body: some View {
        GeometryReader { g in
            let wide = g.size.width > g.size.height
            ZStack {
                WonderBackdrop(open: 1, tint: 0, showToys: true)
                VStack(spacing: 10) {
                    Spacer(minLength: 12)
                    MarshmallowLogo(size: min(96, g.size.width * 0.15))
                    OopsyMascot(pose: .peek, waving: true).frame(maxHeight: g.size.height * (wide ? 0.42 : 0.4))
                    Spacer(minLength: 8)
                    Text("Tap to play")
                        .font(Wonder.body(26, .heavy)).foregroundStyle(.white)
                        .padding(.horizontal, 40).frame(minHeight: 70)
                        .background {
                            ZStack {
                                Capsule().fill(Enamel.darker(Enamel.magenta)).offset(y: 9)
                                Capsule().fill(LinearGradient(colors: Enamel.magenta, startPoint: .top, endPoint: .bottom))
                                Capsule().stroke(.white.opacity(0.8), lineWidth: 2.5)
                            }
                        }
                        .padding(.bottom, 36)
                }
                .frame(width: g.size.width)
            }
        }
        .ignoresSafeArea()
        .contentShape(Rectangle())
        .onTapGesture {
            guard !leaving else { return }
            leaving = true
            SoundEngine.shared.play(.tada)
            Haptics.success()
            onStart()
        }
        .accessibilityElement()
        .accessibilityLabel("Oopsy. Oops! I'm learning! Tap anywhere to play.")
        .accessibilityAddTraits(.isButton)
    }
}

final class WelcomeScene: MiniGame {
    private var popCount = 0
    private var lastPop = -10.0
    private var lastPuff = 0.0
    private let popInterval = 1.8

    override var wantsBuddies: Bool { false }
    override var wantsMusic: Bool { false }
    override var idleHintPoint: CGPoint { CGPoint(x: width / 2 + 10, y: height * 0.86) }

    private var machineCenter: CGPoint { CGPoint(x: width * 0.47, y: height * 0.58) }
    private var unit: CGFloat { min(width, height * 0.6) }

    override func update(_ dt: Double) {
        // Shoot a poop out of the chute every few seconds.
        if time > 1.0, time - lastPop > popInterval {
            lastPop = time
            popCount += 1
            let chute = CGPoint(x: machineCenter.x + unit * 0.38, y: machineCenter.y + unit * 0.2)
            particles.add(Particle(kind: .emoji("💩"), p: chute,
                                   v: CGVector(dx: .random(in: 120...200), dy: -CGFloat.random(in: 380...480)),
                                   life: 2.2, size: unit * 0.17, color: .white, rotation: 0,
                                   spin: .random(in: -4...4), gravity: 700, drag: 0.1))
            confetti(at: chute, count: 14,
                     colors: [.yellow, .pink, .white, Color(hue: 0.55, saturation: 0.7, brightness: 1)], power: 0.7)
            let sounds: [Sound] = [.toot(popCount), .giggle(popCount), .toot(popCount + 2), .boing]
            play(sounds[popCount % sounds.count])
        }
        // Chimney puffs.
        if time - lastPuff > 0.45 {
            lastPuff = time
            let chimney = CGPoint(x: machineCenter.x - unit * 0.22, y: machineCenter.y - unit * 0.46)
            particles.add(Particle(kind: .emoji("💨"), p: chimney,
                                   v: CGVector(dx: .random(in: -30...10), dy: -90),
                                   life: 1.4, size: unit * 0.09, color: .white, rotation: -0.4,
                                   spin: 0, gravity: 0, drag: 0.3))
        }
    }

    override func drawBackground(_ ctx: GraphicsContext) {
        let rect = CGRect(origin: .zero, size: size)
        ctx.fill(Path(rect), with: .radialGradient(
            Gradient(colors: [Color(hue: 0.14, saturation: 0.55, brightness: 1), Color(hue: 0.08, saturation: 0.85, brightness: 0.98)]),
            center: CGPoint(x: width / 2, y: height * 0.45), startRadius: 0, endRadius: max(width, height) * 0.8))
        // Slowly spinning sunburst.
        let rays = 18
        let c = CGPoint(x: width / 2, y: height * 0.45)
        for i in 0..<rays where i % 2 == 0 {
            let a0 = time * 0.15 + Double(i) * 2 * .pi / Double(rays)
            ctx.fill(Paths.wedge(c, max(width, height), from: a0, to: a0 + 2 * .pi / Double(rays)),
                     with: .color(.white.opacity(0.13)))
        }
    }

    override func draw(_ ctx: GraphicsContext) {
        drawTitle(ctx)
        drawMachine(ctx)
        drawPlayButton(ctx)
    }

    private func drawTitle(_ ctx: GraphicsContext) {
        let lines = ["OOPSY"]
        let colors: [Color] = [
            Color(hue: 0.08, saturation: 0.7, brightness: 0.5), Color(hue: 0.95, saturation: 0.75, brightness: 0.95),
            Color(hue: 0.55, saturation: 0.8, brightness: 0.9), Color(hue: 0.3, saturation: 0.75, brightness: 0.8),
            Color(hue: 0.75, saturation: 0.6, brightness: 0.85), Color(hue: 0.02, saturation: 0.8, brightness: 0.95),
        ]
        let fontSize = min(width * 0.15, 78)
        for (row, word) in lines.enumerated() {
            let letters = Array(word)
            let spacing = fontSize * 0.68
            let y = height * 0.13 + CGFloat(row) * fontSize * 1.05
            let startX = width / 2 - spacing * CGFloat(letters.count - 1) / 2
            for (i, ch) in letters.enumerated() {
                let k = Double(i + row * 4)
                let p = CGPoint(x: startX + spacing * CGFloat(i), y: y + CGFloat(sin(time * 3 + k * 0.7)) * 5)
                let rot = sin(time * 2.2 + k) * 0.08
                let font = Font.system(size: fontSize, weight: .black, design: .rounded)
                var shadow = ctx
                shadow.translateBy(x: p.x + 3, y: p.y + 5)
                shadow.rotate(by: .radians(rot))
                shadow.draw(Text(String(ch)).font(font).foregroundColor(.black.opacity(0.25)), at: .zero)
                var c = ctx
                c.translateBy(x: p.x, y: p.y)
                c.rotate(by: .radians(rot))
                c.draw(Text(String(ch)).font(font).foregroundColor(.white), at: CGPoint(x: 0, y: -2))
                c.draw(Text(String(ch)).font(font).foregroundColor(colors[(i + row * 2) % colors.count]), at: .zero)
            }
        }
    }

    private func drawMachine(_ ctx: GraphicsContext) {
        let u = unit
        let since = time - lastPop
        let shake = CGFloat(Anim.bounce(since, freq: 22, damping: 6))
        let m = CGPoint(x: machineCenter.x + shake * 6, y: machineCenter.y)
        var c = ctx
        c.translateBy(x: m.x, y: m.y + u * 0.32)
        c.scaleBy(x: 1 + shake * 0.06, y: 1 - shake * 0.06)
        c.translateBy(x: 0, y: -u * 0.32)

        let purple = Color(hue: 0.78, saturation: 0.55, brightness: 0.85)
        let purpleDark = Color(hue: 0.78, saturation: 0.65, brightness: 0.6)
        let metal = Color(white: 0.82)

        // Chimney
        c.fill(Path(roundedRect: CGRect(x: -u * 0.29, y: -u * 0.48, width: u * 0.14, height: u * 0.22), cornerRadius: 6), with: .color(metal))
        c.fill(Path(roundedRect: CGRect(x: -u * 0.31, y: -u * 0.5, width: u * 0.18, height: u * 0.05), cornerRadius: 6), with: .color(Color(white: 0.65)))
        // Funnel
        var funnel = Path()
        funnel.move(to: CGPoint(x: u * 0.02, y: -u * 0.44))
        funnel.addLine(to: CGPoint(x: u * 0.3, y: -u * 0.44))
        funnel.addLine(to: CGPoint(x: u * 0.22, y: -u * 0.28))
        funnel.addLine(to: CGPoint(x: u * 0.1, y: -u * 0.28))
        funnel.closeSubpath()
        c.fill(funnel, with: .color(metal))
        c.stroke(funnel, with: .color(.white), lineWidth: 3)
        // Body
        let body = CGRect(x: -u * 0.36, y: -u * 0.3, width: u * 0.72, height: u * 0.6)
        c.fill(Path(roundedRect: body.offsetBy(dx: 0, dy: 8), cornerRadius: u * 0.09), with: .color(.black.opacity(0.18)))
        c.fill(Path(roundedRect: body, cornerRadius: u * 0.09),
               with: .linearGradient(Gradient(colors: [purple, purpleDark]), startPoint: CGPoint(x: 0, y: body.minY), endPoint: CGPoint(x: 0, y: body.maxY)))
        c.stroke(Path(roundedRect: body, cornerRadius: u * 0.09), with: .color(.white.opacity(0.9)), lineWidth: 4)
        // Chute on the right
        var chute = Path()
        chute.move(to: CGPoint(x: u * 0.34, y: u * 0.08))
        chute.addLine(to: CGPoint(x: u * 0.46, y: u * 0.13))
        chute.addLine(to: CGPoint(x: u * 0.46, y: u * 0.27))
        chute.addLine(to: CGPoint(x: u * 0.34, y: u * 0.25))
        chute.closeSubpath()
        c.fill(chute, with: .color(metal))
        c.stroke(chute, with: .color(.white), lineWidth: 3)
        // Gauge with wobbling needle
        let g = CGPoint(x: -u * 0.15, y: -u * 0.1)
        c.fill(Paths.circle(g, u * 0.11), with: .color(.white))
        c.stroke(Paths.circle(g, u * 0.11), with: .color(purpleDark), lineWidth: 4)
        let needle = -Double.pi / 2 + sin(time * 4) * 0.9 + Double(shake) * 0.8
        var n = Path()
        n.move(to: g)
        n.addLine(to: CGPoint(x: g.x + u * 0.085 * CGFloat(cos(needle)), y: g.y + u * 0.085 * CGFloat(sin(needle))))
        c.stroke(n, with: .color(.red), style: StrokeStyle(lineWidth: 4, lineCap: .round))
        c.fill(Paths.circle(g, u * 0.018), with: .color(.black))
        // Blinking lights
        for (i, hue) in [0.0, 0.14, 0.33].enumerated() {
            let on = (Int(time * 3) + i) % 3 == 0
            let p = CGPoint(x: u * 0.08 + CGFloat(i) * u * 0.09, y: -u * 0.17)
            c.fill(Paths.circle(p, u * 0.033), with: .color(Color(hue: hue, saturation: 0.85, brightness: on ? 1 : 0.55)))
        }
        // Cute face on the machine
        c.cuteFace(at: CGPoint(x: u * 0.12, y: u * 0.1), radius: u * 0.16, laughing: since < 0.6, blink: false)
        // Conveyor base with rolling wheels
        let base = CGRect(x: -u * 0.42, y: u * 0.3, width: u * 0.84, height: u * 0.08)
        c.fill(Path(roundedRect: base, cornerRadius: u * 0.04), with: .color(Color(white: 0.3)))
        for k in 0..<6 {
            let cx = base.minX + u * 0.06 + CGFloat(k) * u * 0.144
            let wc = CGPoint(x: cx, y: base.midY)
            c.fill(Paths.circle(wc, u * 0.028), with: .color(Color(white: 0.75)))
            let a = time * 6 + Double(k)
            var spoke = Path()
            spoke.move(to: CGPoint(x: wc.x - u * 0.022 * CGFloat(cos(a)), y: wc.y - u * 0.022 * CGFloat(sin(a))))
            spoke.addLine(to: CGPoint(x: wc.x + u * 0.022 * CGFloat(cos(a)), y: wc.y + u * 0.022 * CGFloat(sin(a))))
            c.stroke(spoke, with: .color(Color(white: 0.35)), lineWidth: 2)
        }
    }

    private func drawPlayButton(_ ctx: GraphicsContext) {
        let center = CGPoint(x: width / 2, y: height * 0.86)
        let r = min(width * 0.13, 56) * CGFloat(1 + 0.06 * sin(time * 4))
        ctx.fill(Paths.circle(CGPoint(x: center.x, y: center.y + 6), r), with: .color(.black.opacity(0.2)))
        ctx.fill(Paths.circle(center, r), with: .radialGradient(
            Gradient(colors: [Color(hue: 0.33, saturation: 0.6, brightness: 1), Color(hue: 0.36, saturation: 0.85, brightness: 0.75)]),
            center: CGPoint(x: center.x - r * 0.3, y: center.y - r * 0.3), startRadius: 0, endRadius: r * 1.4))
        ctx.stroke(Paths.circle(center, r), with: .color(.white), lineWidth: 5)
        var tri = Path()
        tri.move(to: CGPoint(x: center.x - r * 0.28, y: center.y - r * 0.42))
        tri.addLine(to: CGPoint(x: center.x + r * 0.45, y: center.y))
        tri.addLine(to: CGPoint(x: center.x - r * 0.28, y: center.y + r * 0.42))
        tri.closeSubpath()
        ctx.fill(tri, with: .color(.white))
    }
}
