#!/usr/bin/env python3
"""
Synthesize the eight original samples for the EP-2350 TECHNO COLLECTION.

Seven samples are generated from oscillators and noise. The eighth, Neon
Euphoria's candy chop, is Nola Drift's own vocal recording (sources/). No
teenage engineering factory sounds, no third-party material, no presets or
recordings from commercial records. Deterministic (fixed seed), 22.05 kHz,
16-bit mono, peaks at -3 dBFS, TPDF dither. Loops are exactly two bars
(Concrete Pulse at 130 BPM, Neon Euphoria at 140 BPM) and wrap their tails so
they repeat without a click.

    python3 tools/generate_samples.py          # writes into build/samples/
"""
import os
import wave

import numpy as np
from scipy.signal import lfilter

SR = 22050
CP = 60 / 130    # concrete pulse beat (s)
NE = 60 / 140    # neon euphoria beat (s)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "samples")
rng = np.random.default_rng(2350_130_140)


# ------------------------------------------------------------------ helpers
def t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, attack=0.002, decay=0.2):
    x = np.arange(n) / SR
    return np.clip(x / max(attack, 1e-6), 0, 1) * np.exp(-x / decay)


def lp(x, cutoff):
    """One-pole low-pass, cutoff in Hz (scalar or per-sample array)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    k = 1 - np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    prev = 0.0
    for i in range(len(x)):
        prev += k[i] * (x[i] - prev)
        y[i] = prev
    return y


def hp(x, cutoff):
    return x - lp(x, cutoff)


def bandpass(x, f, q):
    """RBJ constant-peak band-pass biquad."""
    w = 2 * np.pi * f / SR
    a = np.sin(w) / (2 * q)
    b = [a, 0, -a]
    den = [1 + a, -2 * np.cos(w), 1 - a]
    return lfilter(b, den, x)


def place(buf, sound, at_sec, gain=1.0, wrap=False):
    """Mix sound into buf at at_sec. The last 3 ms are faded so cut-off tails don't click."""
    n = min(len(sound), int(0.003 * SR))
    if n > 1:
        sound = sound.copy()
        sound[-n:] *= np.linspace(1, 0, n)
    s = int(round(at_sec * SR))
    e = min(len(buf), s + len(sound))
    buf[s:e] += sound[: e - s] * gain
    rest = sound[e - s:]
    if wrap and len(rest):
        buf[: len(rest)] += rest * gain


def normalize(x, peak=0.708):  # -3 dBFS
    m = np.max(np.abs(x))
    return x if m == 0 else x / m * peak


def fade(x, ms=4, fin=True):
    n = int(ms / 1000 * SR)
    x = x.copy()
    if fin:
        x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    tpdf = (rng.random(len(x)) - rng.random(len(x))) / 32768
    data = np.round(np.clip(x + tpdf, -1, 1) * 32767).astype("<i2")
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path


# ------------------------------------------------------------------ voices
def kick(length=0.45, f0=150, f1=48, punch=0.03, decay=0.18):
    x = t(length)
    freq = f1 + (f0 - f1) * np.exp(-x / punch)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(len(x), 0.001, decay)


def clap(length=0.28, tone=1700):
    n = int(length * SR)
    body = hp(lp(rng.standard_normal(n), tone * 2), tone * 0.5)
    e = np.zeros(n)
    for off in (0.0, 0.011, 0.022):
        s = int(off * SR)
        e[s:] += env(n - s, 0.0005, 0.012)
    e += env(n, 0.03, 0.08) * 0.6
    return body * e


def hat(length=0.1, decay=0.035, cut=6500):
    n = int(length * SR)
    return hp(rng.standard_normal(n), cut) * env(n, 0.0005, decay)


def rim(length=0.12, f=820):
    x = t(length)
    tone = np.sin(2 * np.pi * f * x) + 0.6 * np.sin(2 * np.pi * f * 1.97 * x)
    click = hp(rng.standard_normal(len(x)), 2500) * env(len(x), 0.0002, 0.004)
    return (tone * env(len(x), 0.0005, 0.025) + click) * 0.6


def saw(f, x, detune=1.0, top=6000.0):
    """Band-limited sawtooth (additive), so low notes don't click or alias."""
    f = f * detune
    out = np.zeros_like(x)
    for k in range(1, int(min(top, SR * 0.45) // f) + 1):
        out += np.sin(2 * np.pi * k * f * x) / k
    return out * (2 / np.pi)


def vowel(x, f0, formants, breath=0.15):
    """Glottal-ish pulse train through formant band-passes (synthetic voice)."""
    vib = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * x)
    f = np.broadcast_to(np.asarray(f0, float), x.shape) * vib
    phase = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(k * phase) / k ** 0.9 for k in range(1, 30))  # band-limited buzz
    src = src / 4 + breath * rng.standard_normal(len(x))
    out = np.zeros_like(x)
    for fr, q, g in formants:
        out += g * bandpass(src, fr, q)
    return out


