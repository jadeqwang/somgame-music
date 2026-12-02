"""Find musically matching loop points in each track and render seamless game loops.

For each input file it writes, in ../loops/ (or --out DIR):
  <name> - intro+loop.ogg   intro, loop body, then 0.5 s post-roll; loop from loop_start to
                            loop_end (LOOPSTART/LOOPLENGTH/LOOPEND tags, in samples)
  <name> - intro+loop.m4a   the same in AAC, for Safari
  <name> - seam test.ogg    last 8 s of the loop followed by its first 8 s, to hear the seam
and loop_points.json with every choice made.
"""
import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "loops"
SR = 48000
AN_SR = 22050
HOP = 512
W = 8            # beats of context compared on each side of a seam
XF = 0.12        # seconds of equal-power crossfade at the seam
MIN_LOOP_FRAC = 0.45
MIN_LOOP_S = 120   # loops shorter than this get repetitive in a game
# original tracks too short to hold a clean 2-minute repeat: keep their shorter, cleaner loop
MIN_LOOP_S_OVERRIDE = {"dungeon (puzzle) (1)": 0, "grassland _ overworld (upbeat)": 0, "main theme (experimental)": 0}
# tracks whose only strong repeat is shorter (checked by ear test via Suno's listener)
MIN_LOOP_FRAC_OVERRIDE = {"grassland _ overworld (upbeat)": 0.3}


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "f32le",
         "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def beat_features(y, beats):
    chroma = librosa.feature.chroma_cqt(y=y, sr=AN_SR, hop_length=HOP)
    mfcc = librosa.feature.mfcc(y=y, sr=AN_SR, hop_length=HOP, n_mfcc=20)
    mfcc = (mfcc - mfcc.mean(1, keepdims=True)) / (mfcc.std(1, keepdims=True) + 1e-9)
    rms = librosa.feature.rms(y=y, hop_length=HOP)
    c = librosa.util.sync(chroma, beats, aggregate=np.median)
    m = librosa.util.sync(mfcc, beats, aggregate=np.mean)
    r = librosa.util.sync(rms, beats, aggregate=np.mean)
    c = c / (np.linalg.norm(c, axis=0, keepdims=True) + 1e-9)
    m = m / (np.linalg.norm(m, axis=0, keepdims=True) + 1e-9)
    return c.T, m.T, r[0]


def best_offset(mono, a, b, search):
    """Shift b (samples) so the audio after b lines up with the audio after a."""
    n = int(0.75 * SR)
    ref = mono[a - n // 3: a + n]
    best, best_d = -np.inf, 0
    for d in range(-search, search + 1, 4):
        seg = mono[b + d - n // 3: b + d + n]
        if len(seg) != len(ref):
            continue
        v = float(np.dot(ref, seg) / (np.linalg.norm(ref) * np.linalg.norm(seg) + 1e-9))
        if v > best:
            best, best_d = v, d
    for d in range(best_d - 4, best_d + 5):  # fine pass
        seg = mono[b + d - n // 3: b + d + n]
        v = float(np.dot(ref, seg) / (np.linalg.norm(ref) * np.linalg.norm(seg) + 1e-9))
        if v > best:
            best, best_d = v, d
    return best_d, best


SECTIONS = json.loads((Path(__file__).parent / "sections.json").read_text())


def suno_meta(path):
    tags = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment",
                           "-of", "default=nw=1:nk=1", str(path)],
                          capture_output=True, text=True).stdout
    for cid, meta in SECTIONS.items():
        if cid in tags:
            return meta
    return None


SUB = 4    # spectral frames per beat
SPAN = 16  # beats compared after (and before) each seam


def beat_spectra(y, beats):
    """Per-beat feature: log-CQT at SUB sub-beat steps, concatenated and unit-normalised."""
    cqt = np.abs(librosa.cqt(y, sr=AN_SR, hop_length=HOP, n_bins=84, bins_per_octave=12))
    cqt = librosa.amplitude_to_db(cqt, ref=np.max)
    cqt = cqt - cqt.mean(0, keepdims=True) * 0.0
    nb = len(beats) - 1
    sub = []
    for k in range(nb):
        edges = np.linspace(beats[k], beats[k + 1], SUB + 1).astype(int)
        sub.append(np.concatenate([cqt[:, edges[q]:max(edges[q + 1], edges[q] + 1)].mean(1)
                                   for q in range(SUB)]))
    F = np.array(sub)
    F = F - F.mean(0, keepdims=True)
    return F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9)


