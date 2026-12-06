import Foundation
import QuartzCore

/// A game's signature sound: the effect that goes with its own main action (a splash at the spa, a whoosh in the
/// weather lab…). Chosen per game by overriding `routeSound` in that game's scene; the shared kits play it.
enum RouteSound: String, CaseIterable {
    case none, splash, whoosh, sparkle, toot, boing, giggle, pop, squeak, drum, click, chime
    // game-specific clips (SampleFX), each with a synthesised fallback
    case iceCream, sand, paint, build, egg, treasure, robot, rocket, rain, bubbles, heartbeat, engine, moo, flush, scrub, magic

    func play() {
        switch self {
        case .none: break
        case .splash: Sfx.fx(.splash)
        case .whoosh: Sfx.whoosh()
        case .sparkle: Sfx.sparkle()
        case .toot: Sfx.toot()
        case .boing: Sfx.boing()
        case .giggle: Sfx.giggle()
        case .pop: Sfx.pop()
        case .squeak: Sfx.squeak()
        case .drum: Sfx.drum()
        case .click: Sfx.click()
        case .chime: Sfx.chime(91)
        case .iceCream: Sfx.fx(.iceCream)
        case .sand: Sfx.fx(.sand)
        case .paint: Sfx.fx(.paint)
        case .build: Sfx.fx(.build)
        case .egg: Sfx.fx(.eggHatch)
        case .treasure: Sfx.fx(.treasure)
        case .robot: Sfx.fx(.robot)
        case .rocket: Sfx.fx(.rocket)
        case .rain: Sfx.fx(.rain)
        case .bubbles: Sfx.fx(.bubbles)
        case .heartbeat: Sfx.fx(.heartbeat)
        case .engine: Sfx.fx(.engine)
        case .moo: Sfx.fx(.moo)
        case .flush: Sfx.fx(.flush)
        case .scrub: Sfx.fx(.scrub, minInterval: 2.0)
        case .magic: Sfx.fx(.sparkle)
        }
    }
}

/// Route-specific spoken audio for all 89 games, through the offline device voice (no clips, no network).
///
/// One shared lifecycle, so voices never pile up:
/// - **Invitation**: a short, game-specific line spoken once per visit, a few seconds after the game's name, and only
///   if the game has not started speaking on its own (most Learning games open with their own teaching line, which
///   always wins) and no voice is speaking.
/// - **Reactions**: rare, game-specific lines at real gameplay moments (a balloon bursting, every friend found, a tune
///   finished). At most `maxReactions` a visit, `reactionGap` seconds apart, never while any voice speaks and never
///   within `quietAfterSpeech` seconds of another line. Never on every tap.
/// - **Replay**: the VoiceOver action "Hear what to do" repeats the invitation on purpose (0.8 s guard).
/// - **Clean-up**: leaving, pausing or backgrounding cancels anything scheduled and stops both device voices.
/// The parent Sound and Voice switches are respected (both off = silent).
final class RouteAudio {
    static let shared = RouteAudio()

    struct Lines { let invite: String; let reactions: [String] }

    static let inviteDelay: TimeInterval = 3.2
    static let reactionGap: TimeInterval = 18
    static let quietAfterSpeech: TimeInterval = 3
    static let maxReactions = 4
    static let replayGuard: TimeInterval = 0.8

