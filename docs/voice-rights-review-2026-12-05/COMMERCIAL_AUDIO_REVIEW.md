# Oopsy commercial audio review — 5 December 2026
**Review disposition: audition only until owner selection and final commercial-output rights review. Do not bundle any generated spoken clip, voice style vectors, or runtime yet.**

## Confirmed evidence
- The upstream [Kokoro-82M model card](https://huggingface.co/hexgrad/Kokoro-82M) describes Apache-2.0 weights and commercial deployment. Pinned official revision f3ff3571791e39611d31c381e3a41a3af07b4987, with README and voice list retained here. The author identifies permissive training audio and CC BY-attributed sources (see original model card).
- [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) is MIT wrapper code; installed 0.6.1 licence retained. Its [release assets](https://github.com/thewh1teagle/kokoro-onnx/releases) give SHA-256 values that exactly match the local model and style archive.
  - ONNX model SHA-256: beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a
  - Voice style archive: bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
- The wrapper's [voice conversion script](https://github.com/thewh1teagle/kokoro-onnx/blob/main/scripts/fetch_voices.py) documents conversion of upstream tensor assets into NumPy style vectors. More importantly, we independently downloaded the six exact upstream files used in our auditions from the pinned Apache-2.0 Hugging Face model repository and compared raw tensor storage bytes (without executing pickle). All six matched the local archive byte-for-byte: af_heart, af_bella, af_sarah, am_puck, bf_emma, bf_isabella. See official-style-comparison.json. This establishes source provenance; it does not independently establish all legal rights.
- We used weighted combinations of those model style vectors, original prompts, and local generation only. No target person imitation, live AI, recorded child voices or external samples.
- Original SFX, instrumental jingle, ten music loops, synthesized instrument sounds and ten original nonverbal reactions use original procedural synthesis; no third-party music/audio sample library. Retain their generator/provenance files and review the final listening masters.

## Outstanding commercial rights
- The [upstream issue #214](https://github.com/thewh1teagle/kokoro-onnx/issues/214) specifically asks about commercial use, exact same voice archive hash, embedding redistribution, attribution and output rights. It is open and did not show a maintainer clarification at review time. Direct official tensor provenance is stronger than assuming MIT covers all model assets, but the inquiry still merits a final rights review. We are not making an affirmative legal conclusion about generated speech yet.
- Do not redistribute the ONNX model, wrapper or voice archive inside Oopsy. Once approved, prefer only pre-rendered voice clips; document exact source components and notices, and confirm the selected output's permitted commercial distribution, voice-specific consent and attribution obligations. Preserve upstream copyright/licence notices if redistributing covered source or weights; do not copy training-audio recordings.
- The current iOS teacher/narrator uses the installed offline device voice, not the downloaded model or style archive. Native playback and parental controls remain to be tested. If generated clips cannot be cleared, retain device voice for teaching and use original nonverbal sound design; commission a separately licensed original character voice only if owner authorizes.
- Do not treat an owner's voice preference as licence clearance. No publishing or additional spending authorized.

This is a technical provenance assessment, not legal advice.
