import Foundation

/// Little Animal Doctor (`animalDoctor`): the plans for the shared StepsGame. A gentle check-up for a puppy, a kitten and a bunny.
enum AnimalDoctorGame {
    static let standIns: [String: String] = ["stethoscope": "🩺", "thermometer": "🌡️", "bandage": "🩹", "cotton": "☁️", "water": "💧", "carrot": "🥕"]
    static let plans: [[MakeStep]] = [
        [.carry("listen", ["stethoscope"]), .tap("heartbeat", 3), .carry("care", ["thermometer", "bandage"]), .tap("cuddle", 1)],
        [.carry("clean", ["cotton", "water"]), .carry("wrap", ["bandage"]), .tap("cuddle", 2)],
        [.tap("ears", 2), .carry("listen", ["stethoscope"]), .tap("heartbeat", 3), .carry("treat", ["carrot"])],
    ]
    static let lines: [String: String] = [
        "listen": "Bring the stethoscope to listen.",
        "heartbeat": "Press to hear the heart. Boom, boom, boom.",
        "care": "Now the thermometer, and a soft bandage.",
        "cuddle": "Press for a gentle cuddle.",
        "clean": "Pretend time! Kitten has a sore paw. Bring the cotton and the water.",
        "wrap": "Wrap it gently with a bandage. If a real pet is hurt, tell a grown-up.",
        "ears": "Bunny is here for a check-up. Press to look in the ears.",
        "treat": "A carrot for a brave bunny!",
    ]
    /// The picture on the big button for each press step (this game's art key).
    static let tools: [String: String] = ["heartbeat": "heart", "cuddle": "hug", "ears": "torch"]
    static let toolStandIns: [String: String] = ["heart": "💗", "hug": "🤗", "torch": "🔦"]
}
