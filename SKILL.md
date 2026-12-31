---
name: video-pipeline
description: Make or edit a video with code (FFmpeg, Python, HyperFrames or Remotion) through fixed stages with a quality gate. Use for any reel, short, cartoon, motion graphic, promo or footage edit.
---

# Video pipeline

Run the stages in order. Never skip a gate. Never claim you made or saw something you did not.

## 0. Setup check (once per machine or session)
Run `ffmpeg -version`, `ffprobe -version`, `python3 -c "import PIL, numpy"`, `node -v`.
Report what is missing and ask before installing. Free tools only. Then `python3 qc.py --selftest`
(`qc.py` sits in this skill's folder: use its full path from a project folder).

## 1. Brief (gate: user confirms)
Ask only what is unknown: goal, platform, length, 720 or 1080, language, voice or music,
captions (none unless asked), source files. Write it to `brief.md` in the project folder.

For the look, read `styles.md` (reference styles). For story reels, recaps or "like my story video", read
`storybook.md`. Outside skills and their sources: `github-skills.md`.

## 2. Pick one engine
| Job | Engine |
|---|---|
| Cut, join, resize, subtitles, audio on filmed footage | FFmpeg |
| Drawn or cartoon reel from still art | Python + Pillow, frames piped to FFmpeg |
| Titles, motion graphics, promo, data video | HyperFrames (HTML, Node 22.19+) |
| The project already uses React | Remotion |

If a more specific skill already exists, use it for stages 3-4, then come back here for 5-7:

| Job | Skill (when installed) |
|---|---|
| Still drawings that wobble and swap | boil-and-swap or video-drawn-reel-cl |
| Recreate or learn from a reference video | reference_led_video_production |
| Animate a poster, character must stay the same | character_locked_poster_animation |
| Turn a clip into an animated story | video-to-animated-story |

A look that worked before may have a recipe in `~/workspace/experiment-skills/`: check there first.
`video-hard-gate` (when it exists) applies only to character and story videos: run it as well, and the
stricter rule wins. All other videos (motion graphics, promos, footage edits) use stages 1-7 and `qc.py` only.

## 3. Storyboard (gate: user approves stills)
Table: time, picture, text, sound. Render 4-8 stills at key moments and show them.
No full render before approval.

## 4. Build
- One project folder: `brief.md`, `assets/`, `src/`, `out/`. All settings live in one place in the code.
- Credit every outside asset in `credits.md`. No licence, no use.
- Joining clips: re-encode them all to the same size, fps and colour. Never `-c copy` across sources.

## 5. Master
H.264, yuv420p, constant fps, `+faststart`, colour tagged bt709. Audio AAC 48 kHz, -14 LUFS, peak -1 dBTP:

    ffmpeg -i in.mp4 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
      -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v libx264 -crf 18 -colorspace bt709 -color_primaries bt709 \
      -color_trc bt709 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out/final.mp4

## 6. Quality gate (must pass)
`python3 qc.py out/final.mp4` (add `--silent` for a silent video). Fix every FAIL and rerun.
A freeze that is intended (a held end card) may be accepted: say so in the delivery note.
Then look at frames from the file and check spelling, cropping, text inside safe margins
(nothing important in the top 10% or bottom 20% of a 9:16 frame).

## 7. Deliver (gate: user approves before anything is posted)
Send: the file, the QC output, length, size, credits, and what you did not check.
