#!/usr/bin/env python3
"""
Render the two preview demos in previews/ from the pack samples.

The EP-2350 can't be driven from a computer, so these are offline renders: the
pack's own samples played through simple software models of each position
(clean, low-end saturation with a beat pulse, ring-mod rotor with 16th echoes,
dark dotted-8th tunnel; clean, octave shimmer hall, beat-rate pump with 8th
echoes, fifth-to-octave harmony with ping-pong echoes). They show what each
position is for; the hardware's exact sound will differ.

Each preview walks through the four positions, two bars each: 0 → 1 → 2 → 3.

    python3 tools/render_previews.py     # needs numpy, scipy and ffmpeg (for mp3)
"""
import os
import shutil
import subprocess
import wave

import numpy as np
from scipy.signal import lfilter

SR = 22050
CP_BEAT = 60 / 130
NE_BEAT = 60 / 140
CP_BAR = 4 * CP_BEAT
NE_BAR = 4 * NE_BEAT
CP_DIR = "Concrete-Pulse/fx-mic-disk"
NE_DIR = "Neon-Euphoria/fx-mic-disk"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "previews")


def load(folder, n):
    with wave.open(os.path.join(ROOT, folder, f"{n}.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def tile(x, seconds):
    reps = int(np.ceil(seconds * SR / len(x)))
    return np.tile(x, reps)[: int(seconds * SR)]


def lp_sweep(x, cut, passes=2):
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    k = 1 - np.exp(-2 * np.pi * cut / SR)
    for _ in range(passes):
        y = np.empty_like(x)
        prev = 0.0
        for i in range(len(x)):
            prev += k[i] * (x[i] - prev)
            y[i] = prev
        x = y
    return x


def hp_sweep(x, cut):
    return x - lp_sweep(x, cut, 1)


def delay(x, time, fb, wet, cross=0.0, damp=3000.0, tail=3.0):
    """Two cross-coupled delay lines summed to mono, filtered repeats."""
    x = np.concatenate([x, np.zeros(int(tail * SR))])
    d = int(time * SR)
    wet = np.broadcast_to(np.asarray(wet, float), x.shape)
    fb = np.broadcast_to(np.asarray(fb, float), x.shape)
    a, b = np.zeros(len(x)), np.zeros(len(x))
    k = 1 - np.exp(-2 * np.pi * damp / SR)
    la = lb = 0.0
    for i in range(d, len(x)):
        ina = x[i - d] + fb[i] * ((1 - cross) * a[i - d] + cross * b[i - d])
        inb = fb[i] * ((1 - cross) * b[i - d] + cross * a[i - d]) + 0.5 * x[i - d] * cross
        la += k * (ina - la)
        lb += k * (inb - lb)
        a[i], b[i] = la, lb
    return x + wet * (a + b) * 0.7


def varispeed(x, speed):
    """Read through x at a time-varying rate (sample playback speed)."""
    speed = np.broadcast_to(np.asarray(speed, float), x.shape)
    pos = np.cumsum(speed)
    pos = pos[pos < len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x)


def ramp(seconds, points, log=False):
    """Piecewise automation: points = [(time_s, value), ...]. log=True for cutoffs."""
    tt = np.arange(int(seconds * SR)) / SR
    ts, vs = zip(*points)
    if log:
        return np.exp(np.interp(tt, ts, np.log(vs)))
    return np.interp(tt, ts, vs)


def at(buf, x, sec, gain=1.0):
    s = int(sec * SR)
    e = min(len(buf), s + len(x))
    buf[s:e] += x[: e - s] * gain


def limit(x, peak=0.89):
    x = np.tanh(x * 1.1) / np.tanh(1.1)
    return x / max(1e-9, np.max(np.abs(x))) * peak


def ring(x, freq, mix):
    tt = np.arange(len(x)) / SR
    return x * (1 - mix) + x * np.sin(2 * np.pi * freq * tt) * mix


def band(x, lo_hz, hi_hz):
    return hp_sweep(lp_sweep(x, hi_hz), lo_hz)


def hall(x, wet, tail=3.0, size=1.0, damp=4000.0):
    """Plain Schroeder hall: four combs into two allpasses, darkened."""
    x = np.concatenate([x, np.zeros(int(tail * SR))])
    wet = np.broadcast_to(np.asarray(wet, float), x.shape)
    out = np.zeros_like(x)
    for dms, g in [(29.7, .84), (37.1, .83), (41.1, .82), (43.7, .81)]:
        n = int(dms * size / 1000 * SR)
        a = np.zeros(n + 1)
        a[0], a[n] = 1, -g * min(1.0, 0.9 + 0.1 * size)
        out += lfilter([1], a, x)
    for dms, g in [(5.0, .7), (1.7, .7)]:
        n = int(dms / 1000 * SR)
        b = np.zeros(n + 1)
        b[0], b[n] = -g, 1
        a = np.zeros(n + 1)
        a[0], a[n] = 1, -g
        out = lfilter(b, a, out)
    out = lp_sweep(out - lp_sweep(out, 200, 1), damp, 1)
    return x + wet * out * 0.22


def pitched(x, ratio):
    """Crude pitch change by resampling (fine for one-shots in a demo)."""
    return varispeed(x, ratio)


def split_hits(x, gap=0.08):
    """Cut a recording into its separate hits (quiet gaps of at least `gap` s between them)."""
    e = np.convolve(np.abs(x), np.ones(221) / 221, "same")
    on = e > 0.06 * e.max()
    hits, i, n = [], 0, len(x)
    while i < n:
        if not on[i]:
            i += 1
            continue
        j = i
        while j < n and (on[j] or (j + int(gap * SR) < n and on[j:j + int(gap * SR)].any())):
            j += 1
        h = x[max(0, i - 150): j + 300].copy()
        h[-300:] *= np.linspace(1, 0, 300)
        hits.append(h)
        i = j
    return hits


def seg(x, bar, start, n=2):
    s = int(start * bar * SR)
    return x[s: s + int(n * bar * SR)]


# ------------------------------------------------------------------ CONCRETE PULSE
def concrete():
    L = 8 * CP_BAR
    loop = load(CP_DIR, 1)
    rumble = load(CP_DIR, 2)
    steel = load(CP_DIR, 3)
    stab = load(CP_DIR, 4)
    out = np.zeros(int((L + 4) * SR))
    groove = tile(loop, L)
    # bars 1-2 · 0 CLEAN SIGNAL: the dry reference groove
    at(out, seg(groove, CP_BAR, 0) * 0.9, 0)
    # bars 3-4 · 1 PRESSURE DROP: rumble + groove, low boost, drive rising, beat pulse
    b = seg(groove, CP_BAR, 2) * 0.6 + tile(rumble, 2 * CP_BAR) * 0.9
    tt = np.arange(len(b)) / SR
    b = b + band(b, 40, 160) * 0.8
    mix = ramp(2 * CP_BAR, [(0, 0.25), (1.5 * CP_BAR, 0.8), (2 * CP_BAR, 0.8)])
    b = (1 - mix) * b + mix * np.tanh(b * 3.5) * 0.7
    cut = 5200 + 2200 * np.sin(2 * np.pi * (130 / 60) * tt)
    at(out, lp_sweep(b, cut), 2 * CP_BAR)
    # bars 5-6 · 2 STEEL ROTOR: steel perc + groove, ring mod rising, 8th rotor band, 16th echoes
    c = seg(groove, CP_BAR, 4) * 0.5 + tile(steel, 2 * CP_BAR) * 0.8
    tt = np.arange(len(c)) / SR
    c = ring(c, 330, ramp(2 * CP_BAR, [(0, 0.12), (2 * CP_BAR, 0.55)]))
    centre = np.exp(np.log(1600) + 0.6 * np.sin(2 * np.pi * (130 / 30) * tt))
    c = c + (lp_sweep(c, centre * 1.4, 1) - lp_sweep(c, centre / 1.4, 1)) * 1.4
    at(out, delay(c, 60 / 130 / 4, 0.4, 0.25, 0.3, 5000, 0.0), 4 * CP_BAR)
    # bars 7-8 · 3 TUNNEL FEEDBACK: dark groove fading, stab into dotted-8th tunnel
    d = lp_sweep(seg(groove, CP_BAR, 6), 1800) * np.linspace(0.6, 0.1, int(2 * CP_BAR * SR))
    at(out, d, 6 * CP_BAR)
    e = np.zeros(int(2 * CP_BAR * SR))
    at(e, stab, 0)
    at(e, stab, CP_BAR)
    wetr = np.interp(np.arange(len(e) + 4 * SR) / SR, [0, 2 * CP_BAR], [0.35, 0.8])
    tun = delay(lp_sweep(e, 2600), 0.75 * CP_BEAT, 0.6, wetr, 0.6, 1100, 4.0)
    at(out, hall(tun, 0.35, 0.5, 1.4, 3000), 6 * CP_BAR)
    return limit(out[: int((L + 3.0) * SR)])


# ------------------------------------------------------------------ NEON EUPHORIA
def neon():
    L = 8 * NE_BAR
    piano = load(NE_DIR, 1)
    swell = load(NE_DIR, 2)
    pump = load(NE_DIR, 3)
    chop = load(NE_DIR, 4)
    out = np.zeros(int((L + 4) * SR))
    keys = tile(piano, L)
    # bars 1-2 · 0 CLEAN SIGNAL: the dry rave piano
    at(out, seg(keys, NE_BAR, 0) * 0.9, 0)
    # bars 3-4 · 1 STARLIGHT LIFT: swell + piano, air, quiet octave shimmer, hall opening
    a = seg(keys, NE_BAR, 2) * 0.6 + swell * 0.7
    a = a + (a - lp_sweep(a, 5000, 1)) * 0.6
    a = a + pitched(np.tile(a, 3), 2.0)[: len(a)] * 0.12    # quiet octave-up texture
    wet = np.interp(np.arange(len(a) + int(2.5 * SR)) / SR, [0, 2 * NE_BAR], [0.3, 0.8])
    at(out, hall(a, wet, 2.5, 1.5, 6000), 2 * NE_BAR)
    # bars 5-6 · 2 HANDS UP: pump groove + piano with beat-rate body pump, chop with 8th echoes
    b = tile(pump, 2 * NE_BAR) * 0.8 + seg(keys, NE_BAR, 4) * 0.5
    tt = np.arange(len(b)) / SR
    saw = 2 * np.mod(tt * (140 / 60), 1) - 1
    b = b + band(b, 150, 700) * 0.6 * saw
    hits = split_hits(chop)                              # the recording's four sung hits,
    v = np.zeros(len(b))                                 # re-placed on the 140 bpm beats
    for k in range(8):
        at(v, hits[k % len(hits)], k * NE_BEAT)
    v = delay(v, NE_BEAT / 2, 0.3, np.interp(np.arange(len(v) + SR) / SR,
                                             [0, 2 * NE_BAR], [0.18, 0.6]), 0.4, 4000, 1.0)
    at(out, b, 4 * NE_BAR)
    at(out, v * 0.7, 4 * NE_BAR)
    # bars 7-8 · 3 CANDY RAVE: chop + harmony a fifth up bending to an octave, ping-pong sparkle
    c = tile(pump, 2 * NE_BAR) * 0.5 * np.linspace(1, 0.3, int(2 * NE_BAR * SR))
    at(out, c, 6 * NE_BAR)
    voc = np.zeros(int(2 * NE_BAR * SR))
    for k in range(8):                                   # each hit with its harmony, which
        r = 1.5 + 0.5 * k / 7                            # bends from a fifth to an octave
        hit = hits[k % len(hits)]
        at(voc, hit, k * NE_BEAT)
        at(voc, pitched(hit, r) * 0.55, k * NE_BEAT)
    spark = delay(voc, 0.75 * NE_BEAT, 0.5, 0.45, 0.85, 3800, 3.0)
    at(out, hall(spark, 0.2, 0.5, 0.8, 6000) * 0.8, 6 * NE_BAR)
    return limit(out[: int((L + 3.0) * SR)])


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(ROOT, "build", name + ".wav")
    os.makedirs(os.path.dirname(wav), exist_ok=True)
    data = np.round(np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    mp3 = os.path.join(OUT, name + ".mp3")
    if shutil.which("ffmpeg"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1",
                        "-b:a", "96k", "-map_metadata", "-1", "-fflags", "+bitexact",
                        "-flags:a", "+bitexact", mp3], check=True)
        print(f"{os.path.getsize(mp3):>8} bytes  previews/{name}.mp3  ({len(x) / SR:.1f} s)")
    shutil.copy(wav, os.path.join(OUT, name + ".wav"))
    print(f"{os.path.getsize(wav):>8} bytes  previews/{name}.wav")


def main():
    write("concrete-pulse-preview", concrete())
    write("neon-euphoria-preview", neon())


if __name__ == "__main__":
    main()
