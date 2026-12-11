# Pipeline Lessons Learned (Kaggle/Colab 3D Explainer)

This file documents real failures encountered during runs and the required fixes so future notebooks do not repeat them.

## 1) TTS: Kokoro install fails on Python 3.13 (Kaggle)
- **Symptom:** `ERROR: Could not find a version that satisfies the requirement kokoro>=0.9.2` because kokoro 0.9.x requires Python <3.13; Kaggle images may run Python 3.13.
- **Impact:** Cell 1 "finishes" but no TTS engine is installed; Cell 2 crashes with `ModuleNotFoundError: No module named 'kokoro'`.
- **Fix (required):**
  - Never hard-depend on `kokoro>=0.9.2` alone.
  - Try kokoro in order: `kokoro>=0.9.2` -> `kokoro==0.7.16` (py3.13-compatible where available) -> fallback to `edge-tts`.
  - Verify TTS import at the end of Cell 1 (`import kokoro` or `import edge_tts`) and fail loudly with a clear message.
  - In Cell 2, self-heal: if kokoro missing, attempt install; if still missing, use edge-tts fallback.
  - Always produce 24kHz mono WAV output regardless of engine (edge-tts outputs mp3 -> ffmpeg convert to wav).

## 2) edge-tts in notebooks: `asyncio.run()` crashes inside running event loop
- **Symptom:** `RuntimeError: asyncio.run() cannot be called from a running event loop` (Jupyter/Kaggle already runs an event loop).
- **Fix (required):**
  - Detect running loop with `asyncio.get_running_loop()`.
  - If loop is running: `nest_asyncio.apply()` then `loop.run_until_complete(coro)`, or run in a separate thread with its own loop.
  - If no loop: use `asyncio.run(coro)`.
  - Add `nest-asyncio` to installs when edge-tts is used.

## 3) edge-tts transient network/voice failures
- **Symptom:** `edge_tts.exceptions.NoAudioReceived: No audio was received...` / connection closed before audio.
- **Fix (required):**
  - Retry with exponential backoff (e.g. 6-8 attempts).
  - Rotate fallback voices (e.g. `en-US-AndrewNeural`, `en-US-GuyNeural`, `en-US-ChristopherNeural`, `en-GB-RyanNeural`).
  - Clean up temp mp3 on failure.
  - Last resort: write a short silence WAV so the pipeline can continue (do not crash the whole run).
  - Keep checkpoint skip (`scene_XXX.wav` exists and > 1KB).

## 4) Gated Hugging Face models (FLUX.1-dev / FLUX.1-schnell / Wan2.1)
- **Symptom:** `401 Client Error ... GatedRepoError ... Access to model ... is restricted. You must have access to it and be authenticated.`
- **Impact:** "No-token" notebook fails even when using FLUX.1-schnell (it is also gated).
- **Fix (required):**
  - Do not assume FLUX.1-schnell is ungated.
  - Auto-select image model:
    1. If HF_TOKEN present -> try `black-forest-labs/FLUX.1-dev` (best quality).
    2. Else try FLUX.1-schnell (may work if env is authenticated).
    3. On gated/auth error -> fall back to **open ungated** model: `stabilityai/stable-diffusion-xl-base-1.0` via `StableDiffusionXLPipeline` (SDXL). This must work without token.
  - For Wan2.1 I2V: catch load errors (gated/resource/OOM) and fall back to static clips generated from keyframes via ffmpeg so the pipeline still completes.
  - Log clearly which model/path was used.

## 5) SDXL/CLIP prompt truncation (77 tokens)
- **Symptom:** `The following part of your input was truncated because CLIP can only handle sequences up to 77 tokens: ...` (scene-specific details at the end get cut).
- **Cause:** Prompt was built as `style_lock + character_lock + scene visual` -> too long; the scene action is at the tail and gets truncated.
- **Fix (required):**
  - Build image prompt as: **scene visual/action first** + compact character anchor + compact style anchor.
  - Hard-trim to a safe length (or ~60-70 words) while preserving the scene-specific action.
  - Keep the full verbose prompt in manifest for reference, but pass a compact prompt to SDXL/FLUX.
  - For FLUX (T5 encoder) longer prompts are fine, but still keep reasonable.

## 6) diffusers deprecation / dtype warnings
- **Symptom:** `torch_dtype is deprecated ... Use dtype instead` and AutoencoderKL float32 warnings.
- **Fix:** use `dtype=torch.float16` / `torch.bfloat16` as appropriate in `from_pretrained()`; keep warnings non-fatal but clean up code.

## 7) ffmpeg muxing: silent audio when multiple inputs have audio streams
- **Symptom:** Master video plays but has no sound. `ffprobe` shows an AAC audio stream but `volumedetect` reports `mean_volume: -91 dB` (silence).
- **Cause:** Sync command used `-i raw_video.mp4 -i narration.wav` without `-map`. ffmpeg default stream selection picked the "best" audio (the silent 48kHz stereo anullsrc track baked into the raw clip) over the real narration (24kHz mono wav).
- **Fix (required):** Always set explicit stream mapping when muxing: `-map 0:v:0 -map 1:a:0`. Never rely on ffmpeg default audio selection when inputs contain multiple audio streams.
- **Checkpoint note:** If broken synced clips were already written, delete `02_assets/clips_synced/*`, `02_assets/chapters/*`, and `03_output/*` then re-run sync+stitch.

## 8) General notebook robustness rules
- Every pip install must be followed by an import verification for critical packages; fail loudly if missing.
- Never use `-q` as the only install attempt without a retry/verification path.
- Checkpoint-skip every generated artifact (wav/png/mp4/chapter/master) by filename + minimum size.
- On per-scene generation failure, write a fallback artifact and continue (do not abort the whole 22-min run).
- Print clear stage banners and per-item progress (`[TTS] scene_001 - 78 words`, `[SDXL 5/48] ...`).
- Keep total notebook+manifest payload small (<2MB) when committing to git.
- Document the exact model IDs, voice IDs, and fallback behavior in the notebook header.
