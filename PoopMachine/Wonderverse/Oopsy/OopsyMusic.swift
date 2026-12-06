import AVFoundation
import UIKit

/// Optional background music for games (owner direction, 5 Dec 2026): ten ORIGINAL instrumental loops (two packs) supplied by the
/// owner (composed and synthesised locally, no borrowed melodies or samples; originals and hashes in
/// audio/review/oopsy-music-preview/). Chosen per game BY ACTIVITY, never one loop for everything, and silence where
/// teaching narration or a quiet care task needs the child's attention. Developer preview only, like every Oopsy sound.
///
/// Rules: one loop at a time (a change fades the old loop out completely before the new one fades in); ducks to
/// silence whenever any narration voice is speaking and comes back gently afterwards; follows the master sound and
/// music switches live; pauses with the game; stops when the app goes to the background.
enum OopsyLoop: String, CaseIterable {
    case funPlayground = "fun_playground"
    case learningGarden = "learning_garden"
    case artCreativity = "art_and_creativity"
    case adventureExplorer = "adventure_explorer"
    case calmCare = "calm_care_and_bedtime"
    // second pack (owner, 5 Dec 2026; audio/review/oopsy-music-preview-2/): one theme each, so similar games stay distinct
    case oceanBubbles = "ocean_bubbles"
    case spaceStarlight = "space_starlight"
    case vehicleParade = "vehicle_parade"
    case wildlifeForest = "wildlife_forest"
    case puzzleCuriosity = "puzzle_curiosity"

    var resource: String { "oopsy_loop_\(rawValue)" }
    var url: URL? { Bundle.main.url(forResource: resource, withExtension: "wav") }
}

enum GameMusic {
    /// Games that stay silent: phonics and word teaching, read-aloud stories, quiet care routines, and games that make
    /// their own music. Every other premium game gets the loop that fits what the child is doing.
    static let silent: Set<String> = ["alphabetVillage", "phonicsExpress", "writingGarden", "first500Words", "livingStorybooks",
                                      "animalDoctor", "pottyAdventure", "healthyHabits",
                                      "animalOrchestra", "musicalRainbow", "musicalWaterPark"]
    static let byLoop: [OopsyLoop: [String]] = [
        .learningGarden: ["numberIsland", "colourLab", "littleSupermarket", "bigSmallWorld", "numberConstruction", "weatherScientist", "seedToFlower",
                          "recyclingCentre"],
        .puzzleCuriosity: ["puzzleKingdom", "patternRailway", "memoryMansion", "shapeFactory", "whatHappensNext", "oppositesAdventure"],
        .adventureExplorer: ["aroundTheWorld", "pirateIsland", "fantasyCastle", "snowWonderland"],
        .oceanBubbles: ["oceanLab", "oceanParadise", "magicalBeach"],
        .spaceStarlight: ["spaceStation", "discoverUniverse"],
        .vehicleParade: ["carWash", "trainJourney", "miniatureAirport", "roadSafetyTown"],
        .wildlifeForest: ["wildlifeDiscovery", "animalKingdom", "dinoNursery"],
        .artCreativity: ["paintStudio", "toyWorkshop", "buildARobot", "robotWorkshop", "constructionParadise", "animalFashionStudio",
                         "interactiveDollhouse", "iceCreamFactory", "littleBakery", "kineticSand", "puppetTheatre", "wonderMachine"],
        .funPlayground: ["themePark", "bubbleUniverse", "squishyMonsterLand", "surpriseEggKingdom", "ultimatePoopMachine", "happyFarm", "myLittleDragon"],
        .calmCare: ["feelingsVillage", "animalSpa", "shadowTheatre"],
    ]
    /// The loop for a game, or nil for silence (also for any game not listed, so nothing new gets music by accident).
    static func loop(for gameID: String) -> OopsyLoop? {
        guard !silent.contains(gameID) else { return nil }
        return byLoop.first { $0.value.contains(gameID) }?.key
    }
}

final class OopsyMusic {
    static let shared = OopsyMusic()
    /// Gentle: quieter than the jingle, and the files themselves peak around -16 dBFS.
    static let gain: Float = 0.35
    static let fade: TimeInterval = 0.6

    private var player: AVAudioPlayer?
    private(set) var current: OopsyLoop?
    private var wanted: OopsyLoop?
    private var paused = false
    private var ducked = false
    private var tick: Timer?
    private var transitioning = false   // while one loop fades out, nothing else starts

    private init() {
        let nc = NotificationCenter.default
        nc.addObserver(forName: UIApplication.didEnterBackgroundNotification, object: nil, queue: .main) { [weak self] _ in self?.stopNow() }
        nc.addObserver(forName: UIApplication.willEnterForegroundNotification, object: nil, queue: .main) { [weak self] _ in self?.apply() }
    }

    /// Music may play only in the developer preview, with the master sound and music switches on.
    static var allowed: Bool { OopsyPreviewAudio.enabled && OopsyAudio.allowed(.music) }
    /// Any narration (teaching voice, phonics, Oopsy lines) silences the music until it ends.
    static var narrating: Bool { Phonics.shared.isSpeaking || FunnyVoice.shared.isSpeaking || LearningNarrator.shared.isNarrating || VoiceLibrary.shared.isPlaying }

    func enter(_ gameID: String) { wanted = GameMusic.loop(for: gameID); paused = false; apply(); startTicking() }
    func leave() { wanted = nil; apply(); tick?.invalidate(); tick = nil }
    func setPaused(_ p: Bool) { paused = p; apply() }

    private func startTicking() {
        tick?.invalidate()
        tick = Timer.scheduledTimer(withTimeInterval: 0.25, repeats: true) { [weak self] _ in self?.apply() }
    }

    /// Brings the player in line with what should be heard right now. Safe to call often.
    func apply() {
        let target: OopsyLoop? = (Self.allowed && !paused) ? wanted : nil
        guard !transitioning else { return }
        if target != current {
            transitioning = true
            fadeOutAndStop { [weak self] in self?.start(target); self?.transitioning = false }
            return
        }
        guard let p = player else { return }
        let shouldDuck = Self.narrating
        if shouldDuck != ducked {
            ducked = shouldDuck
            p.setVolume(shouldDuck ? 0 : Self.volume, fadeDuration: shouldDuck ? 0.15 : Self.fade)
        }
    }

    static var volume: Float { gain * Float(AppSettings.volume) }

    private func start(_ loop: OopsyLoop?) {
        current = loop
        guard let loop, let url = loop.url, let p = try? AVAudioPlayer(contentsOf: url) else { player = nil; return }
        p.numberOfLoops = -1; p.volume = 0; p.play(); player = p
        ducked = Self.narrating
        if !ducked { p.setVolume(Self.volume, fadeDuration: Self.fade) }
    }

    private func fadeOutAndStop(_ then: @escaping () -> Void) {
        guard let p = player else { then(); return }
        player = nil; current = nil
        p.setVolume(0, fadeDuration: Self.fade)
        DispatchQueue.main.asyncAfter(deadline: .now() + Self.fade) { p.stop(); then() }   // the old loop is gone before the next begins
    }

    private func stopNow() { player?.stop(); player = nil; current = nil; transitioning = false }
}
