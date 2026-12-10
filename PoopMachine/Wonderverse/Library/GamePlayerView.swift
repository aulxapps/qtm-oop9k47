import SwiftUI
import SpriteKit
import UIKit

/// Plays one chosen game full-screen. The back button returns to that game's own library.
struct GamePlayerView: View {
    let entry: CatalogEntry
    @Environment(\.gamesPaused) private var paused

    var body: some View {
        GeometryReader { _ in      // re-evaluated on every window change, so the insets below stay current
            ZStack(alignment: .topLeading) {
                switch entry.kind {
                case .classic(let template):
                    // Counting Fun's premium rebuild takes the same route (reversible: CountingAdventure.replacesClassic);
                    // the original CountingGame stays in the code as fallback and history.
                    if entry.id == "counting", CountingAdventure.replacesClassic {
                        SceneGameHost(make: { CountingAdventureScene(size: CGSize(width: 390, height: 844)) }, paused: paused)
                    } else {
                        ClassicGameHost(template: template, paused: paused)
                    }
                case .premium(let game):
                    PremiumGameHost(game: game, paused: paused)
                case .prototype(let game):
                    PrototypeGameHost(game: game, paused: paused)
                }
                // Inside the real safe area (notch side in landscape, rounded corners, iPhone Duo inner display).
                BackToLibraryButton(world: entry.world)
                    .padding(.leading, 14 + SafeArea.leading)
                    .padding(.top, 10 + SafeArea.top)
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
            }
        }
        .ignoresSafeArea()
        .onAppear {
            RouteAudio.shared.enter(entry.id, name: entry.spokenName, paused: paused)   // leftovers stopped, then the name, then (if quiet) the invitation
            OopsyMusic.shared.enter(entry.id)                  // music: developer preview only
        }
        .onDisappear { if RouteAudio.shared.leave(entry.id) { OopsyMusic.shared.leave(); LearningNarrator.shared.stop() } }   // a late exit never ends the next game
        .onChange(of: paused) { _, p in RouteAudio.shared.setPaused(p); OopsyMusic.shared.setPaused(p) }   // pause, sheets and backgrounding
        .overlay { MascotCompanion() }                       // Oopsy pops up briefly at real game events; never takes touches
        .accessibilityAction(named: "Hear what to do") { RouteAudio.shared.replay() }
    }
}

// MARK: - Back button

/// Big, clear and toddler-safe: a short 0.6 s hold (a ring fills) so a stray tap doesn't end the game.
struct BackToLibraryButton: View {
    let world: World
    @State private var progress: CGFloat = 0
    @State private var pressing = false
    @State private var nudge = false

    var body: some View {
        ZStack {
            Circle().fill(.white.opacity(0.92)).shadow(color: world.deep.opacity(0.3), radius: 8, y: 4)
            Image(systemName: "arrow.uturn.backward")
                .font(.system(size: 28, weight: .black))
                .foregroundStyle(world.deep)
            Circle()
                .trim(from: 0, to: progress)
                .stroke(world.deep, style: StrokeStyle(lineWidth: 7, lineCap: .round))
                .rotationEffect(.degrees(-90))
                .padding(4)
        }
        .frame(width: 72, height: 72)
        .scaleEffect(pressing ? 0.9 : (nudge ? 1.12 : 1))
        .contentShape(Circle())
        .onTapGesture {
            // A single tap just wiggles and explains; holding goes back.
            withAnimation(.spring(response: 0.2, dampingFraction: 0.4)) { nudge = true }
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.25) { withAnimation { nudge = false } }
            Sfx.click()
        }
        .onLongPressGesture(minimumDuration: 0.6, maximumDistance: 40) {
            progress = 0
            Haptics.success()
            Sfx.whoosh()
            AppNav.shared.exitGame()
        } onPressingChanged: { isPressing in
            pressing = isPressing
            withAnimation(isPressing ? .linear(duration: 0.6) : .easeOut(duration: 0.2)) { progress = isPressing ? 1 : 0 }
        }
        .accessibilityLabel("Back to \(world.title)")
        .accessibilityHint("Press and hold.")
        .accessibilityIdentifier("back")
        .accessibilityAction { AppNav.shared.exitGame() }     // VoiceOver double-tap goes back directly
    }
}

// MARK: - Classic (Canvas) games, launched directly — no feed, no swiping between worlds

final class ClassicGameModel: ObservableObject {
    let game: MiniGame
    init(template: GameTemplate) { game = ProceduralGameEngine.makeGame(template: template) }
}

struct ClassicGameHost: View {
    @StateObject private var model: ClassicGameModel
    let paused: Bool

    init(template: GameTemplate, paused: Bool) {
        _model = StateObject(wrappedValue: ClassicGameModel(template: template))
        self.paused = paused
    }

