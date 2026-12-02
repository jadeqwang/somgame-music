# Writing Suno music for a new dungeon

This is for the dungeon-maker agent. Every dungeon gets two instrumental tracks: a **dungeon track**, which plays while the party solves puzzles, and a **boss track**. `build_prompts.py` contains 15 worked examples from LAN 3. Copy its `BASE`, `DUNGEON_TAIL`, `BOSS_TAIL`, `NEGATIVE` and the two `*_FORM` templates exactly, and fill in only the dungeon-specific parts.

## Rules

1. **Keep the shared base.** Every style starts with `BASE`: cinematic orchestral, close-miked acoustic instruments, organic, modern film score, lush cave reverb. This is what makes 50 generated dungeons sound like one game. It matches the existing main theme, overworld and puzzle tracks in this repo.
2. **Give each dungeon one or two signature sounds taken from its fiction.** Examples: chains and anvils for a gaol, a breathing pipe organ for an organ-mountain, glass bottles for storms kept in jars, guzheng and dizi for a dao-of-space sage, ragtime piano for a pinball hall. A signature sound is what makes a dungeon recognisable. Use the dungeon summary, the boss summary and the palette (dark and cool → minor; warm pinks and golds → brighter).
3. **The dungeon track supports thinking.** 70–110 BPM, a steady pulse, no big climaxes, and the signature sound kept soft. Use the A–B–A form.
4. **The boss track carries the same identity, at full intensity.** 138–165 BPM in a related minor key, with the signature sound turned into percussion or a riff. Name the three phases after the boss's actual stage names from the dungeon data. Suno doesn't sing bracketed tags, but it uses them to shape the sections.
5. **Write for looping:** full tempo from the first bar, no fade, and "seamless loop back to the start". Then cut the loop with `tools/make_loops.py` (see `CLAUDE.md`).
6. **Never name a real artist, film or game** in a prompt. Suno refuses these, and they also make the music derivative.
7. **Style is at most 1000 characters; aim for about 500.** Keep the order: base, mood, key, BPM, instruments, tail.

## Calling Suno (MCP)

- `audio-create` in custom mode: `title`, `style`, `lyrics` (the structure tags, starting with `[Instrumental]`), `instrumental: true`, `negative_style`. Each call returns 2 takes and costs credits.
- Pick a take: call `audio-listen` on each one and ask whether it matches the brief, whether there are vocals, and whether there are any long quiet stretches.
- **Optional, for a stronger link between the two tracks:** generate the dungeon track first, then make the boss track with `audio-covers-create` on the chosen dungeon take, using the boss style. A cover keeps the melody, so the boss fight plays the dungeon's theme at full intensity. The existing tracks in this repo were made with covers.
- Download the chosen takes, then run `tools/make_loops.py` to get gapless loop files and loop points.
