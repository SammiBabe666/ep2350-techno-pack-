#!/usr/bin/env python3
"""
Build everything that ships from tools/presets.py.

    python3 tools/generate_samples.py   # synthesize WAVs into build/samples/
    python3 tools/build.py              # pack folders, READMEs, docs, artwork, release zips
    python3 tools/render_previews.py    # preview demos in previews/
    python3 tools/validate.py           # check it all against the EP-2350 rules

Outputs:
    Concrete-Pulse/fx-mic-disk/   config.json + 1.wav-4.wav  (copy these 5 files to the drive root)
    Concrete-Pulse/presets/       each effect as its own JSON
    Concrete-Pulse/README.md      pack guide
    Neon-Euphoria/...             the same
    Documentation/                FX reference, quick reference, installation, sample inventory
    Artwork/                      collection and pack artwork (SVG + PNG)
    README.md                     collection README
    releases/EP2350-Techno-Concrete-Pulse.zip        the pack: 5 drive files + README
    releases/EP2350-Techno-Neon-Euphoria.zip         the pack: 5 drive files + README
    releases/EP2350-Techno-Collection-Complete.zip   both packs (separate folders) + docs + licence
"""
import json
import os
import shutil
import sys
import wave
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from presets import COLLECTION, PACKS, PRESETS, SAMPLES  # noqa: E402
import artwork  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_SRC = os.path.join(ROOT, "build", "samples")
REPO = "https://github.com/SammiBabe666/ep2350-techno-pack-"
RAW = REPO + "/raw/main/"
HUB = "https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/"
HUB_PAGE = HUB + "techno.html"
ALL_ZIP = "EP2350-Techno-Collection-Complete"
ZIP_DATE = (2026, 12, 2, 0, 0, 0)  # fixed timestamp → byte-identical zips
FIVE = ["config.json", "1.wav", "2.wav", "3.wav", "4.wav"]
DISK = "fx-mic-disk"
MODE_TEXT = {"oneshot": "one-shot", "startstop": "start/stop loop", "hold": "hold"}

# Quick reference: 2 = best fit, 1 = works well, 0 = not what it's for.
USES = ["Clean vocals", "Chants & calls", "Hooks", "Builds & drops", "Breakdowns", "Sample play"]
QUICK = {
    "CLEAN SIGNAL":    [2, 1, 1, 0, 1, 2],
    "PRESSURE DROP":   [0, 2, 1, 2, 0, 2],
    "STEEL ROTOR":     [0, 2, 1, 1, 2, 2],
    "TUNNEL FEEDBACK": [0, 1, 1, 1, 2, 2],
    "STARLIGHT LIFT":  [1, 0, 2, 2, 2, 1],
    "HANDS UP":        [1, 2, 1, 2, 0, 2],
    "CANDY RAVE":      [0, 1, 2, 1, 2, 2],
}
MARK = {2: "★★", 1: "★", 0: "·"}


def pack_presets(pack_key):
    return sorted((p for p in PRESETS if p["pack"] == pack_key), key=lambda p: p["pos"])


def slug(name):
    return name.lower().replace(" ", "-")


def preset_json(p):
    out = {"pos": p["pos"], "name": p["name"], "comment": p["comment"], "list": p["chain"]}
    for k in ("handle", "shake", "lfo"):
        if p.get(k):
            out[k] = p[k]
    out["trigger"] = p["trigger"]
    return out


def config_for(pack_key):
    return {
        "name": PACKS[pack_key]["title"],
        "samples": [{"pos": s["pos"], "file": f"{s['pos'] + 1}.wav",
                     "playmode": s["playmode"]} for s in SAMPLES[pack_key]],
        "presets": [preset_json(p) for p in pack_presets(pack_key)],
    }