def snare(length=0.35, tone=190, noise_cut=1800, decay=0.11):
    x = t(length)
    body = np.sin(2 * np.pi * tone * x) * env(len(x), 0.001, 0.05)
    n = hp(lp(rng.standard_normal(len(x)), 7000), noise_cut) * env(len(x), 0.001, decay)
    return body * 0.8 + n


def crackle(seconds, density=22, level=0.08):
    """Vinyl dust: sparse clicks and pops over a faint band-limited hiss."""
    n = int(seconds * SR)
    out = hp(lp(rng.standard_normal(n), 5000), 900) * 0.012
    for _ in range(int(density * seconds)):
        at = rng.integers(0, n - 200)
        ln = int(rng.integers(15, 120))
        out[at:at + ln] += rng.standard_normal(ln) * np.exp(-np.arange(ln) / (ln / 4)) \
            * rng.uniform(0.3, 1.0)
    return hp(out, 1200) * level / 0.1




def comb_tail(x, delay_s, fb, n_rep, damp_hz):
    """Decaying, darkening repeats of x (a cheap dub/rumble tail)."""
    out = x.copy()
    cur = x.copy()
    d = int(delay_s * SR)
    for k in range(1, n_rep + 1):
        cur = lp(cur, damp_hz) * fb
        sh = np.zeros_like(x)
        if d * k < len(x):
            sh[d * k:] = cur[: len(x) - d * k]
        out += sh
    return out


def techno_kick(length=0.42):
    return kick(length, 165, 50, 0.022, 0.16)


def piano(f, x, bright=1.0):
    """Bright additive 'rave piano': decaying partials, slight stretch, hammer."""
    out = np.zeros_like(x)
    for k in range(1, 10):
        fk = f * k * (1 + 0.0004 * k * k)
        if fk > SR * 0.45:
            break
        out += np.sin(2 * np.pi * fk * x) / k ** (1.4 - 0.3 * bright) * np.exp(-x * (1.6 + 0.9 * k))
    hammer = hp(rng.standard_normal(len(x)), 2500) * env(len(x), 0.0005, 0.008) * 0.15
    return (out + hammer) * np.clip(x / 0.002, 0, 1)


def supersaw(f, x, voices=7, spread=0.012, top=7000.0):
    dets = np.linspace(-spread, spread, voices)
    return sum(saw(f, x + rng.uniform(0, 0.01), 1 + d, top) for d in dets) / voices


# ------------------------------------------------------------------ CONCRETE PULSE
def concrete_loop():
    L = CP * 8
    buf = np.zeros(int(L * SR))
    for b in range(8):
        place(buf, techno_kick(), b * CP, 1.0, True)
        place(buf, hat(0.2, 0.06, 7000), b * CP + CP / 2, 0.16, True)        # open hat
    for i in range(32):                                                       # 16th hats
        if i % 4 == 2:
            continue
        place(buf, hat(0.05, 0.012, 9000), i * CP / 4, 0.08 if i % 2 else 0.05, True)
    for b in (1, 3, 5, 7):
        place(buf, clap(0.25, 1600), b * CP, 0.35, True)
    return normalize(buf)


def rumble_loop():
    L = CP * 8
    dry = np.zeros(int(L * SR))
    for b in range(8):
        place(dry, kick(0.5, 150, 46, 0.02, 0.2), b * CP, 1.0, True)
    bass = np.zeros_like(dry)
    for b in range(8):
        x = t(CP * 0.4)
        note = lp(saw(43.65, x, 1.0, 900), 260) * env(len(x), 0.004, 0.09)   # F1 off-beat
        place(bass, note, b * CP + CP / 2, 0.8, True)
    n = len(dry)
    dry3, bass3 = np.tile(dry, 3), np.tile(bass, 3)          # filter over three passes and
    rumble = comb_tail(lp(np.tanh(dry3 * 4.0), 180), CP / 4, 0.55, 3, 140)  # keep the middle
    mix = lp(dry3 * 0.55 + rumble * 0.9 + np.tanh(bass3 * 2) * 0.5, 3500)  # one: seamless
    return normalize(mix[n:2 * n])


def fm_clang(f, length, ratio=1.41, index=3.5, decay=0.12):
    x = t(length)
    mod = np.sin(2 * np.pi * f * ratio * x) * index * np.exp(-x / (decay * 0.6))
    return np.sin(2 * np.pi * f * x + mod) * env(len(x), 0.0005, decay)


def steel_perc():
    L = CP * 8
    buf = np.zeros(int(L * SR))
    six = CP / 4
    for i in range(32):                                       # ticking 16ths
        tick = fm_clang(5200, 0.04, 2.1, 1.2, 0.012) + hat(0.04, 0.01, 9000) * 0.5
        place(buf, tick, i * six, 0.18 if i % 4 else 0.3, True)
    clangs = [(2, 620), (5, 930), (10, 620), (13, 1240), (18, 620), (21, 930), (26, 700),
              (29, 1240), (31, 930)]
    for i, f in clangs:
        place(buf, fm_clang(f, 0.3, 1.41, 4.0, 0.09), i * six, 0.45, True)
    for i in (3, 7, 11, 15, 19, 23, 27):                     # rim on the 'a'
        place(buf, rim(0.1, 900), i * six, 0.35, True)
    for b in range(8):                                        # muted machine thump
        place(buf, kick(0.2, 110, 60, 0.01, 0.05), b * CP, 0.35, True)
    return normalize(np.tanh(buf * 1.3))