    var body: some View {
        ZStack {
            GameCanvasView(game: model.game, paused: paused)
            DirectTouchView(game: model.game)
            #if DEBUG
            if ProcessInfo.processInfo.arguments.contains("-previewClassicInstructionReplay"),
               model.game.supportsInstructionReplay, !paused {
                VStack {
                    HStack {
                        Spacer()
                        Button {
                            model.game.replayCurrentInstruction()
                        } label: {
                            Image(systemName: "speaker.wave.2.fill")
                                .font(.system(size: 25, weight: .bold))
                                .foregroundStyle(.purple)
                                .frame(width: 64, height: 64)
                                .background(.white.opacity(0.94), in: Circle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel("Repeat instructions")
                        .accessibilityIdentifier("classicInstructionReplay")
                    }
                    Spacer()
                }
                .padding(.trailing, 14 + SafeArea.trailing)   // the right-hand safe inset (the notch side in landscape)
                .padding(.top, 10 + SafeArea.top)
            }
            #endif
        }
    }
}

/// Forwards every finger straight to one game (multi-touch, coalesced samples for smooth painting).
final class DirectTouchUIView: UIView {
    weak var game: MiniGame?
    private var ids: [ObjectIdentifier: Int] = [:]
    private var nextID = 1

    override init(frame: CGRect) {
        super.init(frame: frame)
        isMultipleTouchEnabled = true
        backgroundColor = .clear
        // VoiceOver: the classic games are free-touch play, so the canvas passes touches straight to the game
        // (direct interaction) instead of being invisible to VoiceOver and unplayable.
        isAccessibilityElement = true
        accessibilityTraits = .allowsDirectInteraction
        accessibilityLabel = "Play area"
        accessibilityHint = "Touch the screen to play."
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        for t in touches {
            let id = nextID; nextID += 1
            ids[ObjectIdentifier(t)] = id
            game?.handleTouchBegan(id: id, at: t.location(in: self))
        }
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        for t in touches {
            guard let id = ids[ObjectIdentifier(t)] else { continue }
            for s in event?.coalescedTouches(for: t) ?? [t] { game?.handleTouchMoved(id: id, to: s.location(in: self)) }
        }
    }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) {
        for t in touches { if let id = ids.removeValue(forKey: ObjectIdentifier(t)) { game?.handleTouchEnded(id: id, at: t.location(in: self)) } }
    }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
        for t in touches { if let id = ids.removeValue(forKey: ObjectIdentifier(t)) { game?.handleTouchCancelled(id: id) } }
    }
}

struct DirectTouchView: UIViewRepresentable {
    let game: MiniGame
    func makeUIView(context: Context) -> DirectTouchUIView { let v = DirectTouchUIView(frame: .zero); v.game = game; return v }
    func updateUIView(_ v: DirectTouchUIView, context: Context) { v.game = game }
}

// MARK: - Premium SpriteKit games

struct PremiumGameHost: View {
    let game: PremiumGame
    /// Rest time / parental pause: freezes the scene, which also silences its speech and sound loops.
    var paused: Bool = false
    @State private var scene: WonderScene?