def find_loop(path):
    audio = decode(path)
    mono = audio.mean(1)
    y = librosa.resample(mono, orig_sr=SR, target_sr=AN_SR)
    meta = suno_meta(path)
    kw = dict(start_bpm=meta["bpm"], tightness=300) if meta else {}
    tempo, beats = librosa.beat.beat_track(y=y, sr=AN_SR, hop_length=HOP, trim=False, **kw)
    F = beat_spectra(y, beats)
    n = len(F)
    beat_s = librosa.frames_to_samples(beats[:n], hop_length=HOP) * SR // AN_SR
    rms = librosa.util.sync(librosa.feature.rms(y=y, hop_length=HOP), beats)[0][1:n + 1]
    loud = 20 * np.log10(rms + 1e-9)
    ok = loud > np.percentile(loud, 70) - 9

    S = F @ F.T
    def search(min_len):
        best = None
        box = np.ones(SPAN) / SPAN
        for L in range(8, n):
            d = np.diag(S, L)                    # d[i] = sim(beat i, beat i+L)
            if len(d) < 2 * SPAN:
                break
            after = np.convolve(d, box[::-1], "full")[SPAN - 1:SPAN - 1 + len(d)]  # mean d[i:i+SPAN]
            after[len(d) - SPAN + 1:] = -1
            before = np.full(len(d), -1.0)
            before[SPAN:] = after[:len(d) - SPAN]                                   # mean d[i-SPAN:i]
            for i in range(SPAN, len(d) - SPAN):
                j = i + L
                if beat_s[j] - beat_s[i] < min_len or j >= n - SPAN:
                    continue
                if not (ok[i - 1:i + 2].all() and ok[j - 1:j + 2].all()):
                    continue
                hi, lo = max(after[i], before[i]), min(after[i], before[i])
                score = 0.75 * hi + 0.25 * lo + 0.03 * (beat_s[j] - beat_s[i]) / len(audio)
                if best is None or score > best[0]:
                    best = (score, i, j, after[i], before[i])
        return best

    frac_len = MIN_LOOP_FRAC_OVERRIDE.get(Path(path).stem, MIN_LOOP_FRAC) * len(audio)
    best = search(max(frac_len, MIN_LOOP_S_OVERRIDE.get(Path(path).stem, MIN_LOOP_S) * SR))
    if best is None:  # song too short for a 2-minute loop: take the best that fits
        print(f"  note: {Path(path).name} is too short for a {MIN_LOOP_S}s loop", flush=True)
        best = search(frac_len)
    score, i, j, sa, sb = best
    a, b = int(beat_s[i]), int(beat_s[j])
    beat_len = int(np.median(np.diff(beat_s)))
    d, corr = best_offset(mono, a, b, search=beat_len // 6)
    b += d
    return audio, dict(tempo=float(np.atleast_1d(tempo)[0]), beat_i=int(i), beat_j=int(j),
                       beats=int(j - i), score=round(float(score), 4),
                       sim_after=round(float(sa), 3), sim_before=round(float(sb), 3),
                       seam_corr=round(corr, 3),
                       loop_start=a, loop_end=b, loop_start_s=round(a / SR, 3),
                       loop_end_s=round(b / SR, 3), loop_len_s=round((b - a) / SR, 3))


def render(audio, a, b):
    xf = int(XF * SR)
    out = audio[:b].copy()
    t = np.linspace(0, np.pi / 2, xf, dtype=np.float32)[:, None]
    out[b - xf:b] = np.cos(t) * audio[b - xf:b] + np.sin(t) * audio[a - xf:a]
    peak = np.abs(out).max()
    if peak > 0.999:
        out *= 0.999 / peak
    return out


def write_ogg(path, data, tags=()):
    tmp = path.with_suffix(".wav")
    sf.write(tmp, data, SR, subtype="FLOAT")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "libvorbis", "-q:a", "4"]
    for k, v in tags:
        cmd += ["-metadata", f"{k}={v}"]
    subprocess.run(cmd + [str(path)], check=True)
    if "seam test" not in path.name:  # AAC copy for Safari, which can't decode OGG Vorbis
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "aac", "-b:a", "128k",
                        "-movflags", "+faststart", str(path.with_suffix(".m4a"))], check=True)
    tmp.unlink()


def main(files, OUT=OUT):
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "loop_points.json"
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for f in files:
        f = Path(f)
        name = f.stem
        audio, info = find_loop(f)
        a, b = info["loop_start"], info["loop_end"]
        out = render(audio, a, b)
        # A browser game loops intro+loop directly with Web Audio (loopStart/loopEnd), so no
        # separate loop-only file is written; it would double the download size.
        # Half a second of post-roll (what follows the loop point) after loop_end: lossy encoders
        # smear the last few ms of a file, so the real loop end must not be the file end.
        # Players loop at loop_end (Web Audio loopEnd), never at the end of the file.
        post = out[a:a + SR // 2]
        write_ogg(OUT / f"{name} - intro+loop.ogg", np.concatenate([out, post]),
                  tags=[("LOOPSTART", a), ("LOOPLENGTH", b - a), ("LOOPEND", b)])
        body = out[a:b]
        k = 8 * SR
        write_ogg(OUT / f"{name} - seam test.ogg", np.concatenate([body[-k:], body[:k]]))
        report[f.name] = info
        report_path.write_text(json.dumps(report, indent=2))
        print(f.name, json.dumps(info), flush=True)


if __name__ == "__main__":
    # usage: make_loops.py [--out DIR] [files...]   (default: every MP3 in the repo root -> loops/)
    args = sys.argv[1:]
    out = OUT
    if args[:1] == ["--out"]:
        out, args = Path(args[1]).resolve(), args[2:]
    main(args or sorted(ROOT.glob("*.mp3")), out)