def tunnel_stab():
    x = t(1.1)
    notes = [130.81, 155.56, 196.0, 233.08]                   # C minor 7
    s = sum(saw(f, x, d, 5000) for f in notes for d in (0.996, 1.004))
    cut = 300 + 2600 * np.exp(-x / 0.07)
    s = lp(lp(s, cut), cut)
    s *= np.clip(x / 0.004, 0, 1) * np.exp(-x / 0.16)
    tail = comb_tail(s, 0.346 / 3, 0.35, 3, 900)              # short filtered tail
    return fade(normalize(hp(tail, 90)), 30, fin=False)


# ------------------------------------------------------------------ NEON EUPHORIA
def rave_piano():
    L = NE * 8
    buf = np.zeros(int(L * SR))
    am = [220.0, 261.63, 329.63, 440.0, 523.25]
    fmaj = [174.61, 220.0, 261.63, 349.23, 440.0]
    gmaj = [196.0, 246.94, 293.66, 392.0, 493.88]
    hits = [0, 0.75, 1.5, 2.5, 3.0, 3.5]
    for h in hits:
        place(buf, sum(piano(f, t(0.9)) for f in am), h * NE, 0.2, True)
    for h in hits[:3]:
        place(buf, sum(piano(f, t(0.9)) for f in fmaj), (4 + h) * NE, 0.2, True)
    for h in (2.5, 3.0, 3.5):
        place(buf, sum(piano(f, t(0.9)) for f in gmaj), (4 + h) * NE, 0.2, True)
    return normalize(buf)


def starlight_swell():
    x = t(NE * 8)
    notes = [220.0, 261.63, 329.63, 493.88]                   # A minor add9
    s = sum(supersaw(f, x, 7, 0.011, 6000) for f in notes)
    cut = 500 * (12 ** (x / x[-1]))                           # 500 Hz → 6 kHz
    s = lp(lp(s, cut), cut)
    amp = (x / x[-1]) ** 1.6
    amp *= np.clip((x[-1] - x) / 0.05, 0, 1)
    return normalize(s * amp)


def pump_bass():
    L = NE * 8
    n = int(L * SR)
    tt = np.arange(n) / SR
    buf = np.zeros(n)
    for b in range(8):
        place(buf, kick(0.4, 170, 52, 0.02, 0.15), b * NE, 1.0, True)
        x = t(NE * 0.45)
        root = 55.0 if b < 4 else 43.65                       # A1 then F1
        bass = lp(saw(root * 2, x, 1.0, 2500), 700) * env(len(x), 0.003, 0.15)
        place(buf, np.tanh(bass * 2.5), b * NE + NE / 2, 0.55, True)
        place(buf, hat(0.08, 0.03, 7500), b * NE + NE / 2, 0.22, True)
    pad = np.zeros(n)
    half = n // 2
    for ch, s0 in (([220.0, 261.63, 329.63], 0), ([174.61, 220.0, 261.63], half)):
        x = t(half / SR)
        p = sum(saw(f, x, d, 5000) for f in ch for d in (0.995, 1.005))
        pad[s0:s0 + len(x)] += lp(p, 2600)
    phase = np.mod(tt, NE)
    duck = np.clip(phase / (NE * 0.6), 0, 1) ** 0.6           # sidechain shape
    buf += pad * duck * 0.18
    return normalize(np.tanh(buf * 1.2))


def candy_chop():
    """Nola Drift's own recording (sources/candy-chop-recording.wav, 48 kHz mono, metadata
    stripped): four short vocal hits. Trimmed to the hits, rumble removed, resampled to
    22.05 kHz, faded and peaked at -3 dBFS like the synthesized samples."""
    from scipy.signal import resample_poly
    with wave.open(os.path.join(ROOT, "sources", "candy-chop-recording.wav")) as w:
        assert w.getframerate() == 48000 and w.getnchannels() == 1
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    x = resample_poly(x, 147, 320)                      # 48 kHz -> 22.05 kHz
    x = hp(x, 70)                                       # handling rumble
    e = np.convolve(np.abs(x), np.ones(441) / 441, "same")
    on = np.where(e > 0.05 * e.max())[0]
    x = x[max(0, on[0] - int(0.03 * SR)): min(len(x), on[-1] + int(0.15 * SR))]
    return fade(normalize(x), 10)


GENERATORS = {
    "concrete-loop": concrete_loop,
    "rumble-loop": rumble_loop,
    "steel-perc": steel_perc,
    "tunnel-stab": tunnel_stab,
    "rave-piano": rave_piano,
    "starlight-swell": starlight_swell,
    "pump-bass": pump_bass,
    "candy-chop": candy_chop,
}


def main():
    for name, fn in GENERATORS.items():
        p = write(name, fn())
        print(f"{os.path.getsize(p):>8} bytes  {os.path.relpath(p, ROOT)}")


if __name__ == "__main__":
    main()
