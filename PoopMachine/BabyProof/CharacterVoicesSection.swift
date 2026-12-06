import SwiftUI

/// Grown-ups settings (behind the parental gate): character voices on/off and a preview of every character, so a
/// parent can hear exactly what their child will hear. Every voice is the device's own offline speech.
struct CharacterVoicesSection: View {
    @AppStorage(CharacterVoice.enabledKey) private var enabled = true
    @AppStorage(AppSettings.Keys.voiceEnabled) private var voiceEnabled = true

    var body: some View {
        Section {
            Toggle(isOn: $enabled) { Label("Character voices", systemImage: "person.wave.2.fill") }
                .disabled(!voiceEnabled)
            DisclosureGroup("Hear the characters") {
                ForEach(CharacterVoice.allCases) { c in
                    Button {
                        FunnyVoice.shared.preview(c)
                    } label: {
                        HStack {
                            Text(c.profile.name)
                            Spacer()
                            Image(systemName: "play.circle.fill").foregroundStyle(.tint)
                        }
                    }
                    .accessibilityLabel("Play the \(c.profile.name) voice")
                }
            }
        } header: {
            Text("Voices")
        } footer: {
            Text("Each character speaks with this device's built-in voices, offline. Nothing is recorded or sent anywhere. Letter sounds always use the clear teaching voice. With character voices off, Oopsy says every line.")
        }
    }
}