    // Every voice reports when it starts, so a game's own lines are known (FunnyVoice, Phonics, LearningNarrator).
    private(set) static var speechStarts = 0
    private(set) static var lastSpeechStart: TimeInterval = -1000
    /// Until when RouteAudio's own line may still be playing, and whether RouteAudio is the one starting a line now.
    private static var ownLineUntil: TimeInterval = 0
    private static var emitting = false
    static let ownLineHold: TimeInterval = 4
    /// Every voice calls this as a line starts. If the GAME starts a line while RouteAudio's own line may still be
    /// playing (a teaching prompt that arrives late), RouteAudio's line is cut so the two never talk over each other:
    /// the game's own teaching always wins.
    static func noteSpeech() {
        let now = CACurrentMediaTime()
        if handsOver(now: now, ownLineUntil: ownLineUntil, emitting: emitting) { ownLineUntil = 0; FunnyVoice.shared.stop() }
        speechStarts += 1; lastSpeechStart = now
    }
    static func handsOver(now: TimeInterval, ownLineUntil: TimeInterval, emitting: Bool) -> Bool { !emitting && now < ownLineUntil }
    private static func speakOwn(_ line: String, key: String? = nil) {
        let before = speechStarts
        emitting = true
        // an approved recording for this exact line (voice_manifest.json) plays instead of device speech, when present
        if !(key.map { VoiceLibrary.shared.playIfRecorded($0) } ?? false) {
            FunnyVoice.shared.line(line, as: CharacterVoice.forRoute(Self.shared.route ?? ""))
        }
        emitting = false
        if speechStarts > before { ownLineUntil = CACurrentMediaTime() + ownLineHold }   // only a line that really started can be handed over
    }
    /// A route's exit only ends that route: SwiftUI may deliver the old game's onDisappear after the next game appeared.
    static func shouldLeave(current: String?, leaving: String) -> Bool { current == leaving }

    static var anyoneSpeaking: Bool { FunnyVoice.shared.isSpeaking || Phonics.shared.isSpeaking || LearningNarrator.shared.isNarrating || VoiceLibrary.shared.isPlaying }
    static var voiceAllowed: Bool { AppSettings.soundEnabled && AppSettings.voiceEnabled && !FunnyVoice.suppressed }

    private(set) var route: String?
    private var pending: DispatchWorkItem?
    private var baseline = 0
    private var reactions = 0
    private var lastReaction: TimeInterval = -1000
    private var lastReplay: TimeInterval = -1000
    private var paused = false

    // MARK: Pure rules (unit-tested)

    /// The invitation speaks only if nothing (other than the game's name) has been said since entry.
    static func shouldInvite(startsSinceEntry: Int, speaking: Bool, allowed: Bool, paused: Bool) -> Bool {
        allowed && !paused && !speaking && startsSinceEntry == 0
    }
    static func shouldReact(now: TimeInterval, lastReaction: TimeInterval, count: Int, lastSpeech: TimeInterval, speaking: Bool, allowed: Bool, paused: Bool) -> Bool {
        allowed && !paused && !speaking && count < maxReactions && now - lastReaction >= reactionGap && now - lastSpeech >= quietAfterSpeech
    }
    static func shouldReplay(now: TimeInterval, lastReplay: TimeInterval, allowed: Bool, paused: Bool) -> Bool {
        allowed && !paused && now - lastReplay >= replayGuard
    }

    // MARK: Lifecycle (GamePlayerView)

    /// A game appears: stop anything left over from the previous game, say this game's name, then (if the game stays
    /// quiet) its invitation. Nothing is stopped after the name, so the name and the game's first line are never cut.
    func enter(_ id: String, name: String, paused p: Bool) {
        pending?.cancel(); pending = nil; Self.ownLineUntil = 0
        stopVoices()
        route = id; reactions = 0; lastReaction = -1000; paused = p
        if !p { FunnyVoice.shared.teach(name) }            // entering while paused (sheet, rest time) stays silent
        baseline = Self.speechStarts
        guard !p else { return }
        let work = DispatchWorkItem { [weak self] in self?.inviteIfQuiet() }
        pending = work
        DispatchQueue.main.asyncAfter(deadline: .now() + Self.inviteDelay, execute: work)
    }

    /// A game goes away. Ignored (returns false) if another game has already appeared, so the caller leaves the next
    /// game's music and narration alone too.
    @discardableResult func leave(_ id: String) -> Bool {
        guard Self.shouldLeave(current: route, leaving: id) else { return false }
        pending?.cancel(); pending = nil; route = nil; Self.ownLineUntil = 0
        stopVoices()
        return true
    }

