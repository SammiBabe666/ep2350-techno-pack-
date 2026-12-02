#!/usr/bin/env python3
"""
Static validation of EP-2350 packs against teenage.engineering/guides/ep-2350
and the hub's pack-builder rules.

    python3 tools/validate.py                 # every pack (*/fx-mic-disk/config.json)
    python3 tools/validate.py DIR [DIR ...]   # any folders holding config.json + wavs

Checks
  * strict JSON; name, samples, presets present; exactly 4 presets at pos 0-3
  * known effect names and parameter names only; every value inside its range
  * DELAY / REVERB / HARMONY / SSB at most once per chain
  * a SAMPLE block in every chain, at row 0, with trigger pointing at it
  * handle / shake / lfo rows and params exist; handle→lfo only for "speed"
  * worst-case modulation: LFO bipolar (base ± depth), and handle + shake + LFO
    depths summed where they touch the same parameter — all stay in range
  * delay feedback (echo) never above 0.85 in that worst case
  * LFO speed within 0.1-8 (the hub forge's range)
  * no two presets with an identical chain
  * samples named 1.wav-4.wav, valid playmodes, WAV mono/stereo ≤ 96 kHz
  * disk payload fits ≈1 MB the way the hub builder counts it:
    1,000,000 bytes minus 16 KB reserve, every file rounded up to 4 KB blocks

This is static validation only. It cannot prove how the hardware sounds.
"""
import glob
import json
import os
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP, RESERVE, BLOCK = 1_000_000, 16_384, 4096
MAX_FEEDBACK = 0.85

RANGES = {
    "DIST": {"amount": (0, 40), "lowpass-cutoff": (0, 1), "highpass-cutoff": (0, 1),
             "mix": (0, 1)},
    "LOWPASS": {"cutoff": (0, 1)},
    "HIGHPASS": {"cutoff": (0, 1)},
    "DELAY": {"time": (0, 1.1), "lowpass-cutoff": (0, 1), "highpass-cutoff": (0, 1),
              "wet-level": (0, 1), "dry-level": (0, 1), "echo": (0, 1),
              "cross-feed": (0, 1), "balance": (0, 1)},
    "REVERB": {"dry-level": (0, 1), "wet-level": (0, 1), "time": (0, 1),
               "spring-mix": (0, 1), "highpass-cutoff": (0, 1)},
    "EQUALISER": {"CUTOFF": (0, 1), "Q": (0, 1), "GAIN": (-1, 1)},
    "HARMONY": {"dry-level": (0, 1), "pitch": (0.5, 2.0)},
    "SAMPLE": {"speed": (0, 4), "pitch": (-24, 24), "level": (0, 1), "balance": (0, 1)},
    "SPRING": {"spring-mix": (0, 1), "highpass-cutoff": (0, 1)},
    "RING": {"frequency": (0, 20000), "mix": (0, 1)},
    "SSB": {"frequency": (-20000, 20000)},
}
ONCE = {"DELAY", "REVERB", "HARMONY", "SSB"}
PLAYMODES = {"oneshot", "hold", "startstop"}
SHAPES = {"sine", "square", "sawtooth", "random"}


