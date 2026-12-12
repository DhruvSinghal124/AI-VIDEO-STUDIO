# Production engineering upgrades

## Articulated 2D performance

The topic renderer now generates separate upper-arm and forearm sprites. It solves a
two-bone planar IK chain at gesture poses and writes the resulting shoulder/elbow
angles into animation keyframes. The rig resolver applies parent-child transforms.
The current rig is a 2D cut-out puppet: it does not deform a mesh or provide a full
3D skeleton, foot planting, or automatic motion capture.

The character generator creates nine Rhubarb-compatible mouth overlays (A-H and X).
When the Rhubarb executable is installed and available on PATH, the audio pipeline
runs its phonetic recognizer against the rendered Hindi dialogue and maps its
timestamped JSON mouth cues into the correct scene-local keyframes. Rhubarb's phonetic
recognizer is language-independent but its estimates are less precise than its
English PocketSphinx recognizer. The lip-sync JSON is included in the delivery bundle.
If Rhubarb is absent, the pipeline still renders and reports lip-sync as unavailable.

Install Rhubarb Lip Sync from its official release page:
https://github.com/DanielSWolf/rhubarb-lip-sync/releases

## Local Hindi neural speech

The optional `pocket-hindi` engine uses Kyutai Pocket TTS with the community Hindi
checkpoint from Thanushttk. It runs on CPU and is intended for systems without spare
GPU memory. The community checkpoint is CC-BY-4.0 and is an early release; its model
card reports intelligible Hindi but uneven code-mixed English and named entities.
Use the included reference voice or provide per-speaker `pocket_voice` audio paths in
`config/voice_profiles.json`. Only use a voice recording with permission. This backend
does not claim professional-grade acting or emotional control.

Install and run:

```powershell
pip install -e ".[pocket,audio]"
aivs auto "एक रहस्यमयी कहानी" --out outputs/story.mp4 --tts-engine pocket-hindi
```

The original Edge TTS backend remains available with `--tts-engine edge`.

## Platform-aware captions

Topic-generated storyboards enable a conservative Reels safe-zone preset. The
caption renderer reserves 6% at the sides, 14% at the top and 35% at the bottom,
following Meta's published Instagram Reels creative guidance. This conservative
preset also leaves room for Shorts interface elements; check the final result in
each app before publishing because interface overlays vary by device and placement.

## Design references reviewed

- Rhubarb Lip Sync CLI: audio-to-mouth-cue JSON/TSV/XML and its language-independent
  phonetic recognizer: https://github.com/DanielSWolf/rhubarb-lip-sync
- 2D rigging guidance: FK for artist-directed arcs; IK for endpoint constraints,
  with explicit bend direction, reach limits, and authored poses:
  https://github.com/calesthio/generative-media-skills
- Kyutai Pocket TTS CLI/API and CPU deployment:
  https://github.com/kyutai-labs/pocket-tts
- Hindi Pocket TTS community checkpoint, model card and CC-BY-4.0 attribution:
  https://huggingface.co/Thanushttk/pocket-tts-hindi
- Google AI Edge Kokoro reference: the official MediaPipe TTS docs list a compact
  Apache-2.0 Kokoro model with Hindi locale support; this is documented as a future
  alternative backend, not silently selected by this build:
  https://developers.google.com/edge/mediapipe/solutions/audio/text_to_speech/index
- Meta Reels safe-zone recommendation: 9:16 and roughly 14% top, 35% bottom and
  6% each side kept clear of key content:
  https://www.facebook.com/business/ads-guide/update/image/instagram-reels/outcome-sales

All models and third-party tools remain optional. No paid API, model download, public
share endpoint or voice cloning is started automatically.


## Optional local AI scene backgrounds (ComfyUI)

The topic builder can request one generated background plate per scene from a ComfyUI
server running on loopback. It uses the standard ComfyUI HTTP prompt/history/view API
and a small 512×768, 14-step workflow intended for an installed SD 1.5 checkpoint.
Generated stills receive a slow push-in camera move in the renderer; the existing
articulated puppet, captions and SFX remain separate layers.

Start ComfyUI locally, install a pruned SD 1.5 checkpoint that fits available memory,
then run:

```powershell
aivs auto "A mystery in an Indian hostel" --out outputs/hostel.mp4 --comfyui-url http://127.0.0.1:8188 --comfyui-checkpoint "your-sd15-checkpoint.safetensors"
```

Leave the ComfyUI URL out to use the deterministic CPU scene renderer. The adapter
rejects non-loopback hosts so prompts and generated content are not silently sent to
a remote service. AI still backgrounds are not AI-generated motion video; character
animation, camera movement, sound and editing are assembled locally.