    private func stopVoices() { FunnyVoice.shared.stop(); Phonics.shared.stop(); VoiceLibrary.shared.stop() }

    func setPaused(_ p: Bool) {
        paused = p
        if p { pending?.cancel(); pending = nil; stopVoices() }
    }

    private func inviteIfQuiet() {
        pending = nil
        guard let r = route, let l = Self.lines[r],
              Self.shouldInvite(startsSinceEntry: Self.speechStarts - baseline, speaking: Self.anyoneSpeaking, allowed: Self.voiceAllowed, paused: paused) else { return }
        let spoken = Self.welcome(l.invite, name: ChildName.forRemarks(), alreadyGreeted: Self.greeted)
        Self.speakOwn(spoken, key: spoken == l.invite ? "route.\(r).invite" : nil)   // a greeting with the name is always device speech
        Self.greeted = true
        MascotEvent.enterGame.post()
    }

    /// The first invitation of an app session greets the child by the nickname a grown-up entered (if any); later
    /// invitations do not repeat it.
    static var greeted = false
    static func welcome(_ invite: String, name: String?, alreadyGreeted: Bool) -> String {
        guard let n = name, !alreadyGreeted else { return invite }
        return "Hi, \(n)! " + invite
    }

    /// A deliberate replay of what to do (VoiceOver action); interrupts nothing that is mid-sentence.
    func replay() {
        let now = CACurrentMediaTime()
        guard let r = route, let l = Self.lines[r], !Self.anyoneSpeaking,
              Self.shouldReplay(now: now, lastReplay: lastReplay, allowed: Self.voiceAllowed, paused: paused) else { return }
        lastReplay = now
        Self.speakOwn(l.invite, key: "route.\(r).invite")
    }

    /// A game calls this at a real gameplay moment; the rules above decide whether anything is said.
    func react() {
        let now = CACurrentMediaTime()
        guard let r = route, let l = Self.lines[r], !l.reactions.isEmpty,
              Self.shouldReact(now: now, lastReaction: lastReaction, count: reactions, lastSpeech: Self.lastSpeechStart,
                               speaking: Self.anyoneSpeaking, allowed: Self.voiceAllowed, paused: paused) else { return }
        let line = l.reactions[reactions % l.reactions.count]
        MascotEvent.funMoment.post()                                     // Oopsy giggles along with the real moment
        reactions += 1; lastReaction = now
        Self.speakOwn(line, key: "route.\(r).reaction.\((reactions - 1) % l.reactions.count)")
    }

    // MARK: The 89 routes (exact catalogue IDs; checked by scripts/check_route_audio.py and RouteAudioTests)

