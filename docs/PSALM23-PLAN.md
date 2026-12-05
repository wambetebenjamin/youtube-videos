# Psalm 23 — 20-Minute Video Plan

## Brief
- **Goal:** Viewers deeply understand and feel Psalm 23 — comfort, trust, restoration through every verse.
- **Audience:** Faith-seeking YouTube audience, 25-65, looking for Bible study / comfort.
- **Platform:** YouTube 16:9 1920x1080 30fps, long-form (~20 min), chapters + captions.
- **Length:** 20:00 target (1200s = 36000 frames @30fps). Intro 7.53s silent parchment, no captions.
- **Tone:** Warm, calm, authoritative — "Bible Stories at Abba's Table" house style (parchment, soft light).

## Free Pipeline (zero paid keys)
- **TTS:** EdgeTTS (free, offline on Kaggle/Colab) or Kokoro — `en-US-AriaNeural` / `en-US-GuyNeural`.
- **Captions:** Whisper.cpp timestamps + VAD-gated 1-line 32-char bottom captions (not overlaying artwork).
- **Stock/BGM:** Pexels/Pixabay (free), YouTube Audio Library, or local `public/music/`.
- **Render:** Remotion local or Colab FFmpeg concat (no Remotion Cloud needed for ≤3 people rule).

## Script Structure (Psalm 42 proven pattern: 900 words → 20 min with pauses = ~135 wpm + musical beds)
Psalm 23 needs ~2800-3000 words spoken at ~140-150 wpm + pauses/music to fill 20 min.

| # | Section | Narration (words) | Visual | Sec |
|---|---------|-------------------|--------|-----|
| 1 | **Intro — Silent Parchment** | *(silent 7.53s)* — Bible Stories at Abba's Table: Psalm 23 | Parchment title card, no captions, no narration | 8 |
| 2 | Hook — "What if one Psalm could carry you through everything?" | 90 | Shepherd hills, sheep, soft light | 45 |
| 3 | Verse 1 — "The Lord is my Shepherd, I shall not want" | 320 | Green pastures, shepherd with staff | 150 |
| 4 | Verse 2 — "He makes me lie down in green pastures" | 320 | Pasture, still waters, rest | 150 |
| 5 | Verse 3 — "He restores my soul, leads me in paths of righteousness" | 320 | Path / valley, restoration | 150 |
| 6 | Verse 4 — "Even though I walk through the valley of shadow of death" | 420 | Valley, shadows then light | 180 |
| 7 | Verse 5 — "You prepare a table before me in presence of enemies" | 320 | Table, oil, cup overflows | 150 |
| 8 | Verse 6 — "Surely goodness and mercy shall follow me" | 320 | Journey home, dwelling | 150 |
| 9 | Closing — Pray Psalm 23, CTA subscribe/share | 200 | Parchment, gentle fade, CTA | 90 |
| | **Musical beds / pauses** | — | — | ~127 |
| | **Total** | ~2710 | | **1200s** |

## Captions Rules (retain Psalm 42 acceptance)
- Intro 0-7.53s: SILENT, no captions, no narration/soft sounds.
- Captions ONLY where audio speaks (VAD `silencedetect=-30dB:d=0.5` ~90 segments, 623s speech).
- 1 line max, 32 chars, `FontSize20 Outline1.5 MarginV25` bottom-center, not covering drawing.
- Verbatim audio wording (Whisper tiny → SRT), distributed to VAD timing.

## Asset Checklist
- [ ] `public/pics/psalm23-*.jpg` — shepherd/pasture/valley/table imagery (Pexels free)
- [ ] `public/music/psalm23-bg.mp3` — gentle BGM -20dB duck under voice
- [ ] `colab/Psalm23-20min-Colab.ipynb` — EdgeTTS + Whisper.cpp + FFmpeg concat pipeline
- [ ] `docs/PSALM23-FULL-SCRIPT.md` — 2700-word narration script (1 file per scene)
- [ ] Remotion `Psalm23` composition 1920x1080 30fps 36000 frames
- [ ] Drive folder `11VSTYUSFFAOOiTcNamvrVT8R-pfktlv5` — 720p <100M delivery

## Next Steps
1. Draft `PSALM23-FULL-SCRIPT.md` (2700w).
2. Run Colab notebook on Kaggle free GPU → EdgeTTS per-scene → concat → Whisper timestamps → 1-line SRT.
3. Build Remotion `Psalm23` scenes with Ken Burns + 5-layer stack (Bible Stories parchment theme).
4. Render-preview → verify → full 20:07 render → Drive upload.

