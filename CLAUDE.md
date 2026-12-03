# Notes for Claude: game music loops

This repo holds the music for a **browser game**. Your job here is usually one of these:
- wire the loops into the game;
- re-cut a loop someone dislikes;
- make music for new dungeons (see `prompts/GUIDE.md`).

## Layout

- **Repo root `*.mp3`:** the original Suno tracks (main theme, overworld, forest, puzzle dungeon) and the desert and mountain biome tracks (prompts in `prompts/biomes.json`). Their loops are in `loops/`.
- **`lan3/src/*.mp3`:** a puzzle track (`<Dungeon> - dungeon.mp3`) and a boss track (`<Dungeon> - boss.mp3`) for each LAN 3 dungeon. Their loops are in `lan3/loops/`.
- **`lan3/tracks.json`:** one entry per dungeon, with dungeon/boss names, loop points and Suno clip ids. The game can use this as its music manifest.
- **`prompts/`:** the Suno prompts that made the LAN 3 tracks, plus the guide for writing new ones.
- **`preview.html`:** a working reference implementation of gapless looping in the browser. Copy its `play()` function.
- **`tools/make_loops.py`:** finds loop points and renders the loop files.

## Loop files

Every loop folder has these files per track, at 48 kHz stereo, about 128 kbps:
- **`<name> - intro+loop.ogg` and `.m4a`:** the song from its start to the loop end, followed by 0.5 s of post-roll (what follows the loop point). The post-roll is there because lossy encoders smear the last few ms of a file.
  - **Loop at `loop_end_s`, never at the end of the file.** Web Audio does this with `loopStart`/`loopEnd`.
  - There are no separate loop-only files; they would double the download size.
- **`<name> - seam test.ogg`:** 8 s either side of the seam, for auditioning. Don't ship it.

Each folder's `loop_points.json` gives, per source MP3:
- `loop_start` and `loop_end` in samples at 48 kHz;
- `loop_start_s`, `loop_end_s` and `loop_len_s` in seconds.

The seam crossfade is already baked into the audio. Loop hard, with no engine crossfade.

## Wiring it into the browser game

- **Use the Web Audio API.** Fetch the file, `decodeAudioData` it, then play an `AudioBufferSourceNode` with `loop = true`, `loopStart = loop_start_s` and `loopEnd = loop_end_s`. That loop is sample-accurate and gapless. `preview.html` does exactly this.
- **Don't use `<audio loop>` or an `Audio()` element for music.** They leave an audible gap at every loop.
- **Pick the format by browser:** OGG Vorbis plays in Chrome, Edge and Firefox. Safari needs the `.m4a` (AAC) copies. Choose with `new Audio().canPlayType('audio/ogg; codecs="vorbis"')`, as `preview.html` does.
  - The AAC files were checked against the OGGs: after decoding they are sample-aligned (the encoder delay is trimmed by the file's edit list). If a loop still stutters in Safari, compare the decoded audio near `loop_start_s` with the OGG to find any offset, and shift `loopStart`/`loopEnd` by it.
- **Music changes** (entering a dungeon, the boss waking): run each track through its own `GainNode` and crossfade gains over about 1–2 s. Start the boss track from 0, so its intro plays.
- **Decoded tracks are big:** a 4-minute stereo track at 48 kHz is about 90 MB as float32. Decode only the current dungeon's two tracks, and drop the references when leaving.
- **Autoplay:** browsers block audio until a user gesture. Create or resume the `AudioContext` from the first click or keypress.
- **Libraries:** if the game uses Howler.js or Phaser, they use Web Audio underneath. Use a sprite or marker spanning `[loop_start_s, loop_end_s]` with loop on, after playing the intro once.

## Track notes

Seams were chosen by long-span spectral matching and spot-checked by Suno's listening model. That judge is unreliable: it flags about one in three untouched clips as edited. A person should audition the seams in `preview.html`.

**Which track plays where**
- **Character creation:** `main theme (extended)` plays while players are prompting custom characters with the Claude game master. Start it from 0 so the intro plays, and loop it as usual.

**Originals**
- Loops are 2 minutes or longer, except three songs too short to hold a clean 2-minute repeat. These keep shorter loops (`MIN_LOOP_S_OVERRIDE` in the script):
  - dungeon (puzzle) (1): 79 s;
  - grassland (upbeat): 55 s;
  - main theme (experimental): 106 s, which is a near-identical repeat.
- `dungeon (puzzle).mp3` and `dungeon (puzzle) (1).mp3` are two different takes, not duplicates.
- `main theme (extended).mp3` was extended on 2026-12-03 from 240 s to 335 s, because the original never repeated itself closely enough for a smooth seam. The original clip `22284d6c…` was continued at 215.6 s with a Suno extension (`eeb7aedb…`) that restates the opening, and the two were joined as `f8277dd5…`. The first 215.6 s are sample-identical to the old file. Its loop runs 97.0 → 260.5 s (163.5 s, score 0.74); the old loop was 139 s with a score of 0.42.

**LAN 3**
- The songs were generated at about 4 minutes, with a form that deliberately repeats the opening section later, so loops can run well past 2 minutes.
- `prompts/lan3_takes/*.json` records which of Suno's two takes was chosen for each track, and why.

## Re-cutting a loop

Setup (needs ffmpeg): `uv venv tools/.venv && uv pip install --python tools/.venv/bin/python librosa soundfile numpy scipy`

Commands:
- **Originals:** `tools/.venv/bin/python tools/make_loops.py` for all, or add `"<file>.mp3"` for one.
- **LAN 3:** `tools/.venv/bin/python tools/make_loops.py --out lan3/loops lan3/src/*.mp3`, then `python3 tools/build_lan3_manifest.py`.

Knobs:
- `MIN_LOOP_S`: the minimum loop length, 120 s.
- `MIN_LOOP_S_OVERRIDE` and `MIN_LOOP_FRAC_OVERRIDE`: per-track exceptions.
- `XF`: the seam crossfade, 0.12 s.
- `SPAN`: how many beats must match, 16.

How it works:
- Each beat gets a log-CQT feature at 4 sub-beat steps. A seam pair A→B is scored by mean similarity over 16 beats after (or before) both points. A strong match on one side is enough.
- B is refined by waveform cross-correlation, then an equal-power crossfade is baked in just before B.
- Score guide: about 0.9 is a true repeat, 0.6 is usable, and below 0.3 the seam will probably be audible.
- **What didn't work:**
  - short ±8-beat chroma/MFCC windows;
  - snapping seams to Suno's section labels, which are only A/B.

**If a track has no good seam:**
- Regenerate it. The forms in `prompts/build_prompts.py` ask Suno to repeat sections.
- Or extend it with `audio-extensions-create` (costs Suno credits; ask first). The Suno clip id of each MP3 is in its ffprobe `comment` tag, or in `lan3/tracks.json`.
- Downloading a song from Suno costs one download credit per song, so ask the user before downloading.

**Before shipping a changed loop:**
- Check the wrap is click-free in both formats: the largest sample jump from the sample just before `loop_end` to the one at `loop_start` should be no bigger than normal sample-to-sample jumps.
- Have a person listen in `preview.html`.
