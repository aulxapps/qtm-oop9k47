import Foundation

/// Little Road Safety Town (`roadSafetyTown`): the table of rounds for the shared QuizGame. Little moments near the road: choose the safe thing to do.
/// Phase 3 accuracy: pedestrian lights are the red/green PERSON, crossing always means looking both ways and holding a
/// grown-up's hand, and little children ride buckled into a car seat (Australian road-safety messages for under-5s).
enum RoadSafetyGame {
    /// Pictures of things (`obj_<word>`) and of this game's own art (`road_<key>`), with development stand-ins.
    static let standIns: [String: String] = [:]
    static let arts: [String: String] = ["redlight": "🔴", "greenlight": "🟢", "crossing": "🛣️", "bike": "🚲", "car": "🚗", "ballroad": "⚽", "scooter": "🛴", "dark": "🌆", "stop": "✋", "walk": "🚶", "run": "🏃", "zebra": "🦓", "road": "🚙", "helmet": "⛑️", "seatbelt": "🔗", "cap": "🧢", "ask": "🙋", "chase": "💨", "bright": "🦺"]
    /// Choices the app draws itself (no art file).
    static let drawn: [String: String] = [:]
    static let questions: [String: String] = [
        "redlight": "The red person is showing. What do we do?",
        "greenlight": "The green person is showing. What do we do?",
        "crossing": "Where is it safe to cross?",
        "bike": "We ride a bike. What do we wear?",
        "car": "We are in the car. What do we do?",
        "ballroad": "The ball rolled onto the road. What do we do?",
        "scooter": "We ride a scooter. What do we wear?",
        "dark": "It is getting dark. What helps drivers see us?",
    ]
    static let names: [String: String] = [
        "stop": "stop and wait",
        "walk": "look both ways, then walk across holding hands",
        "run": "run",
        "zebra": "at the crossing, with a grown-up",
        "road": "between the cars",
        "helmet": "a helmet",
        "seatbelt": "buckle up in the car seat",
        "cap": "a cap",
        "ask": "ask a grown-up",
        "chase": "run after it",
        "bright": "bright clothes",
    ]
    static let answers: [String: String] = [
        "redlight": "stop",
        "greenlight": "walk",
        "crossing": "zebra",
        "bike": "helmet",
        "car": "seatbelt",
        "ballroad": "ask",
        "scooter": "helmet",
        "dark": "bright",
    ]
    static let rounds: [QuizRound] = [
        .init("redlight", ["stop", "walk", "run"], 0),
        .init("greenlight", ["run", "walk", "stop"], 1),
        .init("crossing", ["road", "zebra"], 1),
        .init("bike", ["helmet", "cap", "bright"], 0),
        .init("car", ["cap", "helmet", "seatbelt"], 2),
        .init("ballroad", ["chase", "ask"], 1),
        .init("scooter", ["cap", "helmet", "seatbelt"], 1),
        .init("dark", ["bright", "cap"], 0),
        .init("redlight", ["walk", "run", "stop"], 2),
        .init("greenlight", ["walk", "stop"], 0),
    ]
}
