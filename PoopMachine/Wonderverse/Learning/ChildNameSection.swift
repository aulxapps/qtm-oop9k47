import SwiftUI

/// Grown-ups' settings (behind the parental gate) for the developer learning narration: an optional first name or
/// nickname for occasional praise, a switch for personal remarks (off by default), and a button that erases the name.
/// Only shown while the developer games switch is on. Nothing here leaves the device.
struct ChildNameSection: View {
    @AppStorage(ChildName.nameKey) private var savedName = ""
    @AppStorage(ChildName.remarksKey) private var remarks = false
    @State private var draft = ""
    @State private var invalid = false

    var body: some View {
        Section {
            TextField("First name or nickname (optional)", text: $draft)
                .textContentType(.nickname).autocorrectionDisabled()
                .submitLabel(.done)
                .onSubmit(save)
                .accessibilityIdentifier("childNameField")
            if invalid {
                Text("Please use just a first name or nickname (letters only, up to \(ChildName.maxLength)).")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            Button("Save name", action: save).disabled(draft.trimmingCharacters(in: .whitespaces).isEmpty)
                .accessibilityIdentifier("childNameSave")
            Toggle(isOn: $remarks) { Label("Use the name in praise", systemImage: "heart.fill") }
                .disabled(savedName.isEmpty)
                .accessibilityIdentifier("childNameRemarks")
            if !savedName.isEmpty {
                Button(role: .destructive) { ChildName.clear(); draft = ""; savedName = ""; remarks = false } label: {
                    Label("Clear name", systemImage: "trash")
                }
                .accessibilityIdentifier("childNameClear")
            }
        } header: {
            Text("Learning voice (preview)")
        } footer: {
            Text("Optional. The name stays on this device only and is never sent anywhere. When switched on, it is used now and then in kind praise, like \"Good job, \(savedName.isEmpty ? "Alex" : savedName)! You're doing really well!\"")
        }
        .onAppear { draft = savedName }
    }

    private func save() {
        if ChildName.save(draft) { savedName = ChildName.stored ?? ""; draft = savedName; invalid = false } else { invalid = true }
    }
}
