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

## 4) Gated Hugging Face models (FLUX.1-dev / FLUX.1-schnell / Wan2.1) — ALL may be gated
- **Symptom:** `401 Client Error ... GatedRepoError ... Access to model ... is restricted...` OR `Repository Not Found for url: https://huggingface.co/api/models/<id> ... Invalid username or password.` (HF sometimes returns "Repository Not Found" / 401 for gated repos when unauthenticated).
- **Impact:** "No-token" notebook cannot download FLUX.1-dev, FLUX.1-schnell, OR Wan2.1 I2V. Keyframes fall back to SDXL (ok). Wan falls back to static/Ken Burns (no real AI character motion).
- **Fix (required):**
  - Do not assume FLUX.1-schnell or Wan2.1 are ungated.
  - In Cell 1: read HF_TOKEN from env AND Kaggle secrets (try `HF_TOKEN`, `HUGGINGFACE_TOKEN`, `HUGGING_FACE_HUB_TOKEN`); if present, `os.environ[...] = token` and `huggingface_hub.login(token=..., add_to_git_credential=False)`. Print clear status.
  - Pass `token=HF_TOKEN` to `from_pretrained(...)` for gated models (and handle old `use_auth_token` signature).
  - Auto-select image model:
    1. If HF_TOKEN present -> try `black-forest-labs/FLUX.1-dev` (best quality).
    2. Else try FLUX.1-schnell (may work if env is authenticated).
    3. On gated/auth error -> fall back to **open ungated** model: `stabilityai/stable-diffusion-xl-base-1.0` via `StableDiffusionXLPipeline` (SDXL). This must work without token.
  - For Wan2.1 I2V: catch gated/401/OOM and fall back to static clips (or Ken Burns in assembly) so the pipeline still completes. Print actionable message: "accept model license on HF (free) + add HF_TOKEN Kaggle secret + re-run".
  - Log clearly which model/path was used.

## 5) SDXL/CLIP prompt truncation (77 tokens) — MUST be anchor-first AND hard-capped
- **Symptom:** `Token indices sequence length is longer than the specified maximum sequence length for this model (104 > 77). Running this sequence through the model will result in indexing errors` / `The following part of your input was truncated because CLIP can only handle sequences up to 77 tokens: ...`
- **Impact:** The truncated tail is dropped. If style/character anchors are at the tail, character/style consistency is lost (Leo looks different across scenes). Images still generate, but quality/consistency degrades.
- **Cause:** Prompt too long in CLIP tokens (77 tokens ~= ~50-60 words; 70 words is STILL too many). Also putting anchor last means the anchor gets cut.
- **Fix (required, verified):**
  - **Anchor FIRST, scene detail SECOND** (so truncation never drops character/style lock).
  - **Hard-cap to 45 words max** for SDXL (70 overflowed to 104 tokens; 55 still overflowed to 88 in production because CLIP tokenization != word count). Default `max_words=45`.
  - **Always compact for SDXL**, even if the original prompt is "short" (word count is not token count).
  - Strip redundant style phrases from the scene text before composing to save budget.
  - Keep the full verbose prompt in manifest for reference only; pass compact prompt to SDXL.
  - For FLUX (T5 encoder) longer prompts are fine, but keep reasonable (e.g. <=1800 chars).
- **Reference implementation:** `compact_prompt(scene, max_words=55)` builds: `Pixar 3D cinematic, warm golden-hour coastal village, 8k, no text. Leo: young man, curly brown hair, cream linen shirt.` + scene-specific words (budget-capped).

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

## 9) Harmless/noisy warnings (do not treat as failures)
- **`W: Skipping acquire of configured file 'main/source/Sources' ... misspelt?`** (apt) — Kaggle/Ubuntu repo metadata warning. No effect.
- **`/sbin/ldconfig.real: ... is not a symbolic link`** — NVIDIA/TBB libs notice after apt install. No effect.
- **`pip dependency resolver ... gradio requires huggingface-hub... / pillow...`** — conflict with preinstalled Gradio on Kaggle image. Cosmetic; we don't use Gradio. The required packages (diffusers/transformers/torch/edge-tts) are installed. To reduce noise in future: pin `huggingface_hub>=0.25.0,<1.0` and `pillow>=10.0.0,<13` when Gradio is present, or ignore.
- **`I0000 ... cudart_stub.cc: Could not find cuda drivers on your machine, GPU will not be used.`** (absl/stderr before init) — noisy absl import-time message in some Kaggle environments; does NOT mean PyTorch CUDA is unavailable. Verify with `torch.cuda.is_available()` (Cell 1 already does this). If torch sees the GPU, ignore this line.
- **`No rclone (local-only).`** — means `RCLONE_CONF` secret was not provided, so Drive auto-sync is disabled. The `rclone` binary may still be installed. No effect on render; download the master manually.

## 10) Model selection / quality expectations (no-token Kaggle run)
- Without `HF_TOKEN`, FLUX.1-dev is unavailable and FLUX.1-schnell is gated (401) -> notebook falls back to `stabilityai/stable-diffusion-xl-base-1.0` (open). This is expected and safe.
- **Wan 2.1 I2V models are gated on Hugging Face** (401 / "Repository Not Found" unauthenticated). Do NOT rely on them for a no-token run.
- **Wan2.2 TI2V 5B (`Wan-AI/Wan2.2-TI2V-5B-Diffusers`, Apache-2.0, open/not gated) downloads/loads on Kaggle but OOMs on T4 16GB during inference** (observed: 6GB alloc failure at 0/30 steps, 832x480/81 frames, model_cpu_offload; GPU already 13.8GB used). After first OOM, memory is poisoned unless explicitly flushed. 5B is realistically a 24GB+ GPU model.
- **Real AI motion on T4 16GB (practical):** `Wan-AI/Wan2.1-I2V-1.3B-480P-Diffusers` (1.3B, fits with CPU offload) — BUT it is gated; requires a FREE Hugging Face account + model license acceptance + `HF_TOKEN` Kaggle secret. This is the best T4 path.
- **Real AI motion on A100/L4 24GB+:** Wan2.2 TI2V 5B works with offload (use 640x384/41 frames/20 steps on 16-24GB, 832x480/81 frames on 40GB+).
- `Wan2.2-I2V-A14B` / 14B models OOM on 16GB T4. A100 80GB only.
- On OOM during clip generation: catch, `del out; gc.collect(); torch.cuda.empty_cache()`, disable Wan for remaining clips, fall back to static/Ken Burns. Do NOT keep retrying Wan after OOM (memory remains fragmented/full).
- If Wan load fails, fall back to Ken Burns from keyframe (still animated feel) rather than a dead run.
- Master quality target for "huge/high quality": 1080p H.264, CRF 16-18, preset slow, AAC 320k, 48kHz stereo.
