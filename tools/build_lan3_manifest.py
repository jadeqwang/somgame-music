"""Writes lan3/tracks.json for preview.html: one entry per dungeon, with the loop points
of its dungeon and boss tracks (from lan3/loops/loop_points.json) and the Suno clip ids
(from prompts/lan3_takes/*.json)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
prompts = json.loads((ROOT / "prompts/lan3.json").read_text())
points = json.loads((ROOT / "lan3/loops/loop_points.json").read_text())
takes = {}
for f in sorted((ROOT / "prompts/lan3_takes").glob("*.json")):
    takes.update(json.loads(f.read_text()))

out = []
for p in prompts:
    entry = dict(id=p["id"], dungeon=p["dungeon"], boss=p["boss"], epithet=p["epithet"],
                 heroes=p["heroes"], tracks={})
    for kind in ("dungeon", "boss"):
        stem = f"{p['dungeon']} - {kind}"
        pt = points.get(stem + ".mp3")
        if not pt:
            continue
        entry["tracks"][kind] = dict(stem=stem, loop_start=pt["loop_start"], loop_end=pt["loop_end"],
                                     suno_clip=takes.get(p["id"], {}).get(kind, {}).get("chosen"))
    if entry["tracks"]:
        out.append(entry)
(ROOT / "lan3/tracks.json").write_text(json.dumps(out, indent=2))
print(f"{len(out)} dungeons, {sum(len(e['tracks']) for e in out)} tracks")
