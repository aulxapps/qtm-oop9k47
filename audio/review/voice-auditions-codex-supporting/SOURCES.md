# OOPSY — Oops! I’m Learning! | Voice model research
December 5, 2026 — evaluation only; no paid services.

| Source | Published licence | Suitability and open questions |
| --- | --- | --- |
| [Qwen3-TTS VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign) | Apache-2.0 | Strong candidate for designing fictional voices using text descriptions, without reference recordings. 1.7B model substantially heavier than compact TTS. [Official commercial-output discussion #397](https://github.com/QwenLM/Qwen3-TTS/discussions/397) needs review before release. |
| [KittenTTS mini 0.8](https://huggingface.co/KittenML/kitten-tts-mini-0.8) | Apache-2.0 | Compact 80M ONNX CPU model; suitable for offline auditions. Do not assume newer KittenTTS 2 models share this exact licence: [current upstream repo](https://github.com/KittenML/KittenTTS) identifies a different community licence for v2. Verify voice provenance/output rights for selected variant. |
| [Piper LibriTTS-R model card](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/libritts_r/medium/MODEL_CARD) | CC BY 4.0 dataset declaration; verify exact weights and runtime separately | CPU-friendly, good fallback for clear narration; check attribution and voice consent, avoid identifiable voice imitation. |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | [MIT code](https://github.com/resemble-ai/chatterbox/blob/master/LICENSE) | Expressive option, but verify exact downloaded model licence and reference-voice provenance; retain any prescribed watermark. |
| [Suno Bark](https://github.com/suno-ai/bark) | MIT, upstream explicitly says commercial use | Expressive laughter and nonverbal reactions; model can deviate from requested script, so unsuitable for unattended educational pronunciation. Verify each clip and voice provenance. |
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | Apache-2.0 model | Existing compact locally verified model and six locally byte-verified voice styles. Seven supporting-role auditions use original text and blended styles. [Output-rights question](https://github.com/thewh1teagle/kokoro-onnx/issues/214) remains open; do not bundle or release without clearance. |

Use pre-rendered offline clips after commercial rights and owner listening approval, not live cloud inference. No named child data, no cloning recordings, no impersonation. Preserve the current native offline teacher fallback. This is source research rather than definitive legal clearance.