def check_preset(p, where, errors):
    chain = p.get("list") or []
    if not chain:
        errors.append(f"{where}: empty chain")
        return
    names = [e.get("effect") for e in chain]
    if names[0] != "SAMPLE":
        errors.append(f"{where}: SAMPLE must be row 0 so samples run through the fx")
    for e in chain:
        fx = e.get("effect")
        if fx not in RANGES:
            errors.append(f"{where}: unknown effect {fx}")
            continue
        for k, v in e.items():
            if k == "effect":
                continue
            if k not in RANGES[fx]:
                errors.append(f"{where}: {fx} has no parameter {k}")
                continue
            lo, hi = RANGES[fx][k]
            if not isinstance(v, (int, float)) or not lo <= v <= hi:
                errors.append(f"{where}: {fx} {k}={v} outside {lo}..{hi}")
    for fx in ONCE:
        if names.count(fx) > 1:
            errors.append(f"{where}: {fx} used more than once")

    # worst-case reach per (row, param)
    span = {}
    for kind in ("handle", "shake", "lfo"):
        m = p.get(kind)
        if not m:
            continue
        if kind == "lfo" and m.get("shape") not in SHAPES:
            errors.append(f"{where}: bad lfo shape {m.get('shape')}")
        if kind == "lfo" and not 0.1 <= m.get("speed", 0) <= 8:
            errors.append(f"{where}: lfo speed {m.get('speed')} outside 0.1..8 (hub forge range)")
        if m.get("target") == "lfo":
            if kind != "handle" or m.get("param") != "speed" or not p.get("lfo"):
                errors.append(f"{where}: {kind} lfo target not allowed")
            continue
        row = m.get("row")
        if not isinstance(row, int) or not 0 <= row < len(chain):
            errors.append(f"{where}: {kind} row {row} outside the chain")
            continue
        fx, param = names[row], m.get("param")
        if param not in RANGES.get(fx, {}):
            errors.append(f"{where}: {kind} param {param} not on {fx}")
            continue
        d = m.get("depth", 0)
        lo_d, hi_d = span.setdefault((row, param), [0.0, 0.0])
        if kind == "lfo":
            span[(row, param)] = [lo_d - abs(d), hi_d + abs(d)]
        else:
            span[(row, param)] = [lo_d + min(d, 0), hi_d + max(d, 0)]
    for (row, param), (dlo, dhi) in span.items():
        fx = names[row]
        lo, hi = RANGES[fx][param]
        base = chain[row].get(param)
        if base is None:
            if dhi - dlo > hi - lo:
                errors.append(f"{where}: modulation of {fx} {param} wider than its range")
            continue
        vlo, vhi = base + dlo, base + dhi
        if vlo < lo - 1e-9 or vhi > hi + 1e-9:
            errors.append(f"{where}: {fx} {param} can reach {vlo:.3f}..{vhi:.3f} "
                          f"(range {lo}..{hi})")
        if fx == "DELAY" and param == "echo" and vhi > MAX_FEEDBACK + 1e-9:
            errors.append(f"{where}: delay feedback can reach {vhi:.2f} (> {MAX_FEEDBACK})")
    for i, e in enumerate(chain):
        if e.get("effect") == "DELAY" and (i, "echo") not in span \
                and e.get("echo", 0) > MAX_FEEDBACK:
            errors.append(f"{where}: delay feedback {e['echo']} > {MAX_FEEDBACK}")

    trig = p.get("trigger")
    if not trig or trig.get("row") != 0:
        errors.append(f"{where}: trigger must point at the SAMPLE row (0)")


def check_disk(disk, errors):
    where = os.path.relpath(disk, os.getcwd())
    try:
        with open(os.path.join(disk, "config.json")) as f:
            cfg = json.load(f)
    except Exception as e:  # noqa: BLE001
        errors.append(f"{where}: config.json is not valid JSON: {e}")
        return
    if not isinstance(cfg.get("name"), str) or not cfg["name"]:
        errors.append(f"{where}: pack needs a name")
    presets = cfg.get("presets", [])
    if sorted(p.get("pos") for p in presets) != [0, 1, 2, 3]:
        errors.append(f"{where}: needs exactly 4 presets at pos 0-3")
    chains = {}
    for p in presets:
        pw = f"{where} [{p.get('name')}]"
        check_preset(p, pw, errors)
        key = json.dumps(p.get("list"), sort_keys=True)
        if key in chains:
            errors.append(f"{pw}: same chain as {chains[key]}")
        chains[key] = p.get("name")

    samples = cfg.get("samples", [])
    if sorted(s.get("pos") for s in samples) != [0, 1, 2, 3]:
        errors.append(f"{where}: needs exactly 4 samples at pos 0-3")
    for s in samples:
        fn = s.get("file")
        if fn != f"{s.get('pos', -1) + 1}.wav":
            errors.append(f"{where}: sample pos {s.get('pos')} should be {s.get('pos', 0) + 1}.wav")
        if s.get("playmode") not in PLAYMODES:
            errors.append(f"{where}: {fn} bad playmode {s.get('playmode')}")
        path = os.path.join(disk, fn or "")
        if not os.path.isfile(path):
            errors.append(f"{where}: missing {fn}")
            continue
        try:
            with wave.open(path) as w:
                if w.getnchannels() not in (1, 2) or w.getframerate() > 96000 \
                        or w.getsampwidth() not in (1, 2, 3, 4):
                    errors.append(f"{where}: {fn} format not accepted")
        except wave.Error as e:
            errors.append(f"{where}: {fn} unreadable ({e})")

    payload = ["config.json"] + [s.get("file") for s in samples]
    used = sum(-(-os.path.getsize(os.path.join(disk, f)) // BLOCK) * BLOCK
               for f in payload if f and os.path.isfile(os.path.join(disk, f)))
    limit = CAP - RESERVE
    if used > limit:
        errors.append(f"{where}: {used:,} bytes on disk, over {limit:,}")
    print(f"  {where}: '{cfg.get('name')}' · {len(presets)} presets · "
          f"{used:,} of {limit:,} bytes ({used / limit:.0%})")


def main(argv):
    disks = argv or sorted(os.path.dirname(c) for c in glob.glob(os.path.join(ROOT, "*", "fx-mic-disk", "config.json")))
    if not disks:
        sys.exit("no packs found — run tools/build.py")
    errors = []
    print("EP-2350 static validation:")
    for d in disks:
        check_disk(d, errors)
    if errors:
        print("\nFAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("All packs pass. (Static checks only — not a hardware test.)")


if __name__ == "__main__":
    main(sys.argv[1:])
