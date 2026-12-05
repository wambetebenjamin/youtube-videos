# Psalm 23 — Automated Pure-Code Motion Graphics Generator

> Build an automated, pure-code animated motion-graphics video generator for a **22-to-25-minute encouraging meditation and teaching on Psalm 23**. Strictly follow every technical, audio, and visual rule below:

## 1. Visual & Design Rules (Zero Static Images)
Never use `<img>` tags, stock photos, or static slides. Build 100% pure code animations using Remotion (React) or HTML/GSAP with smooth 30fps spring physics. Use a calming, deep midnight-blue and royal-blue atmospheric gradient background with slowly drifting soft light orbs and subtle animated vector metaphors (gentle flowing water waves, glowing shepherd staff path, calm valley silhouette, overflowing cup, and radiant doorway). Avoid gold metallic colors, harsh grid lines, generic shiny shapes, or logos.

## 2. Word-by-Word Highlighted Text & Layout
Display clean, large, readable sans-serif typography centered with generous breathing room. Sync every sentence to word-level timestamps so each spoken word smoothly illuminates with a soft sky-blue or warm white highlight pill as it is read. Include animated Verse Callout Cards whenever a verse of Psalm 23 is introduced (Verses 1 through 6).

## 3. Encouraging Voiceover & Pacing (20+ Minutes)
Write a warm, deeply encouraging, slow-paced 2,400-to-2,700-word script divided into **8 modular chapters** (Intro Hook, Verse 1: The Shepherd Who Provides, Verse 2: Rest in Green Pastures & Still Waters, Verse 3: Soul Restoration & Right Paths, Verse 4: Fearless in the Darkest Valley, Verse 5: A Table Prepared in the Presence of Enemies, Verse 6: Goodness and Mercy Following You, and Closing Prayer & Affirmations). Generate the narration using free **Microsoft Edge TTS** (`edge-tts`) with voice `en-US-AndrewNeural` (or `en-US-BrianNeural`), setting `rate="-12%"` and `pitch="-2Hz"` for a calm, pastoral, unhurried delivery, and insert natural 2-to-3-second reflective pauses between verses. Extract exact `WordBoundary` timestamps from Edge TTS to drive the highlighted captions.

## 4. Soft Background Instrumental Music
Include a soft, warm ambient piano/pad instrumental track looped seamlessly beneath the narration. Automatically duck the background music volume to around 12–15% (`-22dB`) during speech, swell gently during the 3-second pauses between chapters, and fade out smoothly at the end using FFmpeg audio mixing. If no local `.mp3` music file is present in `assets/music/`, include a Python script using `scipy`/`numpy` or FluidSynth to synthesize a warm, royalty-free ambient chord progression (C major / A minor / F major / G major soft pads) so the pipeline runs 100% offline and free.

## 5. Memory-Safe Chunked Rendering
Render each of the 8 chapters as an individual `.mp4` segment first, then concatenate all segments with FFmpeg (`ffmpeg -f concat -safe 0 -i list.txt -c copy psalm23_final.mp4`) so a 20+ minute 1080p render finishes reliably on Windows without high RAM usage.

---

## Trigger
Read this file and build the complete automated pipeline, generate the 22-minute script, synthesize the Edge TTS voiceover with word timestamps, mix the soft instrumental music, and render the final video.
