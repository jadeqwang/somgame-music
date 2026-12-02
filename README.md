# Game music

The original Suno tracks are in the root folder; their seamless game loops are in `loops/`. Each LAN 3 dungeon has a puzzle track and a boss track in `lan3/` (loops in `lan3/loops/`). Each loop comes as OGG and as `.m4a` for Safari:

- **`<name> - intro+loop.ogg`:** the intro plays once, then playback loops from `loop_start_s` to `loop_end_s`. The points are listed in each folder's `loop_points.json`.
- **`<name> - seam test.ogg`:** 16 s with the loop point in the middle. Listen to check the loop sounds right.

To listen to the loops, open `preview.html` (details in that page). Use OGG, not MP3: MP3 adds a small gap every time it loops.

Wiring instructions for each engine, and how to re-cut a loop, are in `CLAUDE.md`. Your Claude reads that file automatically.
