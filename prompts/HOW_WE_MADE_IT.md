# How we made the LAN 3 music

Answers to questions from Kenton's agent, checked against the session logs from 2 December 2026. To write music for a new dungeon, see `GUIDE.md`.

## Where the prompts are

All in `prompts/`:
- `lan3.md` / `lan3.json`: all 30 LAN 3 prompts.
- `build_prompts.py`: the templates.
- `GUIDE.md`: how to write new ones.
- `lan3_takes/*.json`: both takes of every track, with scores and why we chose one.
- `biomes.json`: the desert and mountain prompts.

## 1. Can another model hear a take without spending a download?

Not through the Suno MCP tools we used. We never judged takes by ear: Suno's own listening tool described them to us in text, which is free.

- `audio-create` returns clip IDs. `audio-retrieve` adds a suno.com page link, but no audio file. `audio-listen` returns only text.
- `audio-download` gives a real file, at one download credit per song. Judging both takes by ear therefore costs 2 credits per track instead of 1.
- Suno's docs mention a `/stream` endpoint in its API. It isn't one of the MCP tools, and we haven't tried it.
- Astra can already hear the 30 chosen takes, because their MP3s are in `lan3/src/`. In our setup, Astra needs the audio wrapped in an MP4 (a black frame is fine), using Codex's Video Understanding connector and `-m gpt-6.3-astra`.
- To save credits, let `audio-listen` reject bad takes, then download both only when it's close.

## 2. What did we take from the showcase?

Text only, from `data.json`: dungeon and boss summaries, stage names, room descriptions, heroes, traits and palette hex codes. We didn't look at any images.

## 3. What did we ask `audio-listen`, and how far did we trust it?

We asked this, with small wording changes between agents. Square brackets mark the parts that varied by track:

> This is meant to be a looping [puzzle-dungeon background track | boss-fight track] for a game. Brief: [shortened style text]. Judge: (1) any vocals or sung words? (2) how well it matches the brief, (3) [is it calm and unobtrusive without big climaxes | is it intense and driving throughout], (4) any long quiet stretches, fade-out, or abrupt change of genre, (5) does a section near the start come back clearly later (at least 2 minutes later), so it would loop well. End with a JSON block: {"vocals": true|false, "fit": 1-10, "loopable": 1-10, "problems": "short"}

We trusted it to screen takes, not to judge quality:
- **Useful for:** flagging vocals, fade-outs and poor matches.
- **Scores bunch up:** most were 7–9, and 7 of the 30 pairs tied on both scores.
- **`loopable` is weak:** it barely tracked the seam quality our loop script measured (correlation about 0.2 over the 30 chosen takes). Use `tools/make_loops.py` for that.
- **Bad at hearing edits:** in a separate test, it called about 1 in 3 untouched clips edited.

## 4. Did we run three subagents, and how long did a dungeon take?

Yes, three Sonnet agents with 5 dungeons each. All 15 dungeons took just under 18 minutes, including downloads. That's about 3 minutes per dungeon for each agent. Cutting the loops was extra.

## 5. Credits, failures, refusals and rate limits

- **Song credits:** 410, at 10 per call (2 takes). The final 30 tracks used 300. The other 110 went on a test and a first run we stopped to ask for longer songs.
- **Download credits:** 30, one per chosen take.
- **Refusals:** none, and no track had to be regenerated.
- **Rate limits:** lots, all solved by retrying.
  - Three agents submitting at once got "songs are starting too quickly", so space the calls out and retry with the same `idempotency_key`.
  - Downloads were also limited.
  - `audio-listen` allows 5 unanswered questions at a time.
- **File names:** one agent named its boss files after the boss instead of the dungeon, so check names.

## 6. Were any LAN 3 boss tracks made as covers?

No, all 30 were made from scratch with `audio-create`. Covers are only a suggestion in `GUIDE.md`; some of Jade's original tracks were made that way.

## 7. Did Jade give any musical direction?

Very little:
- **Before the run:** Jade asked for dungeon and boss music for each dungeon.
- **During the run:** Jade asked for loops longer than 1–2 minutes, and said the game runs in a browser.

Claude chose the instruments, keys and tempos from the dungeon text, and took the shared sound from the style prompts on Jade's existing tracks.
