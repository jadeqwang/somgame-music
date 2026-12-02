"""Builds Suno prompts (dungeon + boss music) for each LAN 3 dungeon.

Source of truth is DUNGEONS below; run `python3 prompts/build_prompts.py` to regenerate
prompts/lan3.json (machine-readable, maps 1:1 onto Suno audio-create fields) and
prompts/lan3.md (for people).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent

# Shared across the whole soundtrack, taken from the existing tracks' Suno styles,
# so every dungeon still sounds like the same game.
BASE = ("cinematic orchestral game score, close-miked acoustic instruments, organic, "
        "modern film score, lush cave reverb")
DUNGEON_TAIL = ("calm, curious puzzle music, unobtrusive, leaves room to think, steady pulse, "
                "no big climaxes, seamless loop back to the first bar, instrumental")
BOSS_TAIL = ("boss battle music, urgent and driving, full tempo from the first bar, "
             "no slowdowns, no breakdowns to silence, seamless loop back to the first bar, instrumental")
NEGATIVE = "vocals, sung lyrics, spoken word, EDM drop, dubstep, lo-fi, fade out, long ambient intro"

# Long songs (~4 min) whose middle repeats the opening material, so a loop of
# well over 2 minutes can be cut between the first and the last statement of Theme A.
DUNGEON_FORM = """[Instrumental]
[Mood: {mood}]

[Short Intro: {intro}, full tempo within two bars]

[Theme A: {a}]

[Theme B: {b}]

[Theme A: {a2}]

[Development: new variation on Theme B, same tempo and energy]

[Theme B: {b}]

[Theme A: {a}, same as the first time]

[Theme B: {b}]

[Outro: keep the pulse going, seamless loop back to Theme A, no fade, no ending]"""

BOSS_FORM = """[Instrumental]
[Mood: {mood}]

[Short Intro: {intro}, full tempo from the first bar]

[Phase 1 - {s1}: {p1}]

[Phase 2 - {s2}: {p2}]

[Phase 3 - {s3}: {p3}]

[Phase 1 - {s1}: {p1}, same as the first time]

[Phase 2 - {s2}: {p2}]

[Phase 3 - {s3}: {p3}, biggest]

[Phase 1 - {s1}: {p1}]