def zwrite(z, arcname, path=None, data=None):
    info = zipfile.ZipInfo(arcname, ZIP_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    if path is not None:
        with open(path, "rb") as f:
            data = f.read()
    z.writestr(info, data)


def fmt(b):
    return "none" if not b else "`" + json.dumps(b) + "`"


def chain_text(p):
    return " → ".join(
        e["effect"] + (" (" + ", ".join(f"{k} {v}" for k, v in e.items() if k != "effect") + ")"
                       if len(e) > 1 else "")
        for e in p["chain"])


def title_case(s):
    return ". ".join(x.capitalize() for x in s.rstrip(".").split(". ")) + "."


def quick_table(keys=None):
    names = []
    for k in (keys or PACKS):
        for p in pack_presets(k):
            if p["name"] not in names:
                names.append(p["name"])
    lines = ["| Effect | " + " | ".join(USES) + " |",
             "|---|" + "---|" * len(USES)]
    for n in names:
        lines.append(f"| **{n}** | " + " | ".join(MARK[v] for v in QUICK[n]) + " |")
    lines += ["", "★★ best fit · ★ works well · · not what it's for"]
    return lines


ORANGE = ("The orange button steps through the mic's own built-in **no-effect** position and "
          "then **positions 0 → 1 → 2 → 3** from `config.json`. **Position 0 is CLEAN SIGNAL**: "
          "a chain that holds only the `SAMPLE` block, with no handle, shake or LFO, so your "
          "voice passes completely untouched while the pack's samples still play. Positions "
          "1–3 are the three effects.")

INSTALL = [
    "1. Update the mic to the latest firmware from teenage.engineering/downloads "
    "(reloading a config by ejecting needs 1.0.5 or newer).",
    "2. Remove the lower lid, connect USB-C to your computer and push the handle to power "
    "on. A drive called **fx-mic disk** appears.",
    "3. **Back up** every file already on the drive into a folder on your computer. That "
    "backup is how you get your original setup back.",
    "4. Find the pack's **five files**, `config.json` and `1.wav`–`4.wav` (in the single-pack "
    "zip they sit directly in the pack folder; in this repo and the complete zip they're in "
    "the pack's `fx-mic-disk` folder) and copy them to the **root** of the drive, replacing "
    "what's there. Copy the files, not the folder.",
    "5. On a Mac, run `dot_clean \"/Volumes/fx-mic disk\"` to remove hidden `._` files.",
    "6. Eject. The mic restarts with the pack loaded.",
    "",
    "One pack lives on the mic at a time. If it won't start, hold **white + grey** while it "
    "powers on and replace `config.json`. To restore, copy your backup back and eject.",
    "",
    "**Phone or tablet?** iPhone, iPad and Android can't write to the mic over USB from a "
    "browser. Download the zip, open it in the Files app (it unzips on tap), and copy the "
    "five files from a computer, or follow the mobile path in the hub's "
    f"[installation assistant]({HUB}#assistant).",
]

LIMITS = [
    "- **Not yet tested on a physical EP-2350.** Every file passes static validation "
    "against the official guide (`tools/validate.py`), but the exact sound on hardware is "
    "unconfirmed.",
    "- The guide doesn't give units for delay `time` or LFO `speed`. They're read as "
    "seconds and cycles per second.",
    "- **No tempo sync.** The EP-2350 has none. Concrete Pulse's delays and LFOs are set "
    "for 130 BPM, Neon Euphoria's for 140 BPM, and they run freely. Each effect's note "
    "gives the formula to retune.",
    "- No compressor, sidechain, gate, shimmer reverb or noise generator exists on the mic. "
    "Effects that suggest them (HANDS UP's pump, STARLIGHT LIFT's shimmer) are marked "
    "*closest achievable interpretation* and say how they work instead.",
]


def write_pack_readme(pack_key, d):
    pk = PACKS[pack_key]
    other = [k for k in PACKS if k != pack_key][0]
    ps = pack_presets(pack_key)
    L = [f"# {pk['title']}", "",
         f"### {pk['subtitle']}", "",
         f"**{title_case(pk['tagline'])}** · part of the **{COLLECTION['title']}**, an "
         f"independent community project by **Nola Drift** for the teenage engineering "
         f"EP-2350 FX MIC.", "",
         "> Unofficial fan project. Not made, endorsed or supported by teenage engineering.", "",
         "## The collection", "", COLLECTION["description"], "",
         f"This is pack {list(PACKS).index(pack_key) + 1} of 2. The other one is "
         f"[{PACKS[other]['title']}](../{PACKS[other]['folder']}/README.md).", "",
         "## This pack", "", pk["description"], "",
         f"*{pk['identity']}* Tuned for **{pk['bpm']} BPM** ({pk['genre']}).", "",
         "## The four positions", "", ORANGE, "",
         "| Position | Effect | What it is | Handle | Shake | LFO |",
         "|---|---|---|---|---|---|"]
    for p in ps:
        L.append(f"| **{p['pos']}** | **{p['name']}** | {p['purpose']} | {p['handle_text']} "
                 f"| {p['shake_text']} | {p['lfo_text']} |")
    L += ["", "## The effects", ""]
    for p in ps:
        L += [f"### {p['pos']} · {p['name']}", "", p["sonic"], "",
              f"- **When to use it:** {p['application']}",
              f"- **Works on:** {p['sources']}",
              f"- **Perform:** {p['live']}",
              f"- **Handle:** 0% {p['handle_min']} · 50% {p['handle_mid']} · 100% {p['handle_max']}",
              f"- **Status:** {p['status']}. {p['limits']}", ""]
    L += ["## Technical parameters", "",
          "Every chain starts with `SAMPLE` (row 0, the trigger row), so the pack's sounds "
          "play through whichever position is active. Handle value = base + depth × handle "
          "position.", ""]
    for p in ps:
        L += [f"**{p['pos']}. {p['name']}** · {chain_text(p)}  ",
              f"handle {fmt(p['handle'])} · shake {fmt(p['shake'])} · LFO {fmt(p.get('lfo'))}", ""]
    L += ["Each effect is also in [`presets/`](presets/) as its own JSON, and in the hub's "
          f"[ND FX Maker]({HUB}build.html).", "",
          "## The four samples", "",
          "White button picks a sample, grey plays it. All original: synthesized from scratch, except "
          "Neon Euphoria's candy chop, which is Nola Drift's own vocal recording. "
          "Sample 1 is the clean reference sound that goes with position 0.", "",
          "| Sample | Name | Mode | Made for | Description |", "|---|---|---|---|---|"]
    for s in SAMPLES[pack_key]:
        L.append(f"| {s['pos'] + 1}.wav | **{s['label']}** | {MODE_TEXT[s['playmode']]} | "
                 f"position {s['pos']} · {s['fx']} | {s['desc']} |")
    L += ["", "## Quick reference", ""] + quick_table([pack_key]) + [
        "", "## Installation", ""] + INSTALL + [
        "", "## Performance suggestions", "",
        "- Every effect rests close to a usable voice. Leave it on and push only when you "
        "need the move.",
        "- Shake is punctuation: one flick on the word or beat you want to hit.",
        "- Set the output volume under the lid with the handle **fully pushed**, so the "
        "loudest setting never clips your interface or PA.",
        "- Keep position 0 (CLEAN SIGNAL) for words that matter and switch in for chants, "
        "hooks, builds and breakdowns.",
        f"- Delays and LFOs run freely at {pk['bpm']} BPM: the EP-2350 has no tempo sync.",
        "", "## Known limitations", ""] + LIMITS
    L += [f"- {p['name']}: {p['limits']}" for p in ps if p["status"] != "Achievable"]
    L += ["", "## Licence", "",
          "Sounds, presets and docs: CC BY 4.0, free for any music including commercial "
          "releases; credit \"Nola Drift\". See [LICENSE](../LICENSE).", "",
          f"Guide with playable sounds: {HUB_PAGE}", ""]
    with open(os.path.join(d, "README.md"), "w") as f:
        f.write("\n".join(L))


def build_pack(pack_key):
    pk = PACKS[pack_key]
    d = os.path.join(ROOT, pk["folder"])
    shutil.rmtree(d, ignore_errors=True)
    disk = os.path.join(d, DISK)
    os.makedirs(disk)
    os.makedirs(os.path.join(d, "presets"))
    with open(os.path.join(disk, "config.json"), "w") as f:
        json.dump(config_for(pack_key), f, indent=2, ensure_ascii=False)
        f.write("\n")
    for s in SAMPLES[pack_key]:
        shutil.copy(os.path.join(SAMPLE_SRC, s["name"] + ".wav"),
                    os.path.join(disk, f"{s['pos'] + 1}.wav"))
    for p in pack_presets(pack_key):
        with open(os.path.join(d, "presets", f"{p['pos']}-{slug(p['name'])}.json"), "w") as f:
            json.dump(preset_json(p), f, indent=2, ensure_ascii=False)
            f.write("\n")
    write_pack_readme(pack_key, d)
    with zipfile.ZipFile(os.path.join(ROOT, "releases", pk["zip"] + ".zip"), "w") as z:
        for fn in FIVE:
            zwrite(z, f"{pk['folder']}/{fn}", os.path.join(disk, fn))
        zwrite(z, f"{pk['folder']}/README.md", os.path.join(d, "README.md"))


def build_collection_zip():
    with zipfile.ZipFile(os.path.join(ROOT, "releases", ALL_ZIP + ".zip"), "w") as z:
        for fn in ("README.md", "LICENSE"):
            zwrite(z, f"{ALL_ZIP}/{fn}", os.path.join(ROOT, fn))
        for top in [pk["folder"] for pk in PACKS.values()] + ["Documentation"]:
            for dirpath, dirs, files in sorted(os.walk(os.path.join(ROOT, top))):
                dirs.sort()
                for fn in sorted(files):
                    full = os.path.join(dirpath, fn)
                    zwrite(z, f"{ALL_ZIP}/{os.path.relpath(full, ROOT)}", full)


def write_reference():
    lines = ["# FX Reference — all 8 positions", "",
             "_Generated by `tools/build.py` from `tools/presets.py`. Edit the source, not "
             "this file._", "", ORANGE, "",
             "Handle values follow the documented mapping (value = base + depth × handle "
             "position). Delay time is read as seconds and LFO speed as cycles per second.", ""]
    for pack_key, pk in PACKS.items():
        lines += [f"## {pk['title']} — {title_case(pk['tagline'])}", "", f"*{pk['subtitle']}*", "",
                  pk["description"], "", f"Tempo: {pk['bpm']} BPM.", ""]
        for p in pack_presets(pack_key):
            lines += [
                f"### {p['pos']}. {p['name']}", "",
                f"**Status:** {p['status']}", "",
                f"**Purpose:** {p['purpose']}", "",
                f"**Sound:** {p['sonic']}", "",
                f"**Chain:** {p['processing']}", "",
                f"**Parameters:** {chain_text(p)}", "",
                f"**Modulation:** handle {fmt(p['handle'])} · shake {fmt(p['shake'])} · "
                f"LFO {fmt(p.get('lfo'))} · trigger row 0", "",
                "| Handle | What you hear |", "|---|---|",
                f"| 0% | {p['handle_min']} |", f"| 50% | {p['handle_mid']} |",
                f"| 100% | {p['handle_max']} |", "",
                f"- **Handle:** {p['handle_text']} {p['curve']}",
                f"- **Shake:** {p['shake_text']}",
                f"- **LFO:** {p['lfo_text']}",
                f"- **Perform:** {p['live']}",
                f"- **Source material:** {p['sources']}",
                f"- **Use for:** {p['application']}",
                f"- **Limitations:** {p['limits']}", ""]
    with open(os.path.join(ROOT, "Documentation", "FX-Reference.md"), "w") as f:
        f.write("\n".join(lines))


def write_quick_reference():
    L = ["# Quick Reference", "", "_Generated by `tools/build.py`._", "",
         "Which position for which job. Both packs together; only one pack fits on the mic "
         "at a time.", ""] + quick_table() + ["", "## In one line each", ""]
    for k, pk in PACKS.items():
        L += [f"### {pk['title']}", ""]
        L += [f"{p['pos']}. **{p['name']}** — {p['application']}" for p in pack_presets(k)]
        L.append("")
    L += ["## Which pack?", "",
          "| | Concrete Pulse | Neon Euphoria |", "|---|---|---|",
          "| Feel | Dark, hypnotic, mechanical, physical | Bright, euphoric, colourful, uplifting |",
          "| Tempo | 130 BPM | 140 BPM |",
          "| Start here if… | you perform over warehouse techno | you sing or shout over 90s-style rave and Eurodance |", ""]
    with open(os.path.join(ROOT, "Documentation", "Quick-Reference.md"), "w") as f:
        f.write("\n".join(L))


def write_installation():
    L = ["# Installation", "", "_Generated by `tools/build.py`._", "",
         "## What you need", "",
         "- A teenage engineering **EP-2350 FX MIC**, updated to the latest firmware.",
         "- A USB-C cable and a computer (or the hub's mobile route, below).",
         f"- One pack: `{PACKS['concrete']['zip']}.zip` or `{PACKS['neon']['zip']}.zip`, the "
         f"complete collection (`{ALL_ZIP}.zip`), or the hub's \"download all collections\" zip.", "",
         "## Where the five files are", "",
         "| You downloaded | The five files are in |", "|---|---|",
         "| A single-pack zip | `Concrete-Pulse/` or `Neon-Euphoria/` (next to the pack README) |",
         "| The complete collection zip | `Concrete-Pulse/fx-mic-disk/` or `Neon-Euphoria/fx-mic-disk/` |",
         "| The hub's download-all zip | `NN TECHNO COLLECTION/<pack>/fx-mic-disk/` |",
         "| This GitHub repo | `<pack>/fx-mic-disk/` |", "",
         "The five files are always `config.json`, `1.wav`, `2.wav`, `3.wav`, `4.wav`. Nothing "
         "else goes on the drive: not the README, not the `presets/` folder.", "",
         "## Install a pack", ""] + INSTALL + [
         "", "## Play it", "",
         "| Control | What it does |", "|---|---|",
         "| Orange button | built-in no-effect → **0 CLEAN SIGNAL** → 1 → 2 → 3 |",
         "| White button | selects sample 1–4 |",
         "| Grey button | plays the selected sample (one-shot or start/stop loop, per sample) |",
         "| Handle | moves each effect's main control (see FX-Reference.md) |",
         "| Shake | a momentary accent, different for every effect |", "",
         "## Restore your original setup", "",
         "Copy your backup back to the root of the drive, replacing the pack, and eject. "
         "teenage engineering doesn't publish a factory config file, so keep that backup. The "
         f"hub's [Recovery & Safety Center]({HUB}recovery.html) walks through it.", "",
         "## Troubleshooting", "",
         "| Problem | Fix |", "|---|---|",
         "| Mic won't start after copying | Hold **white + grey** while it powers on. It skips the config so you can replace `config.json`. |",
         "| White button plays the built-in sounds | The WAVs didn't copy. Copy all five files again. |",
         "| \"Not enough disk space\" on an almost empty drive | Hidden files. Run `dot_clean` (Mac) or reformat the drive as FAT and copy again. |",
         "| You copied the `fx-mic-disk` folder itself | The mic only reads the root. Move the five files out of the folder. |",
         "| Echoes or pulses off-tempo | Concrete Pulse is set for 130 BPM, Neon Euphoria for 140 BPM, free-running. Each effect's note gives the formula to retune `time` or `speed`. |",
         "| Too loud with PRESSURE DROP or HANDS UP pushed | The output has no limiter. Set the volume under the lid with the handle fully pushed. |",
         "| CANDY RAVE sounds out of tune | The harmony is only in tune at the ends of the handle (a fifth at rest, an octave fully pushed). |", ""]
    with open(os.path.join(ROOT, "Documentation", "Installation.md"), "w") as f:
        f.write("\n".join(L))


def write_sample_inventory():
    lines = ["# Sample Inventory", "", "_Generated by `tools/build.py`._", "",
             "Seven samples were synthesized from scratch by `tools/generate_samples.py` "
             "(oscillators, filtered noise, FM, additive piano partials and detuned saw stacks; "
             "fixed random seed, so they rebuild byte-for-byte). The eighth, Neon Euphoria's "
             "**candy chop**, is Nola Drift's own vocal recording (`sources/candy-chop-recording.wav`, "
             "metadata stripped), trimmed, resampled from 48 kHz and normalized by the same "
             "script. No teenage engineering factory sounds, no third-party or commercial "
             "music, no sampled records, no copies of commercial synth presets. Licence: CC BY "
             "4.0, free for commercial use, credit \"Nola Drift\".", "",
             "Format: WAV PCM, 22,050 Hz, 16-bit, mono, peaks at −3 dBFS, TPDF dither. Loops "
             "are exactly two bars (Concrete Pulse 130 BPM, Neon Euphoria 140 BPM) and wrap "
             "their tails so they repeat without a click.", ""]
    for pack_key, pk in PACKS.items():
        lines += [f"## {pk['title']}", "",
                  "| Sample | File | Name | Play mode | Length | Size | Made for | Description |",
                  "|---|---|---|---|---|---|---|---|"]
        for s in SAMPLES[pack_key]:
            path = os.path.join(ROOT, pk["folder"], DISK, f"{s['pos'] + 1}.wav")
            with wave.open(path) as w:
                dur = w.getnframes() / w.getframerate()
            lines.append(f"| {s['pos'] + 1} | `{pk['folder']}/{DISK}/{s['pos'] + 1}.wav` | "
                         f"{s['label']} | {MODE_TEXT[s['playmode']]} | {dur:.2f} s | "
                         f"{os.path.getsize(path) / 1024:.0f} KB | {s['fx']} | {s['desc']} |")
        lines.append("")
    with open(os.path.join(ROOT, "Documentation", "Sample-Inventory.md"), "w") as f:
        f.write("\n".join(lines))


def disk_use(pack_key):
    d = os.path.join(ROOT, PACKS[pack_key]["folder"], DISK)
    used = sum(-(-os.path.getsize(os.path.join(d, f)) // 4096) * 4096 for f in FIVE)
    return used, used / (1_000_000 - 16_384)


def write_root_readme():
    cp, ne = PACKS["concrete"], PACKS["neon"]
    cps, nes = pack_presets("concrete"), pack_presets("neon")
    ucp, une = disk_use("concrete"), disk_use("neon")
    L = [f"# {COLLECTION['title']}", "",
         f"**{title_case(COLLECTION['tagline'])}**", "",
         f"{COLLECTION['description']} An independent community project by **Nola Drift**.", "",
         "> Unofficial fan project. Not made, endorsed or supported by teenage engineering. "
         "EP-2350 and FX MIC are their products.", "",
         f"📖 **[Open the guide on the FX-MIC hub]({HUB_PAGE})**: every effect explained, "
         "every sample and preview playable, USB and mobile install.", "",
         "![Techno Collection artwork](Artwork/techno-collection.png)", "",
         "## Download", "",
         "| Download | What's inside |", "|---|---|",
         f"| [**{cp['zip']}.zip**]({RAW}releases/{cp['zip']}.zip) | The five Concrete Pulse drive files (`config.json`, `1.wav`–`4.wav`) + the pack README |",
         f"| [**{ne['zip']}.zip**]({RAW}releases/{ne['zip']}.zip) | The five Neon Euphoria drive files + the pack README |",
         f"| [**{ALL_ZIP}.zip**]({RAW}releases/{ALL_ZIP}.zip) | Both packs in separate folders (each with an `fx-mic-disk` folder, README and per-effect JSON), documentation, licence |", "",
         "Previews: concrete pulse [mp3](previews/concrete-pulse-preview.mp3) · "
         "[wav](previews/concrete-pulse-preview.wav) · neon euphoria "
         "[mp3](previews/neon-euphoria-preview.mp3) · [wav](previews/neon-euphoria-preview.wav)", "",
         "The collection is also part of the hub's **download all collections** zip and its "
         "**installation assistant** (USB direct install on desktop Chrome/Edge, zip route on "
         "phones and other browsers).", "",
         "## The two packs", "",
         "| | **01 · CONCRETE PULSE** | **02 · NEON EUPHORIA** |", "|---|---|---|",
         f"| | *{cp['subtitle']}* | *{ne['subtitle']}* |",
         f"| Tagline | *{title_case(cp['tagline'])}* | *{title_case(ne['tagline'])}* |",
         "| Feel | Dark, hypnotic, mechanical, physical | Bright, euphoric, colourful, uplifting |",
         f"| Tempo | {cp['bpm']} BPM | {ne['bpm']} BPM |",
         f"| Positions | {' · '.join(p['name'] for p in cps)} | {' · '.join(p['name'] for p in nes)} |",
         f"| Samples | {' · '.join(s['label'] for s in SAMPLES['concrete'])} | {' · '.join(s['label'] for s in SAMPLES['neon'])} |",
         f"| Guide | [Concrete-Pulse/README.md](Concrete-Pulse/README.md) | [Neon-Euphoria/README.md](Neon-Euphoria/README.md) |", "",
         "## The four positions", "", ORANGE, "",
         "| Position | Concrete Pulse | Neon Euphoria |", "|---|---|---|"]
    for a, b in zip(cps, nes):
        L.append(f"| **{a['pos']}** | **{a['name']}** · {a['handle_text'].rstrip('.')} | "
                 f"**{b['name']}** · {b['handle_text'].rstrip('.')} |")
    L += ["", "Every chain starts with `SAMPLE`, so the four samples play through whichever "
          "position is active. Full detail (chain, every parameter, handle at 0/50/100%, "
          "limitations): [Documentation/FX-Reference.md](Documentation/FX-Reference.md).", "",
          "## The samples", "",
          "| | Concrete Pulse | Neon Euphoria |", "|---|---|---|"]
    for a, b in zip(SAMPLES["concrete"], SAMPLES["neon"]):
        L.append(f"| **{a['pos'] + 1}.wav** | **{a['label']}** ({MODE_TEXT[a['playmode']]}): {a['desc']} | "
                 f"**{b['label']}** ({MODE_TEXT[b['playmode']]}): {b['desc']} |")
    L += ["", "## Quick reference", ""] + quick_table() + [
        "", "## Install", ""] + INSTALL + [
        "", "More: [Documentation/Installation.md](Documentation/Installation.md).", "",
        "## EP-2350 compatibility", "",
        "Built against the [official EP-2350 guide](https://teenage.engineering/guides/ep-2350) "
        "using only documented effects and parameters: `SAMPLE`, `LOWPASS`, `HIGHPASS`, "
        "`EQUALISER`, `DIST`, `HARMONY`, `RING`, `DELAY`, `REVERB`. `DELAY`, `REVERB` and "
        "`HARMONY` appear at most once per chain. No `BUS` routing, no undocumented keys. "
        f"Concrete Pulse uses {ucp[1]:.0%} of the ≈1 MB disk ({ucp[0]:,} bytes in 4 KB blocks), "
        f"Neon Euphoria {une[1]:.0%} ({une[0]:,} bytes).", "",
        "Every config passes [`tools/validate.py`](tools/validate.py): strict JSON, four "
        "presets at `pos 0–3`, documented names and ranges only, every handle/shake/LFO "
        "combination in range in the worst case, delay feedback never above 0.85, the SAMPLE "
        "row with the trigger on it, samples `1.wav`–`4.wav` in an accepted format, payload "
        "within the disk limit. They also pass the hub's own installation checker. **This is "
        "static validation; the packs haven't been confirmed on a physical EP-2350 yet.**", "",
        "**Tempo:** the FX-Mic has no tempo sync. Concrete Pulse is tuned for **130 BPM** "
        "(16th-note rotor echoes 0.115 s, dotted-8th tunnel 0.346 s, beat-rate pulse 2.17 Hz, "
        "8th-note rotor 4.33 Hz). Neon Euphoria is tuned for **140 BPM** (quarter-note echoes "
        "0.429 s, 8th echoes 0.214 s, dotted-8th ping-pong 0.321 s, beat-rate pump 2.33 Hz, "
        "8th-note sparkle 4.67 Hz). All of it runs freely; each effect's notes give the "
        "formula for other tempos.", "",
        "The presets also load in the hub's "
        f"[ND FX Maker]({HUB}build.html), so you can mix them with effects and sounds from "
        "every other collection.", "",
        "## Known limitations", ""] + LIMITS + [
        "", "## Repository layout", "", "```",
        "Concrete-Pulse/",
        "  fx-mic-disk/         config.json + 1-4.wav  → copy these five files to the drive root",
        "  presets/             each position as its own JSON",
        "  README.md            the pack guide",
        "Neon-Euphoria/         the same",
        "Documentation/         FX reference, quick reference, installation, sample inventory, design notes",
        "Artwork/               collection and pack artwork (SVG + 1200 px PNG)",
        "releases/              the three download zips",
        "previews/              rendered preview demos (wav + mp3)",
        "tools/",
        "  presets.py           every preset and sample defined once (edit here)",
        "  generate_samples.py  makes the 8 samples (7 synthesized, 1 from sources/; deterministic)",
        "sources/               Nola Drift's candy chop recording (48 kHz mono, no metadata)",
        "  artwork.py           draws the artwork",
        "  build.py             writes the pack folders, READMEs, docs and zips",
        "  render_previews.py   renders the preview demos from the samples",
        "  validate.py          static checks against the EP-2350 guide",
        "  export_hub.py        publishes the collection page and files to the FX-MIC hub",
        "```", "",
        "Rebuild everything (Python 3, numpy, scipy; ffmpeg for the mp3 previews; "
        "rsvg-convert for the PNGs):", "", "```",
        "python3 tools/generate_samples.py && python3 tools/build.py && "
        "python3 tools/render_previews.py && python3 tools/validate.py",
        "```", "",
        "## Licence & commercial use", "",
        "Samples, presets, previews, artwork and documentation: **CC BY 4.0**. Use them in any "
        "music, including commercial releases, DJ sets, live sets and streams; credit \"Nola "
        "Drift\" where credits are listed. Scripts in `tools/`: MIT. See [LICENSE](LICENSE). No "
        "teenage engineering factory samples, proprietary assets, sampled records, commercial "
        "music or copies of commercial synth presets are included: seven sounds were "
        "synthesized from scratch and the candy chop is Nola Drift's own recording.", "",
        "---", "",
        f"An independent community project by **Nola Drift** · [FX-MIC hub]({HUB}) · "
        "[buy me a coffee](https://buymeacoffee.com/sammibabe666)", ""]
    with open(os.path.join(ROOT, "README.md"), "w") as f:
        f.write("\n".join(L))


def main():
    missing = [s["name"] for v in SAMPLES.values() for s in v
               if not os.path.exists(os.path.join(SAMPLE_SRC, s["name"] + ".wav"))]
    if missing:
        sys.exit("Run tools/generate_samples.py first (missing: " + ", ".join(missing) + ")")
    shutil.rmtree(os.path.join(ROOT, "releases"), ignore_errors=True)
    os.makedirs(os.path.join(ROOT, "releases"))
    os.makedirs(os.path.join(ROOT, "Documentation"), exist_ok=True)
    artwork.write_all()
    for key in PACKS:
        build_pack(key)
    write_reference()
    write_quick_reference()
    write_installation()
    write_sample_inventory()
    write_root_readme()
    build_collection_zip()
    print("built: pack folders, READMEs, Documentation/, Artwork/, releases/*.zip")


if __name__ == "__main__":
    main()
