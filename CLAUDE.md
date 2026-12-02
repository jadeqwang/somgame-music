# Notes for Claude: game music loops

This repo holds the game's music. The originals are Suno MP3s in the repo root. Their seamless-loop versions are in `loops/`. Your job here is usually to wire these loops into the game, or to re-cut a loop someone dislikes.

## What's in `loops/`

There are three files per track. All are OGG Vorbis at 48 kHz stereo, which plays gaplessly (MP3 does not, so don't convert to MP3).

| File | What it is | How to play it |
|---|---|---|
| `<name> - loop.ogg` | Only the loop body. | Loop the whole file. Simplest option; there is no intro. |
| `<name> - intro+loop.ogg` | Song start, then the loop body, ending exactly at the loop end. | Play from 0. When the file ends, jump back to `loop_start` and keep looping to the end of the file. |
| `<name> - seam test.ogg` | 8 s before the seam plus 8 s after it. | For a human to audition the seam. Don't ship it. |

`loops/loop_points.json` gives exact points per source file:
- `loop_start`: the loop start, in samples at 48 kHz. It equals the length of the intro.
- `loop_end`: the loop end, in samples. It equals the length of `intro+loop.ogg`.
- `loop_start_s`, `loop_end_s` and `loop_len_s`: the same points in seconds.

The intro+loop files also carry Vorbis comments `LOOPSTART`, `LOOPLENGTH` and `LOOPEND`, in samples. RPG Maker and some other engines read these tags automatically.

The crossfade at the seam is already baked into the audio. Engines must do a hard loop with no extra crossfade or fade.

## Wiring it in by engine

Find out which engine the game uses before choosing an approach.

- **Godot 4:** select the `intro+loop.ogg` file, then in the Import dock enable **Loop** and set **Loop Offset** to `loop_start_s`. Alternatively, in code set `stream.loop = true` and `stream.loop_offset = loop_start_s`. The loop end is the end of the file, so nothing else is needed. For `loop.ogg`, enable Loop with offset 0.
- **Unity:** `AudioSource.loop` can only loop a whole clip. For no intro, use `loop.ogg` with `loop = true`. With an intro, play `intro+loop.ogg` on source A once. Then schedule `loop.ogg` on source B with `loop = true`, using `B.PlayScheduled(startDsp + introLoopClip.samples / (double)introLoopClip.frequency)`. The join is seamless because `loop.ogg` equals `intro+loop.ogg[loop_start:]`. Set the import Load Type to Streaming or Compressed In Memory; don't force mono.
- **Web (Web Audio API):** decode `intro+loop.ogg` into an `AudioBuffer`, then use an `AudioBufferSourceNode` with `loop = true`, `loopStart = loop_start_s` and `loopEnd = loop_end_s`. Don't use `<audio loop>`, which leaves a gap. Safari cannot decode OGG Vorbis, so for Safari you would need to re-encode to AAC/M4A, and that adds encoder padding. In that case, prefer the loopStart/loopEnd approach and verify by ear.
- **Howler.js / Phaser:** these use Web Audio underneath. Use a sprite or marker spanning `[loop_start_s, loop_end_s]` with loop enabled, after playing the intro once.
- **GameMaker:** `audio_sound_loop_start(snd, loop_start_s)`, `audio_sound_loop_end(snd, loop_end_s)` and `audio_sound_loop(snd, true)`.
- **Engines that read RPG Maker-style tags:** just use `intro+loop.ogg`.

## Track notes (cut 2026-12-02)

Seam confidence is based on a spectral-similarity score and a blind listening check by Suno's listening model. That judge is not very reliable: it flagged about one in three untouched control clips as edited.

- **main theme (experimental):** genuine repeat with near-identical music. Highest confidence.
- **grassland / overworld (upbeat):** deliberately short loop (55 s), because longer loops sounded spliced. Lowest confidence, so audition it first.
- **All others:** good but imperfect matches. Suno varies the arrangement, so exact repeats rarely exist.
- `dungeon (puzzle).mp3` and `dungeon (puzzle) (1).mp3` are two different Suno takes, not duplicates.

## Re-cutting a loop

Script: `tools/make_loops.py`. It needs ffmpeg plus Python packages: `uv venv tools/.venv && uv pip install --python tools/.venv/bin/python librosa soundfile numpy scipy`.

- `tools/.venv/bin/python tools/make_loops.py` redoes every track.
- `tools/.venv/bin/python tools/make_loops.py "<file>.mp3"` redoes one track.

It rewrites that track's three OGGs and its entry in `loop_points.json`.

Knobs:
- `MIN_LOOP_FRAC` is the minimum loop length as a fraction of the song (default 0.45). `MIN_LOOP_FRAC_OVERRIDE` sets it per track; lower it to allow a shorter loop with a better match.
- `XF` is the seam crossfade (default 0.12 s).
- `SPAN` is how many beats must match after or before the seam (default 16).
- `tools/sections.json` holds Suno's bpm and meter per clip ID, used as a tempo hint.

Method, so you don't have to rediscover it:
- Each beat gets a feature of log-CQT at 4 sub-beat steps. A candidate seam pair A→B is scored by mean similarity over 16 beats after (and before) both points. Matching strongly on one side is enough.
- B is refined by waveform cross-correlation, then an equal-power crossfade is baked into the audio just before B.
- Things that did NOT work:
  - Short ±8-beat chroma/MFCC windows produced seams that sounded spliced.
  - Snapping seams to Suno's section labels made matches worse; the labels are only A/B.
- Score guide: about 0.9 is a true repeat, 0.6 is usable, and below 0.3 the seam will be audible.

If no good seam exists for a track, the untried idea is a Suno extension (`audio-extensions-create`). Continue the song from just before the loop end and steer it back into the opening theme, then look for the seam inside the extension. This costs Suno credits, so ask first. The Suno clip ID of each MP3 is in its ffprobe `comment` tag.

Before shipping a changed loop, check the wrap is click-free: the largest sample jump between the end and start of `loop.ogg` should be no bigger than normal sample-to-sample jumps. Also have a human listen to the seam test file.