[Outro: no slowdown, seamless loop back to Phase 1, no fade, no ending]"""

DUNGEONS = [
    dict(
        id="kanek-1", dungeon="The Fetterdeep", boss="the Oatheater", epithet="Gaoler of Broken Oaths",
        heroes="Kanek",
        why="A deep stone gaol of storm-forged chains; slate-indigo with amber glow. Chains and anvils are the signature sound, amber is a lone horn.",
        d_style="brooding and patient, D minor, 84 BPM, rattling chain and soft anvil percussion, low pizzicato basses like dripping water, felt piano ostinato, contrabassoon, a lone French horn phrase glowing warm amber, distant rolling thunder",
        d=dict(mood="deep stone gaol, ancient chains, quiet menace",
               intro="low pizzicato drips and a single chain rattle",
               a="felt piano ostinato over low strings, chain percussion keeping time",
               b="the lone horn phrase rises warm and amber, harp answers",
               a2="ostinato returns with soft anvil strikes and distant thunder"),
        b_style="heavy and furious, D minor, 150 BPM, anvil strikes on every downbeat, rattling chain percussion, war drums, snarling low brass, driving spiccato string ostinato, a bright golden trumpet motif fighting the low brass, thunder-crack cymbals",
        b=dict(mood="chained demon gaoler, iron and lightning",
               intro="three anvil hits and a chain crash",
               s1="Bound", p1="lumbering low brass riff dragging against chains, stomping drums",
               s2="The Gold Oath", p2="golden trumpet motif rises against the low brass, strings tug back and forth",
               s3="Unbound", p3="full fury, faster ostinato, anvils and thunder, horns roaring")),
    dict(
        id="kanek-2", dungeon="The Sunken Pharos", boss="the Unblinking", epithet="The Lamp That Never Sleeps",
        heroes="Kanek",
        why="A lighthouse swallowed by sea and cave; mossy green dark with gold light. Sweeping beams become sweeping string swells; foghorn brass.",
        d_style="eerie but wondrous, A minor, 76 BPM, slow string swells that sweep up and down every four bars like a lighthouse beam, glass harmonica, harp arpeggios, distant foghorn tuba, sea-swell cymbal rolls, breathy wooden flute",
        d=dict(mood="drowned lighthouse in a cave, a lamp still awake in the dark",
               intro="a lone foghorn tone and harp",
               a="sweeping string swells with glass harmonica melody",
               b="breathy flute over harp arpeggios, a slow bell tolls",
               a2="the sweeping swells return, foghorn underneath"),
        b_style="blazing and relentless, A minor, 140 BPM, sweeping string runs like searchlight beams, booming foghorn brass, tolling bronze bell, shimmering glass harmonica highs, pounding timpani, crackling cymbal swells",
        b=dict(mood="a giant glass eye burning with storm light",
               intro="bell toll and a blazing string sweep",
               s1="Lidded", p1="tense pulsing strings, each sweep opening into a brass blast",
               s2="Blinded", p2="narrow and claustrophobic, ticking percussion, glare in high glass",
               s3="Unblinking", p3="nonstop sweeping runs, full brass, a white-hot cymbal swell every eight bars")),
    dict(
        id="kanek-4n72-moss-0wnp-verdana-4uwv-zizi-1", dungeon="The Windpipes", boss="the Howl", epithet="The Organ's Great Stop",
        heroes="Kanek, Moss, Bryony, Zizi",
        why="A mountain carved into a breathing organ; sandstone and bronze. Pipe organ that inhales and exhales, pan flute, gusts.",
        d_style="awe and ancient breath, F Dorian, 80 BPM, pipe organ chords that swell and exhale like breathing, pan flute melody, wind gusts, bronze chimes, low strings, frame drum heartbeat",
        d=dict(mood="a mountain that breathes, carved into an organ",
               intro="one long organ breath in and out",
               a="pan flute melody over breathing organ chords",
               b="bronze chimes and low strings, gusts sweeping across",
               a2="the flute melody returns, the organ breathing fuller"),
        b_style="ferocious and gusting, F minor, 160 BPM, pounding pipe organ riff with full orchestra, gusting string glissandos, taiko and stone-block percussion, howling brass, swirling flutes",
        b=dict(mood="a giant stone head blowing gales",
               intro="a huge organ blast",
               s1="Single gales", p1="organ riff and taiko, string glissandos like gusts, short breath-catch stabs",
               s2="Breaking stone", p2="cracking stone percussion, gusts doubled, flutes swirling like dust devils",
               s3="The cross", p3="everything at once, organ full, brass howling in four directions")),
    dict(
        id="kanek-4n72-vela-15tz-verdana-4uwv-zizi-1", dungeon="The Drowned Dynamo", boss="the Tempest Engine", epithet="The Dynamo with One Eye Open",
        heroes="Kanek, Vela, Bryony, Zizi",
        why="A flooded storm-works powerhouse; copper and rust with yellow sparks. Machinery rhythm, electric hum, col legno.",
        d_style="industrial wonder, E minor, 96 BPM, machinery ostinato of metal percussion and col legno strings, low electrical hum drone, clarinets, felt piano, dripping water, copper chimes",
        d=dict(mood="flooded old powerhouse, machines half awake",
               intro="a clicking machine rhythm starts up",
               a="col legno ostinato and metal percussion, clarinet melody",
               b="felt piano and copper chimes over the hum drone",
               a2="the machine rhythm returns with low strings"),
        b_style="relentless engine, E minor, 150 BPM, hammering metal percussion, surging string crescendos like electric current, brass stabs, crackling cymbals, driving timpani, humming low drone",
        b=dict(mood="a giant copper dynamo with one lightning eye",
               intro="the engine roars up to speed",
               s1="Idle current", p1="steady machine groove, surging strings, brass stabs",
               s2="Thrown sleds", p2="heavier metal hits, cracking cymbals, frantic strings",
               s3="Runaway", p3="double-time drums, current racing round the orchestra, brass at full power")),
    dict(
        id="kanek-4n72-zizi-1", dungeon="The Thunderworks", boss="the Wirewidow", epithet="Spinner of the Storm Jar",
        heroes="Kanek, Zizi",
        why="Storms kept in glass jars; slate, steel blue and copper. Glass bottles, celesta sparks, spidery pizzicato.",
        d_style="curious and inventive, G minor, 100 BPM, tiptoeing pizzicato strings, glass bottle percussion, celesta sparks, clarinet melody, soft crackling textures, harp",
        d=dict(mood="old storm-works where lightning is kept in jars",
               intro="glass bottle taps and pizzicato",
               a="clarinet melody over tiptoeing pizzicato",
               b="celesta sparks and harp, a jar hums",
               a2="the clarinet returns with glass percussion"),
        b_style="creepy chase, G minor, 155 BPM, skittering staccato strings like eight legs, harpsichord ostinato, glass chime crashes, crackling storm cymbals, snarling low brass, pounding drums",
        b=dict(mood="a giant spider with a storm-filled glass belly",
               intro="skittering strings drop from above",
               s1="The hanging", p1="creeping suspended dread, harpsichord ostinato, glass crashes",
               s2="The cracked rings", p2="frantic, cracking glass hits, brass stabs",
               s3="Unstrung", p3="full-speed chase, galloping strings and drums")),
    dict(
        id="moss-0wnp-vela-1", dungeon="The Star Orchard", boss="the Starveling", epithet="The Star in the Stump",
        heroes="Moss, Vela",
        why="A drowned orchard grown from a fallen star; night violet and pink. Celesta, glass harp, crystal bells.",
        d_style="dreamy and starry, D-flat Lydian, 72 BPM, celesta and harp, breathy wooden flute melody, crystal bells, warm cello, soft wordless choir pad, still water",
        d=dict(mood="drowned orchard of star fruit under the hills",
               intro="celesta twinkle and harp",
               a="breathy flute melody over celesta and harp",
               b="warm cello line, crystal bells",
               a2="flute returns with a soft choir pad"),
        b_style="cosmic hunger, C-sharp minor, 138 BPM, pulsing low strings, celestial wordless choir, ringing bells, a falling-star brass motif, booming timpani, glittering celesta runs",
        b=dict(mood="a hungry star clenched in black roots",
               intro="a falling brass glissando and a bell",
               s1="Caged", p1="pulsing strings and choir, bells marking each charge",
               s2="Rooted", p2="heavier low brass, dragging string swells",
               s3="The Eye", p3="burning red, heartbeat timpani, brass motif blazing")),
    dict(
        id="moss-0wnp-verdana-1", dungeon="The Drowned Orchard", boss="the Gnawroot", epithet="Devourer Beneath the Orchard",
        heroes="Moss, Bryony",
        why="A sunken orchard with something gnawing underneath; earthy browns. Woody marimba, cello, frame drum.",
        d_style="melancholy and earthy, B minor, 82 BPM, woody marimba, low cello melody, bass clarinet, recorder, dripping water, soft frame drum",
        d=dict(mood="a drowned orchard, something gnawing under the floor",
               intro="marimba and a water drip",
               a="cello melody over marimba",
               b="recorder and bass clarinet, a faint gnawing rhythm",
               a2="cello returns with frame drum"),
        b_style="burrowing menace, B minor, 148 BPM, rumbling low drums, gnawing col legno strings, bass marimba, rising tremolo strings before each strike, heavy horns, thudding impacts",
        b=dict(mood="a house-sized grub-wyrm bursting from the ground",
               intro="a rumble rising from underground",
               s1="Burrow and lunge", p1="rumbling drums, tremolo rises and horn strikes",
               s2="Windfall", p2="thudding impacts, faster gnawing strings",
               s3="Cave-in", p3="collapsing percussion, frantic paired strikes, full horns")),
    dict(
        id="moss-1", dungeon="The Bramble Den", boss="Old Gullet", epithet="The Toad Who Swallows Grudges",
        heroes="Moss",
        why="A mossy grotto where bear cubs hide from a giant toad; slate and orange. Warm and protective, then a stomping comic-menacing toad.",
        d_style="warm, playful and protective, G major, 96 BPM, tiptoeing bassoon and pizzicato, flute and ocarina melody, hand drum, soft harp, cozy",
        d=dict(mood="a mossy grotto where cubs hide in brambles",
               intro="pizzicato and a hand drum",
               a="flute and ocarina melody over pizzicato",
               b="tiptoeing bassoon, harp",
               a2="flute melody returns, warm strings"),
        b_style="comic menace, D minor, 140 BPM, stomping tuba and contrabassoon, croaking low brass, timpani belly slams, frantic strings, slapstick percussion",
        b=dict(mood="a great horned cave toad",
               intro="a timpani slam and croak",
               s1="Tongue and slam", p1="stomping tuba and timpani slams",
               s2="Spawning", p2="busy staccato strings, woodwinds hatching",
               s3="Gorging", p3="faster and heavier, double slams, full brass")),
    dict(
        id="vela-1", dungeon="The Gorger's Larder", boss="the Gorger", epithet="Glutton of the Stolen Sacks",
        heroes="Vela",
        why="Raiding a giant toad's stolen-food larder, built around a space-cadet chef; teal and cream. A comic sneaky heist with kitchen percussion and a hint of retro sci-fi.",
        d_style="light comedic sneaky heist, F major, 104 BPM, sneaky pizzicato and bassoon, woodblocks, pots-and-pans percussion, clarinet, a hint of retro sci-fi theremin-like glide",
        d=dict(mood="sneaking through a glutton's larder",
               intro="woodblock and pizzicato",
               a="sneaky bassoon over pizzicato",
               b="clarinet and pot taps, sci-fi glide",
               a2="bassoon returns with kitchen percussion"),
        b_style="comic but tense, F minor, 145 BPM, oompah tuba driving the orchestra, pots-and-pans hits, trombone slides, booming timpani, galloping strings",
        b=dict(mood="a cottage-sized toad on a heap of stolen sacks",
               intro="a trombone slide and a pot crash",
               s1="The Feast", p1="oompah tuba and belly-flop timpani",
               s2="Dripping Ceiling", p2="falling-rock timpani, double flops",
               s3="Vermin", p3="skittering strings, full brass")),
    dict(
        id="vela-2", dungeon="The Moonfold", boss="the Duskwing", epithet="Calf-Thief of the High Pasture",
        heroes="Vela",
        why="Glowing mooncalves in a hidden pasture, hunted by a bat-drake; indigo, crimson and cream. A moonlit waltz lullaby, then swooping wings.",
        d_style="moonlit pastoral lullaby, E-flat major, gentle 3/4 waltz at 84 BPM, harp, alto flute, celesta, soft tinkling bells, warm horn, felt piano",
        d=dict(mood="glowing mooncalves dozing on moss",
               intro="harp and soft bells",
               a="alto flute waltz melody",
               b="celesta and warm horn",
               a2="the waltz returns with felt piano"),
        b_style="aerial predator, C minor, 150 BPM, swooping string runs, beating-wing timpani, crimson brass, tug-of-war crescendos, gusting winds",
        b=dict(mood="a barn-wide bat-drake stooping from the dark",
               intro="a wing-beat timpani roll",
               s1="The Stray", p1="swooping strings and beating timpani",
               s2="The Byres", p2="gusting winds and tug-of-war crescendos",
               s3="Wary", p3="tense and sparse, then crimson brass strikes")),
    dict(
        id="verdana-1", dungeon="The Rootdeep", boss="the Blightmaw", epithet="The Flower That Ate the Heartwood",
        heroes="Bryony",
        why="A druid garden drained by a parasite flower; violet, bone and black. An oboe lament with creaking wood; the Heartwood answers with heroic horns.",
        d_style="melancholy and sickly, E Phrygian, 78 BPM, oboe lament, bass clarinet, creaking col legno strings, low drones, sap drips, soft harp",
        d=dict(mood="a dried-out druid garden",
               intro="a creak and a sap drip",
               a="oboe lament over creaking strings",
               b="bass clarinet and harp, low drone",
               a2="the oboe returns with soft strings"),
        b_style="grotesque, E minor, 142 BPM, dissonant string clusters, thorny staccato, wordless choir, heartbeat timpani, heroic horns rising when roots seize",
        b=dict(mood="a colossal parasite corpse-flower",
               intro="a dissonant string stab",
               s1="Pods by the buds", p1="thorny staccato and heartbeat timpani, horns rising",
               s2="Creeping pods", p2="crawling low strings, paired lashes",
               s3="Rot and one bud", p3="spiralling dissonance, full horns")),
    dict(
        id="verdana-2", dungeon="The Glimmerwarren", boss="the Duskmother", epithet="She Who Eats the Light",
        heroes="Bryony",
        why="Lamp-beetles running glowing trails, a light-eating moth; violet, silver and amber. Glockenspiel lamps against dark strings; flute trills for wings.",
        d_style="hushed glowing trails in gloom, A minor, 88 BPM, glockenspiel ostinato that runs in rounds, flute flutter-tongue, low dark strings, felt piano",
        d=dict(mood="glowing beetle trails in a gloomy warren",
               intro="glockenspiel rounds",
               a="glockenspiel ostinato over low strings",
               b="flute flutter-tongue and felt piano",
               a2="the rounds return"),
        b_style="hunt in darkness, A minor, 140 BPM, fluttering tremolo strings and flute trills like wings, deep drones, a bright glockenspiel light motif cutting through, timpani",
        b=dict(mood="a colossal moth that eats light",
               intro="fluttering wing trills",
               s1="Light under her", p1="fluttering strings and glockenspiel light motif",
               s2="Lures and shades", p2="deeper drones, decoy flutters",
               s3="The dark", p3="sparse and ominous, heartbeat, the light motif guttering")),
    dict(
        id="wuyin-1", dungeon="The Hollow of Folds", boss="the Hollow Sage", epithet="Half-Folded Into the Void",
        heroes="Wuyin",
        why="A sage of the dao of space half-folded into the void; olive, violet and deep teal. Guzheng, dizi and erhu inside the orchestra, singing bowls, reversed swells.",
        d_style="meditative and uncanny, D minor pentatonic, 70 BPM, guzheng, dizi, singing bowls, reversed reverb swells, sparse low strings",
        d=dict(mood="a cave of hanging void curtains",
               intro="a singing bowl and a reversed swell",
               a="guzheng over sparse strings",
               b="dizi melody with singing bowls",
               a2="guzheng returns with reversed swells"),
        b_style="xianxia battle, D minor, 150 BPM, driving guzheng and pipa tremolo with orchestra, taiko, erhu lead, gong hits, reversed void swells",
        b=dict(mood="a hovering stone sage with a void heart",
               intro="a gong and taiko",
               s1="The binding", p1="guzheng tremolo and taiko, erhu lead",
               s2="The held binding", p2="tense pipa and strings",
               s3="The heart", p3="full orchestra, gongs, void swells")),
    dict(
        id="zizi-1", dungeon="The Lumen Cistern", boss="the Glare", epithet="The Neon Jelly That Drank the City's Light",
        heroes="Zizi",
        why="A flooded cistern of dark neon tubes and a glass-and-neon jellyfish; lilac, cyan and magenta. The only dungeon where synths join the orchestra.",
        d_style="luminous, aquatic and mysterious, F-sharp minor, 90 BPM, soft analog synth arpeggio with harp and flute, glassy pads, water drips",
        d=dict(mood="a flooded cistern of dark neon tubes",
               intro="a synth arpeggio and a water drip",
               a="flute over synth arpeggio and harp",
               b="glassy pads and harp",
               a2="the arpeggio returns, the neon slowly relighting"),
        b_style="neon battle, F-sharp minor, 150 BPM, pulsing synth bass with orchestral strings, bright brass, shimmering arpeggios, laser-like string swoops",
        b=dict(mood="a house-sized glass-and-neon jellyfish",
               intro="a neon synth stab",
               s1="Line, ring, dive", p1="pulsing synth bass, string swoops, a plunging dive",
               s2="Lighthouse", p2="sweeping brass, double dives",
               s3="Glare pools", p3="bursting synth stabs, full orchestra")),
    dict(
        id="zizi-2", dungeon="The Tilt Hall", boss="the House", epithet="The Machine That Always Wins",
        heroes="Zizi",
        why="An old game hall that is a pinball machine; brass, brown and hot pink. Ragtime piano and ratchets, then big-band brass for the boss.",
        d_style="playful and mechanical, swing, B-flat major, 112 BPM, ragtime piano, pizzicato, ratchet clicks, bells, clarinet",
        d=dict(mood="an old game hall of brass lanes and steel balls",
               intro="ratchet clicks and a bell",
               a="ragtime piano and clarinet",
               b="pizzicato and bells",
               a2="ragtime piano returns"),
        b_style="high-energy carnival, B-flat minor, 165 BPM, big-band brass hits with orchestra, frantic ragtime piano, bells, slapstick percussion",
        b=dict(mood="a grinning brass cabinet playing pinball with you",
               intro="a bell and a brass hit",
               s1="Lanes and bumpers", p1="ragtime piano and brass hits",
               s2="Multiball", p2="bouncing percussion, frantic piano",
               s3="Full tilt", p3="everything at once, full brass")),
]


def build():
    out = []
    for d in DUNGEONS:
        out.append(dict(
            id=d["id"], dungeon=d["dungeon"], boss=d["boss"], epithet=d["epithet"], heroes=d["heroes"], why=d["why"],
            dungeon_track=dict(
                title=f"{d['dungeon']} (dungeon)",
                style=f"{BASE}, {d['d_style']}, {DUNGEON_TAIL}",
                lyrics=DUNGEON_FORM.format(**d["d"]),
                negative_style=NEGATIVE, instrumental=True, duration=240),
            boss_track=dict(
                title=f"{d['boss']} (boss)",
                style=f"{BASE}, {d['b_style']}, {BOSS_TAIL}",
                lyrics=BOSS_FORM.format(**d["b"]),
                negative_style=NEGATIVE, instrumental=True, duration=240),
        ))
    for o in out:
        for t in ("dungeon_track", "boss_track"):
            assert len(o[t]["style"]) <= 1000, (o["id"], t, len(o[t]["style"]))
    (HERE / "lan3.json").write_text(json.dumps(out, indent=2))

    md = ["# Suno prompts: LAN 3 dungeons and bosses", "",
          "Generated from `build_prompts.py`. Each track maps onto Suno's audio-create in custom mode: "
          "`style`, `lyrics` (structure tags only; it's instrumental), `title`, `negative_style`, `instrumental: true`.", ""]
    for o in out:
        md += [f"## {o['dungeon']} / {o['boss']}, {o['epithet']}", "",
               f"*Heroes: {o['heroes']}.* {o['why']}", ""]
        for t, label in (("dungeon_track", "Dungeon"), ("boss_track", "Boss")):
            tr = o[t]
            md += [f"**{label}: {tr['title']}**", "", "Style:", "```", tr["style"], "```",
                   "Lyrics (structure):", "```", tr["lyrics"], "```", ""]
    (HERE / "lan3.md").write_text("\n".join(md))


if __name__ == "__main__":
    build()