    static let lines: [String: Lines] = [
        // Learning (premium)
        "alphabetVillage": Lines(invite: "Tap a house to meet a letter!", reactions: []),
        "phonicsExpress": Lines(invite: "All aboard! Let's hear the letter sounds.", reactions: []),
        "first500Words": Lines(invite: "Tap a picture to hear its word.", reactions: []),
        "writingGarden": Lines(invite: "Follow the dots to draw a letter.", reactions: []),
        "livingStorybooks": Lines(invite: "Tap a book and let's read together.", reactions: []),
        "numberIsland": Lines(invite: "Let's count on the island!", reactions: []),
        "littleSupermarket": Lines(invite: "Let's go shopping! Check the list.", reactions: []),
        "shapeFactory": Lines(invite: "Find the shape that fits!", reactions: []),
        "patternRailway": Lines(invite: "What comes next on the train?", reactions: []),
        "bigSmallWorld": Lines(invite: "Big or small? Let's look!", reactions: []),
        "numberConstruction": Lines(invite: "Let's build with numbers!", reactions: []),
        "puzzleKingdom": Lines(invite: "Find the piece that fits.", reactions: []),
        "colourLab": Lines(invite: "Pour two colours and see what happens!", reactions: []),
        "weatherScientist": Lines(invite: "What's the weather today? Let's look.", reactions: []),
        "discoverUniverse": Lines(invite: "Let's fly up to the stars!", reactions: []),
        "seedToFlower": Lines(invite: "Help the little seed grow!", reactions: []),
        "wildlifeDiscovery": Lines(invite: "Shh! Let's find Australian animals.", reactions: []),
        "oceanLab": Lines(invite: "Let's explore under the sea!", reactions: []),
        "feelingsVillage": Lines(invite: "How do our friends feel today?", reactions: []),
        "animalDoctor": Lines(invite: "Who needs a check-up today?", reactions: []),
        "pottyAdventure": Lines(invite: "Let's practise potty time, step by step.", reactions: []),
        "healthyHabits": Lines(invite: "Let's do healthy habits together!", reactions: []),
        "roadSafetyTown": Lines(invite: "Stop, look and listen!", reactions: []),
        "recyclingCentre": Lines(invite: "Which bin does it go in?", reactions: []),
        "memoryMansion": Lines(invite: "Remember what you saw!", reactions: []),
        "shadowTheatre": Lines(invite: "Whose shadow is that?", reactions: []),
        "animalOrchestra": Lines(invite: "Tap an animal to play its music!", reactions: []),
        "musicalRainbow": Lines(invite: "Tap the colours to make music!", reactions: []),
        "buildARobot": Lines(invite: "Let's build a robot, piece by piece!", reactions: []),
        "whatHappensNext": Lines(invite: "What happens next? You choose!", reactions: []),
        "oppositesAdventure": Lines(invite: "Up or down? Let's find opposites!", reactions: []),
        "aroundTheWorld": Lines(invite: "Pack your bag! Let's travel the world.", reactions: []),
        // Fun (premium)
        "carWash": Lines(invite: "Scrub, rinse and shine the car!", reactions: []),
        "wonderMachine": Lines(invite: "Drop something in the wonder machine!", reactions: []),
        "oceanParadise": Lines(invite: "Splash! Say hello to the sea friends.", reactions: []),
        "dinoNursery": Lines(invite: "Tap the eggs to help them hatch!", reactions: []),
        "trainJourney": Lines(invite: "Lay the track and toot the train!", reactions: []),
        "littleBakery": Lines(invite: "Let's mix and bake a treat!", reactions: []),
        "myLittleDragon": Lines(invite: "Your little dragon wants to play!", reactions: []),
        "constructionParadise": Lines(invite: "Hard hats on! Let's build.", reactions: []),
        "themePark": Lines(invite: "Pick a ride. Whee!", reactions: []),
        "iceCreamFactory": Lines(invite: "Let's make a yummy ice cream!", reactions: []),
        "animalSpa": Lines(invite: "Bubbles ready! Let's wash a friend.", reactions: []),
        "bubbleUniverse": Lines(invite: "Pop the floating bubbles!", reactions: []),
        "squishyMonsterLand": Lines(invite: "Squish and squeeze the monsters!", reactions: []),
        "snowWonderland": Lines(invite: "Brr! Let's play in the snow.", reactions: []),
        "surpriseEggKingdom": Lines(invite: "Crack an egg. What's inside?", reactions: []),
        "ultimatePoopMachine": Lines(invite: "Pull the lever on the machine!", reactions: []),
        "miniatureAirport": Lines(invite: "Get the plane ready for take-off!", reactions: []),
        "interactiveDollhouse": Lines(invite: "Tap a room to play in the house.", reactions: []),
        "magicalBeach": Lines(invite: "Let's dig and splash at the beach!", reactions: []),
        "puppetTheatre": Lines(invite: "Pick a puppet and start the show!", reactions: []),
        "animalFashionStudio": Lines(invite: "Dress up a friend in something fun!", reactions: []),
        "robotWorkshop": Lines(invite: "Bolt it, spin it, beep it!", reactions: []),
        "pirateIsland": Lines(invite: "Ahoy! Let's find the treasure.", reactions: []),
        "kineticSand": Lines(invite: "Squish, roll and shape the sand!", reactions: []),
        "spaceStation": Lines(invite: "Three, two, one, blast off!", reactions: []),
        "fantasyCastle": Lines(invite: "Open the castle doors!", reactions: []),
        "happyFarm": Lines(invite: "Good morning, farm! Who's hungry?", reactions: []),
        "musicalWaterPark": Lines(invite: "Tap the fountains to make music!", reactions: []),
        "animalKingdom": Lines(invite: "Who's hiding in the bushes?", reactions: []),
        "toyWorkshop": Lines(invite: "Let's fix the toys together!", reactions: []),
        "paintStudio": Lines(invite: "Pick a colour and paint!", reactions: []),
        // Learning (original)
        "abc": Lines(invite: "Tap a letter to hear it!", reactions: []),
        "traceLetters": Lines(invite: "Trace along the track with your finger.", reactions: []),
        "counting": Lines(invite: "Tap each one to count!", reactions: []),
        "colorsShapes": Lines(invite: "Find the colour and the shape!", reactions: []),
        "colorSort": Lines(invite: "Put each ball in its colour bucket.", reactions: []),
        "shadowMatch": Lines(invite: "Drag each friend to its shadow.", reactions: []),
        "bodyParts": Lines(invite: "Touch the face. What's that called?", reactions: []),
        "feelings": Lines(invite: "Tap a face to show a feeling.", reactions: []),
        "animalSafari": Lines(invite: "Tap an animal to meet it!", reactions: []),
        // Fun (original)
        "bubblePop": Lines(invite: "Pop, pop, pop the bubbles!", reactions: ["So many bubbles popped!", "Pop pop hooray!", "You're a bubble popper!"]),
        "flush": Lines(invite: "Pull the handle. Flush!", reactions: []),
        "bath": Lines(invite: "Splish splash, bath time!", reactions: []),
        "dinoStomp": Lines(invite: "Stomp, stomp! Tap the dinosaurs.", reactions: []),
        "piano": Lines(invite: "Tap the keys to play a tune!", reactions: ["What a lovely tune!", "You made music!", "Bravo, little musician!"]),
        "soundboard": Lines(invite: "Tap a pad to make a silly sound!", reactions: ["What a silly song!", "So many funny sounds!", "Ha! Again?"]),
        "fingerPaint": Lines(invite: "Draw with your finger!", reactions: ["What a beautiful picture!", "Swish! Lovely colours!", "You're a real artist!"]),
        "balloon": Lines(invite: "Pump the balloon. Bigger, bigger!", reactions: ["Pop! What a big balloon!", "Kaboom! Ha ha!", "Again, again!"]),
        "fireworks": Lines(invite: "Tap the sky for fireworks!", reactions: []),
        "monster": Lines(invite: "Feed the hungry monster!", reactions: []),
        "jelly": Lines(invite: "Poke the jelly. Wibble wobble!", reactions: ["Wibble wobble!", "Such a wobbly jelly!", "Boing! Ha ha!"]),
        "peekaboo": Lines(invite: "Who's hiding? Tap to find out!", reactions: ["Peekaboo! You found everyone!", "Found them all! Hooray!", "Everyone came out to play!"]),
        "chainPop": Lines(invite: "Pop one and watch them all go!", reactions: []),
        "spaceZoom": Lines(invite: "Zoom the rocket through the stars!", reactions: []),
        "shapeCatcher": Lines(invite: "Catch the falling shapes!", reactions: ["You caught them all!", "What a great catcher!", "All the shapes are home!"]),
        "spinningWheel": Lines(invite: "Spin the wheel. Where will it stop?", reactions: ["Look what you spun!", "Round and round and stop!", "What a lucky spin!"]),
        "kaleidoscope": Lines(invite: "Draw and watch the pattern grow!", reactions: ["Ooh, so sparkly!", "What a pretty pattern!", "Twinkle, twinkle, lovely!"]),
    ]
}
