# Game music

The original Suno tracks are in the root folder. The seamless game loops are in `loops/`:

- **`<name> - loop.ogg`:** loop the whole file.
- **`<name> - intro+loop.ogg`:** the intro plays once, then the file loops from `loop_start_s` to the end. The points are listed in `loops/loop_points.json`.
- **`<name> - seam test.ogg`:** 16 s with the loop point in the middle. Listen to check the loop sounds right.

To listen to the loops, open `preview.html` (details in that page). Use OGG, not MP3: MP3 adds a small gap every time it loops.

Wiring instructions for each engine, and how to re-cut a loop, are in `CLAUDE.md`. Your Claude reads that file automatically.