    var body: some View {
        ZStack {
            Color(red: 0.98, green: 0.95, blue: 0.92)            // shown for the instant before the scene is ready
            if let scene {
                SpriteView(scene: scene, isPaused: paused, preferredFramesPerSecond: 60, options: [.ignoresSiblingOrder])
                    .transition(.opacity)
                    .accessibilityElement()
                    .accessibilityLabel(scene.accessibilitySummary)
                    .accessibilityActions {
                        ForEach(scene.accessibilityActionNames, id: \.self) { name in
                            Button(name) { scene.performAccessibilityAction(name) }
                        }
                    }
            }
        }
        .animation(.easeOut(duration: 0.3), value: scene != nil)
        .onChange(of: paused) { _, now in scene?.isPaused = now }   // scene-level: stops speech and loops too
        .onAppear {
            guard scene == nil else { return }
            let s: WonderScene
            let sz = CGSize(width: 390, height: 844)
            switch game {
            case .alphabetVillage: s = AlphabetVillageScene(size: sz)
            case .numberIsland: s = NumberIslandScene(size: sz)
            case .colourLab: s = ColourLabScene(size: sz)
            case .phonicsExpress: s = PhonicsExpressScene(size: sz)
            case .shapeFactory: s = ShapeFactoryScene(size: sz)
            case .writingGarden: s = WritingGardenScene(size: sz)
            case .first500Words: s = FirstWordsScene(size: sz)
            case .livingStorybooks: s = LivingStorybooksScene(size: sz)
            case .littleSupermarket: s = LittleSupermarketScene(size: sz)
            case .patternRailway: s = PatternRailwayScene(size: sz)
            case .carWash: s = CarWashScene(size: sz)
            case .wonderMachine: s = WonderMachineScene(size: sz)
            case .animalKingdom: s = AnimalKingdomScene(size: sz)
            case .dinoNursery: s = DinoNurseryScene(size: sz)
            case .oceanParadise: s = OceanParadiseScene(size: sz)
            case .trainJourney: s = TrainJourneyScene(size: sz)
            case .littleBakery: s = LittleBakeryScene(size: sz)
            case .myLittleDragon: s = MyLittleDragonScene(size: sz)
            case .bigSmallWorld: s = BigSmallWorldScene(size: sz)
            case .numberConstruction: s = NumberConstructionScene(size: sz)
            case .constructionParadise: s = ConstructionParadiseScene(size: sz)
            case .themePark: s = ThemeParkScene(size: sz)
            case .puzzleKingdom: s = PuzzleKingdomScene(size: sz)
            case .weatherScientist: s = WeatherScientistScene(size: sz)
            case .iceCreamFactory: s = IceCreamFactoryScene(size: sz)
            case .discoverUniverse: s = DiscoverUniverseScene(size: sz)
            case .animalSpa: s = AnimalSpaScene(size: sz)
            case .seedToFlower: s = SeedToFlowerScene(size: sz)
            case .bubbleUniverse: s = BubbleUniverseScene(size: sz)
            case .wildlifeDiscovery: s = WildlifeDiscoveryScene(size: sz)
            case .oceanLab: s = OceanLabScene(size: sz)
            case .feelingsVillage: s = FeelingsVillageScene(size: sz)
            case .recyclingCentre: s = RecyclingCentreScene(size: sz)
            case .shadowTheatre: s = ShadowTheatreScene(size: sz)
            case .whatHappensNext: s = WhatHappensNextScene(size: sz)
            case .oppositesAdventure: s = OppositesAdventureScene(size: sz)
            case .aroundTheWorld: s = AroundTheWorldScene(size: sz)
            case .roadSafetyTown: s = RoadSafetyTownScene(size: sz)
            case .memoryMansion: s = MemoryMansionScene(size: sz)
            case .musicalRainbow: s = MusicalRainbowScene(size: sz)
            case .animalDoctor: s = AnimalDoctorScene(size: sz)
            case .pottyAdventure: s = PottyAdventureScene(size: sz)
            case .healthyHabits: s = HealthyHabitsScene(size: sz)
            case .animalOrchestra: s = AnimalOrchestraScene(size: sz)
            case .buildARobot: s = BuildARobotScene(size: sz)
            case .squishyMonsterLand: s = SquishyMonsterLandScene(size: sz)
            case .snowWonderland: s = SnowWonderlandScene(size: sz)
            case .surpriseEggKingdom: s = SurpriseEggKingdomScene(size: sz)
            case .ultimatePoopMachine: s = UltimatePoopMachineScene(size: sz)
            case .miniatureAirport: s = MiniatureAirportScene(size: sz)
            case .interactiveDollhouse: s = InteractiveDollhouseScene(size: sz)
            case .magicalBeach: s = MagicalBeachScene(size: sz)
            case .puppetTheatre: s = PuppetTheatreScene(size: sz)
            case .animalFashionStudio: s = AnimalFashionStudioScene(size: sz)
            case .robotWorkshop: s = RobotWorkshopScene(size: sz)
            case .pirateIsland: s = PirateIslandScene(size: sz)
            case .kineticSand: s = KineticSandScene(size: sz)
            case .spaceStation: s = SpaceStationScene(size: sz)
            case .fantasyCastle: s = FantasyCastleScene(size: sz)
            case .happyFarm: s = HappyFarmScene(size: sz)
            case .musicalWaterPark: s = MusicalWaterParkScene(size: sz)
            case .toyWorkshop: s = ToyWorkshopScene(size: sz)
            case .paintStudio: s = PaintStudioScene(size: sz)
            }
            s.gameID = game.rawValue
            s.isPaused = paused
            s.scaleMode = .resizeFill
            scene = s
        }
    }
}

/// Hosts one SpriteKit scene made by `make` (same behaviour as PremiumGameHost: pause, VoiceOver summary and actions,
/// live window resizing). Used where a premium scene takes over a classic route (Counting Fun).
struct SceneGameHost: View {
    let make: () -> WonderScene
    var paused: Bool = false
    @State private var scene: WonderScene?

    var body: some View {
        ZStack {
            Color(red: 0.98, green: 0.95, blue: 0.92)
            if let scene {
                SpriteView(scene: scene, isPaused: paused, preferredFramesPerSecond: 60, options: [.ignoresSiblingOrder])
                    .transition(.opacity)
                    .accessibilityElement()
                    .accessibilityLabel(scene.accessibilitySummary)
                    .accessibilityActions {
                        ForEach(scene.accessibilityActionNames, id: \.self) { name in
                            Button(name) { scene.performAccessibilityAction(name) }
                        }
                    }
            }
        }
        .animation(.easeOut(duration: 0.3), value: scene != nil)
        .onChange(of: paused) { _, now in scene?.isPaused = now }
        .onAppear {
            guard scene == nil else { return }
            let s = make()
            s.isPaused = paused
            s.scaleMode = .resizeFill
            scene = s
        }
    }
}

