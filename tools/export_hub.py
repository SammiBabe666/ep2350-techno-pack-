#!/usr/bin/env python3
"""
Publish the TECHNO COLLECTION into the Unofficial TE FX-MIC Hub repo.

    python3 tools/export_hub.py /path/to/unofficial-TE-FX-mic-hub

Writes (and overwrites only these):
    techno.html                                  the collection page
    techno/<pack>/config.json, 1-4.wav, fx/N-name.json    (previews, single-file
                                                 downloads and ND FX Maker sounds)
    techno/previews/*.mp3                        the two preview demos
and replaces the "techno" entries in build.html's ND FX Maker catalog (CLEAN
SIGNAL is left out of the catalog: it's a SAMPLE-only chain, not an effect).
The home page card, nav links, counters, the installation assistant entry
(which also feeds Download All) are edited by hand: see the hub commit.

The three zips are linked straight from the GitHub repository's releases/
folder. Run tools/build.py and tools/render_previews.py first. The shared hub
CSS and scripts are read from the hub's own dream-eater.html so the page
always matches the site.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from presets import PACKS, SAMPLES  # noqa: E402
from build import pack_presets, preset_json, slug, ROOT, ALL_ZIP, DISK, QUICK, USES  # noqa: E402
import artwork  # noqa: E402

COLL = "techno"
PAGE = "techno.html"
REPO = "https://github.com/SammiBabe666/ep2350-techno-pack-"
RAW = REPO + "/raw/main/"
DESC = ("from the relentless pressure of underground warehouse techno to the euphoric glow of 90s "
        "european rave culture. two original performance collections built for the ep-2350 fx-mic. "
        "concrete pulse is the machine beneath the city: heavy low-end pressure, a steel rotor and a "
        "dark feedback tunnel. neon euphoria is the sunrise after the rave: a starlight shimmer, a "
        "vocal that pumps on every beat and candy-coloured harmonies.")
KEYS = {"concrete": ("download-concrete-pulse", "concretepulse", "Download: Concrete Pulse"),
        "neon": ("download-neon-euphoria", "neoneuphoria", "Download: Neon Euphoria")}
ALL_KEY = ("download-techno", "techno", "Download: Techno Collection")
GLYPH = {"concrete": "■", "neon": "✦"}
CLS = {"concrete": "cp", "neon": "ne"}
ROLE = {"concrete": "the machine", "neon": "the sunrise"}
MODE = {"oneshot": "one‑shot", "startstop": "start/stop loop", "hold": "hold"}
USE = {"oneshot": "press grey to fire it once.",
       "startstop": "press grey to start the loop, again to stop.",
       "hold": "plays while you hold grey; let go to cut it."}
PREVIEWS = {"concrete": ("concrete-pulse-preview.mp3", "concrete pulse"),
            "neon": ("neon-euphoria-preview.mp3", "neon euphoria")}

e = html.escape


def lo(t):
    """Hub prose is lowercase. Keep code spans as written."""
    parts = re.split(r"(`[^`]*`)", t)
    return "".join(f'<code class="ic">{e(p[1:-1])}</code>' if p.startswith("`") else e(p.lower())
                   for p in parts)


def ver(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def kb(path):
    return f"{round(os.path.getsize(path) / 1024):,} kb"


def num(v):
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


def zip_url(name):
    return RAW + "releases/" + name + ".zip"


def zip_kb(name):
    return kb(os.path.join(ROOT, "releases", name + ".zip"))


# ---------------------------------------------------------------- artwork
ART = {"concrete": lambda cls: artwork.concrete_pulse(cls, "cp" + cls),
       "neon": lambda cls: artwork.neon_euphoria(cls, "ne" + cls)}


def art_hero():
    return artwork.hero("art")


# ---------------------------------------------------------------- page parts
def dl_attrs(key):
    a, _, t = key
    return f'data-goatcounter-click="{a}" data-goatcounter-title="{t}"'


def mod_code(p, kind):
    m = p.get(kind)
    if not m:
        return ""
    row = p["chain"][m["row"]]
    fx, prm = row["effect"].lower(), m["param"]
    base = row.get(prm)
    if kind == "lfo":
        return f"{fx} {prm} ±{num(m['depth'])} · {m['shape']} · speed {num(m['speed'])}"
    return f"{fx} {prm} {num(base)} → {num(round(base + m['depth'], 4))}"


def fx_file(pack_key, p):
    return f"{COLL}/{PACKS[pack_key]['slug']}/fx/{p['pos']}-{slug(p['name'])}.json"


def pid(pack_key, p):
    """Page anchor for a preset. Both packs have a CLEAN SIGNAL, so the pack goes in front."""
    return f"{PACKS[pack_key]['slug']}-{slug(p['name'])}"


def mod_dd(p, kind):
    code = mod_code(p, kind)
    text = lo(p[kind + "_text"])
    return f'<dd>{text}<code>{e(code)}</code></dd>' if code else f'<dd class="mute">{text}</dd>'


def preset_card(p, pack_key, rel):
    once = '<span class="once">1×</span>'
    chips = '<span class="arr">→</span>'.join(
        f'<span class="chip">{i} {x["effect"].lower()}'
        f'{once if x["effect"] in ("DELAY", "REVERB", "HARMONY", "SSB") else ""}'
        f'</span>' for i, x in enumerate(p["chain"]))
    rows = "".join(
        f'<tr><td>{i}</td><td>{x["effect"].lower()}</td><td>'
        + (", ".join(f"{k} {num(v)}" for k, v in x.items() if k != "effect")
           or "defaults (plays the samples, passes the mic)") + "</td></tr>"
        for i, x in enumerate(p["chain"]))
    fxf = fx_file(pack_key, p)
    lfo = (f'<dt>lfo</dt><dd>{lo(p["lfo_text"])}<code>{e(mod_code(p, "lfo"))}</code></dd>'
           if p.get("lfo") else f'<dt>lfo</dt><dd class="mute">{lo(p["lfo_text"])}</dd>')
    return (
        f'<article class="preset" id="{pid(pack_key, p)}">'
        f'<header><span class="slot"><span class="btn orange"></span>position {p["pos"]}</span>'
        f'<span class="tag">{e(PACKS[pack_key]["title"].lower())}</span></header>'
        + (f'<p class="status">closest achievable interpretation · see “how”</p>' if p['status'] != 'Achievable' else '') +
        f'<h3>{e(p["name"].lower())}</h3><p class="desc">{lo(p["purpose"])}</p><dl>'
        f'<dt>sound</dt><dd>{lo(p["sonic"])}</dd>'
        f'<dt>handle</dt>{mod_dd(p, "handle")}'
        f'<dt>shake</dt>{mod_dd(p, "shake")}'
        f'{lfo}'
        f'<dt>how</dt><dd>{lo(p["limits"])}</dd>'
        f'<dt>try</dt><dd>{lo(p["live"])}</dd>'
        f'<dt>use on</dt><dd>{lo(p["sources"])}</dd>'
        f'</dl><div class="chain">{chips}</div>'
        f'<details><summary>technical · every parameter · handle min / mid / max</summary>'
        f'<table class="mini"><tr><th>row</th><th>effect</th><th>settings</th></tr>{rows}</table>'
        f'<table class="mini"><tr><th>handle</th><th>what you hear</th></tr>'
        f'<tr><td>0%</td><td>{lo(p["handle_min"])}</td></tr>'
        f'<tr><td>50%</td><td>{lo(p["handle_mid"])}</td></tr>'
        f'<tr><td>100%</td><td>{lo(p["handle_max"])}</td></tr></table>'
        f'<p class="mute">preset <code>pos {p["pos"]}</code> · trigger row 0 · samples run '
        f'through this chain (sample is row 0) · '
        f'<a href="{fxf}?v={ver(os.path.join(rel, fxf))}" download>this fx as json ↓</a></p>'
        f'</details></article>')


def sample_card(pack_key, s, rel):
    pslug = PACKS[pack_key]["slug"]
    f = f"{COLL}/{pslug}/{s['pos'] + 1}.wav"
    path = os.path.join(rel, f)
    with wave.open(path) as w:
        dur = w.getnframes() / w.getframerate()
        sr = w.getframerate()
    v = ver(path)
    return (
        f'<div class="sound smp" id="{s["name"]}"><button class="play" data-src="{f}?v={v}" '
        f'aria-label="play {e(s["label"])}"><span class="tri"></span></button>'
        f'<div class="sinfo"><div class="sname"><span class="btn white"></span>{s["pos"] + 1} · '
        f'<b>{e(s["label"])}</b><span class="mode">{MODE[s["playmode"]]}</span></div>'
        f'<div class="sdesc">{lo(s["desc"])}</div><div class="sdesc"><span class="mute">use:</span> '
        f'{USE[s["playmode"]]} made for <b>position {s["pos"]} · {e(s["fx"].lower())}</b>.</div><div class="bar"><i></i></div>'
        f'<div class="spec">{dur:.2f} s · wav · {sr / 1000:g} khz · 16‑bit · mono · {kb(path)} '
        f'<a href="{f}?v={v}" download="{pslug}-{s["pos"] + 1}-{s["name"]}.wav">download ↓</a>'
        f'</div></div></div>')


def preview_player(pack_key, rel, style=""):
    fn, label = PREVIEWS[pack_key]
    f = f"{COLL}/previews/{fn}"
    return (f'<div class="sound"{style}><button class="play" data-src="{f}?v={ver(os.path.join(rel, f))}" '
            f'aria-label="play preview {e(label)}"><span class="tri"></span></button>'
            f'<div class="sinfo"><div class="sname">preview · <b>{e(label)}</b></div>'
            f'<div class="bar"><i></i></div></div></div>')


def pack_section(i, pack_key, rel):
    pk = PACKS[pack_key]
    cfg = f"{COLL}/{pk['slug']}/config.json"
    presets = "".join(preset_card(p, pack_key, rel) for p in pack_presets(pack_key))
    samples = "".join(sample_card(pack_key, s, rel) for s in SAMPLES[pack_key])
    return (
        f'<section class="pack {CLS[pack_key]}" id="{pk["slug"]}">'
        f'<div class="packhead"><div class="phead2"><div>'
        f'<div class="eyebrow">pack {i} of 2 · {e(pk["subtitle"].lower())} · {e(pk["genre"].lower())}</div>'
        f'<h2>{e(pk["title"].lower())}</h2>'
        f'<p class="cline">{e(pk["tagline"].lower())}</p>'
        f'<p class="lead">{lo(pk["description"])}</p>'
        f'<p class="ident">{lo(pk["identity"])}</p>'
        f'<div class="cta"><a class="button primary" href="{zip_url(pk["zip"])}" '
        f'{dl_attrs(KEYS[pack_key])}>download {e(pk["title"].lower())} ({zip_kb(pk["zip"])}) ↓</a>'
        f'<a class="button" href="{cfg}?v={ver(os.path.join(rel, cfg))}" '
        f'download="{pk["slug"]}-config.json">config.json ↓</a>'
        f'<a class="button" href="{REPO}/tree/main/{pk["folder"]}">pack readme ↗</a></div>'
        f'<p class="note" data-dlwrap hidden><b data-dl="{KEYS[pack_key][1]}">0</b> lifetime downloads</p></div>'
        f'{ART[pack_key]("packart")}</div></div>'
        f'{preview_player(pack_key, rel, " style=\"margin:14px 0 4px\"")}'
        f'<h4>the four positions · orange button</h4>'
        f'<div class="callout"><span class="btn orange"></span>the orange button starts at the mic\'s own built‑in '
        f'no‑effect position, then steps through <b>position 0 → 1 → 2 → 3</b>. <b>position 0 is clean signal</b>: '
        f'a chain with only the sample block and no handle, shake or lfo, so your voice passes completely untouched '
        f'while the samples still play. positions 1–3 are the effects, and each one rests close to a usable voice until you move the handle.</div>'
        f'<div class="presets">{presets}</div>'
        f'<h4>the four samples · white button picks, grey plays</h4>'
        f'<div class="samples">{samples}</div>'
        f'<p class="note">every chain starts with <code>SAMPLE</code>, so each sound runs through '
        f'whichever position is active. each sample was made for one position (sample 1 is the clean reference), '
        f'but they all work with all four.</p></section>')


def overview_card(pack_key, rel):
    pk = PACKS[pack_key]
    items = "".join(f'<li>{e(p["name"].lower())}</li>' for p in pack_presets(pack_key))
    return (
        f'<article class="{CLS[pack_key]} card">{ART[pack_key]("cardart")}'
        f'<div class="cat">{e(pk["genre"].lower())}</div>'
        f'<h3>{GLYPH[pack_key]} {e(pk["title"].lower())}</h3>'
        f'<p class="ctag">{e(pk["tagline"].lower())}</p>'
        f'<p class="cdesc">{lo(pk["subtitle"])}. {lo(pk["description"].split(". Every")[0].split(": ", 1)[-1].rstrip(".") + ".")}</p>'
        f'<ul>{items}</ul><div class="count">clean + 3 fx · 4 samples · {pk["bpm"]} bpm · {ROLE[pack_key]}</div>'
        f'<div class="cta"><a class="button primary" href="{zip_url(pk["zip"])}" '
        f'{dl_attrs(KEYS[pack_key])}>download ↓</a>'
        f'<a class="button" href="#{pk["slug"]}">view details →</a></div></article>')


PAGE_CSS = """
.pack{scroll-margin-top:70px}.preset{scroll-margin-top:80px}
.packhead{border-radius:18px;padding:26px 26px 22px;margin-bottom:6px;position:relative;overflow:hidden}
.phead2{display:grid;grid-template-columns:minmax(0,1fr) 200px;gap:28px;align-items:center}
.packart{width:100%;max-width:200px;border-radius:14px;display:block;justify-self:end}
.cardart{width:100%;height:auto;border-radius:12px;display:block;margin-bottom:14px}
.tag{font:11px var(--mono);color:var(--o);margin-left:auto}
.preset h3{margin:0 0 2px;text-transform:lowercase}
.samples{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:6px}
.smp{margin:0;background:var(--paper);border:1px solid var(--line);scroll-margin-top:80px}
.spec{font:11px var(--mono);color:var(--mute);margin-top:8px}.spec a{color:var(--o);margin-left:6px;white-space:nowrap}
.ovw{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:22px}
.ovw .card{border-radius:18px;padding:18px;display:flex;flex-direction:column}
.ovw .card h3{margin:6px 0 2px;text-transform:lowercase}.ovw .cat{font:11px var(--mono);opacity:.8}
.ovw .ctag{font:12px var(--mono);margin:0 0 8px}.ovw .cdesc{font-size:14px;margin:0 0 10px}
.ovw ul{list-style:none;padding:0;margin:0 0 10px;font:12px/1.9 var(--mono)}.ovw li::before{content:"— "}
.ovw .count{font:12px var(--mono);opacity:.75;margin-bottom:14px}.ovw .cta{margin-top:auto}
.ovw .button{padding:10px 14px;font-size:12px}
.ident{font:12px var(--mono);margin:0 0 14px}
.docs h3{margin-top:30px}.docs p,.docs li{font-size:14.5px;max-width:760px}
.docs ul{padding-left:20px}.docs li{margin:4px 0}
.fileslist td:last-child{white-space:nowrap}.fileslist a{color:var(--o)}
.prevrow{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:16px}.prevrow .sound{margin:0}
@media(max-width:980px){.samples,.ovw,.prevrow{grid-template-columns:minmax(0,1fr)!important}}
@media(max-width:700px){.phead2{grid-template-columns:minmax(0,1fr)}.packart{justify-self:start;max-width:160px}}
@media(max-width:560px){.packhead{padding:20px 16px 18px}.tag{display:none}}
.btn.orange{background:#ff5a1f!important}
.status{font:11px var(--mono);color:var(--o);margin:0 0 6px;text-transform:lowercase}
dd code.ic,.lead code.ic,.cdesc code.ic,.sdesc code.ic{display:inline;margin:0;padding:1px 4px;font-size:.92em}
.qref td,.qref th{text-align:center}.qref td:first-child,.qref th:first-child{text-align:left}
.qref .s2{color:var(--o);font-weight:700}.qref .s0{color:var(--line)}
/* CONCRETE PULSE: black, concrete grey, steel, warning red */
.cp{--o:#d21f15}
.cp .packhead{background:#0b0b0c radial-gradient(70% 90% at 85% 10%,rgba(227,38,27,.22),transparent 60%);color:#e6e6e3;border:1px solid #000}
.cp .packhead::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 1px,transparent 1px 22px),repeating-linear-gradient(0deg,rgba(255,255,255,.03) 0 1px,transparent 1px 22px);pointer-events:none}
.cp .packhead>*{position:relative}
.cp .packhead .eyebrow,.cp .packhead .note{color:#9b9a95}.cp .packhead .lead{color:#d6d5d1}
.cp .packhead .cline,.cp .packhead .ident{color:#ff4a3d;font-weight:600}
.cp .packhead .button:not(.primary){border-color:#e6e6e3;color:#e6e6e3}.cp .packhead .button.primary{background:#e3261b;border-color:#e3261b;color:#fff}
.cp .chip{background:#18181a;color:#c9ccd1}.cp .preset{border-top:3px solid #8d8c87}
.ovw .cp.card{background:#0b0b0c radial-gradient(70% 90% at 85% 10%,rgba(227,38,27,.22),transparent 60%);color:#e6e6e3}
.ovw .cp .cat,.ovw .cp .ctag,.ovw .cp li::before{color:#ff4a3d}
.ovw .cp .button{border-color:#e6e6e3;color:#e6e6e3}.ovw .cp .button.primary{background:#e3261b;border-color:#e3261b;color:#fff}
/* NEON EUPHORIA: indigo, hot pink, cyan, sunrise yellow */
.ne{--o:#d4168a}
.ne .packhead{background:#16063d radial-gradient(70% 90% at 85% 100%,rgba(255,47,168,.35),transparent 60%);color:#fff6fb;border:1px solid #000}
.ne .packhead::before{content:"";position:absolute;inset:0;background:radial-gradient(rgba(34,228,255,.12) 1px,transparent 1.5px) 0 0/16px 16px;pointer-events:none}
.ne .packhead>*{position:relative}
.ne .packhead .eyebrow,.ne .packhead .note{color:#b8a6e6}.ne .packhead .lead{color:#efe6ff}
.ne .packhead .cline,.ne .packhead .ident{color:#ffe14d;font-weight:600}
.ne .packhead .button:not(.primary){border-color:#fff6fb;color:#fff6fb}.ne .packhead .button.primary{background:#ff2fa8;border-color:#ff2fa8;color:#16063d}
.ne .chip{background:#24104f;color:#22e4ff}.ne .preset{border-top:3px solid #ff2fa8}
.ovw .ne.card{background:#16063d radial-gradient(70% 90% at 85% 100%,rgba(255,47,168,.35),transparent 60%);color:#fff6fb}
.ovw .ne .cat,.ovw .ne .ctag,.ovw .ne li::before{color:#ffe14d}
.ovw .ne .button{border-color:#fff6fb;color:#fff6fb}.ovw .ne .button.primary{background:#ff2fa8;border-color:#ff2fa8;color:#16063d}
.tctitle{font-family:var(--mono);letter-spacing:-.02em}
.art{width:100%;max-width:290px;justify-self:center;border-radius:18px;display:block}
"""


def docs_section(disk_cp, disk_ne):
    return f"""
<section class="docs" id="docs"><div class="secnum">04</div><h2>documentation</h2>
<p class="lead">built against teenage engineering's <a href="https://teenage.engineering/guides/ep-2350">official ep–2350 guide ↗</a>. every pack has its own readme, and the full source, scripts and validator are in the <a href="{REPO}">github repository ↗</a>.</p>
<h3 id="install">install a pack</h3>
<ol class="steps">
<li><b>easiest:</b> use the hub's <a href="./?assist=techno#assistant">installation assistant</a>. on desktop chrome or edge it can check, back up and write the pack straight to the mic over usb; on phones and other browsers it prepares a zip and walks you through the copy.</li>
<li><b>update first.</b> get the latest ep–2350 firmware from teenage.engineering/downloads. reloading a config by ejecting needs firmware 1.0.5 or newer.</li>
<li><b>download</b> a pack and unzip it. a pack zip is one folder holding the five drive files, <span class="files">config.json</span> and <span class="files">1.wav</span>–<span class="files">4.wav</span>, plus the pack's readme. in the complete collection (and the hub's download‑all zip) the five files sit in each pack's <span class="files">fx-mic-disk</span> folder.</li>
<li><b>open the fx‑mic.</b> remove the lower lid, connect usb‑c to your computer and press the handle to power it on. the <span class="files">fx-mic disk</span> drive appears.</li>
<li><b>back up</b> the files already on the drive by copying them to a folder on your computer. this is how you restore your original configuration later.</li>
<li><b>copy</b> the five files to the <b>root</b> of the drive, replacing what's there. copy the files, not the folder, and leave the readme off. on a mac, run <code>dot_clean "/Volumes/fx-mic disk"</code> before ejecting.</li>
<li><b>eject</b> the drive. the mic restarts and loads the pack.</li>
<li><b>play it.</b> orange: built‑in no‑effect → 0 clean signal → 1 → 2 → 3. white picks a sound, grey plays it. push the handle, shake the mic.</li>
</ol>
<div class="callout"><b>on a phone or tablet?</b> iphone, ipad and android browsers can't write to the mic over usb. download the pack zip, open it in the <b>files</b> app (tap it to unzip), and copy the five files from a computer, or follow the assistant's mobile steps. the assistant also checks a zip before you touch the mic.</div>
<h3>restore your original configuration</h3>
<p>copy your backup back to the root of the drive, replacing the pack, and eject. teenage engineering doesn't publish a factory config file or a factory‑reset procedure, so your backup is the way back: keep it. the <a href="recovery.html">recovery &amp; safety center</a> walks through it.</p>
<h3>troubleshooting</h3>
<div class="tablewrap"><table><tr><th>problem</th><th>fix</th></tr>
<tr><td><b>won't start after copying</b></td><td>connect it and hold <b>white + grey</b> while it powers on. the unit skips the config so you can fix or replace the file.</td></tr>
<tr><td><b>white button plays the built‑in sounds</b></td><td>the wavs didn't copy. copy all five files again.</td></tr>
<tr><td><b>copied the fx-mic-disk folder</b></td><td>the mic only reads the root of the drive. move the five files out of the folder.</td></tr>
<tr><td><b>position 0 sounds like nothing happens</b></td><td>that's right: clean signal is clean on purpose. press orange again for the effects.</td></tr>
<tr><td><b>echoes or pulses off‑tempo</b></td><td>concrete pulse is set for 130 bpm, neon euphoria for 140, free‑running. each fx's "how" note gives the formula to retune.</td></tr>
<tr><td><b>candy rave out of tune</b></td><td>the harmony is in tune at the two ends of the handle: a fifth at rest, an octave fully pushed. the middle is playful on purpose.</td></tr>
<tr><td><b>pressure drop or hands up too loud</b></td><td>there's no limiter. set the volume knob under the lid with the handle fully pushed.</td></tr></table></div>
<h3 id="controls">the controls with these packs</h3>
<div class="tablewrap"><table><tr><th>control</th><th>what it does</th></tr>
<tr><td><span class="btn orange"></span><b>orange button</b></td><td>cycles the built‑in no‑effect position → <b>0 clean signal</b> → 1 → 2 → 3.</td></tr>
<tr><td><span class="btn white"></span><b>white button</b></td><td>selects sample 1–4.</td></tr>
<tr><td><span class="btn grey"></span><b>grey button</b></td><td>plays the selected sample: <b>one‑shot</b> once, <b>start/stop</b> loops until pressed again.</td></tr>
<tr><td><b>handle</b></td><td>the main move of each fx: drive the pressure, add steel, flood the tunnel; lift into the hall, bring in the bounce, bend the harmony. on position 0 it does nothing.</td></tr>
<tr><td><b>shake</b></td><td>a momentary accent: distortion slam, 16th rattle, feedback swell; reverb stretch, drive burst, echo pile‑up.</td></tr>
<tr><td><b>lfo</b></td><td>a beat‑rate filter pulse, the 8th‑note rotor, a slowly opening tunnel; air‑band glitter, the beat‑rate pump, random echo sparkle.</td></tr></table></div>
<h3>how to perform these packs</h3>
<ul>
<li>keep position 0 (clean signal) for words that matter and switch in for chants, hooks, builds and breakdowns.</li>
<li>concrete pulse: pressure drop for peak‑time chants and drops, steel rotor for rhythmic one‑word loops in time with the hats, tunnel feedback for breakdowns and single words left to echo.</li>
<li>neon euphoria: starlight lift for the chorus, hands up for crowd calls and rap verses, candy rave for hooks and bent ad‑libs.</li>
<li>shake is punctuation: one flick on the word or beat you want to hit.</li>
<li>more in the <a href="academy.html">performance academy</a>: techno and eurodance lessons for every level.</li>
</ul>
<h3 id="compat">hardware compatibility</h3>
<ul><li>teenage engineering <b>ep–2350 fx‑mic</b>, latest firmware recommended; eject‑to‑reload needs 1.0.5+.</li>
<li>uses only documented effects and parameters: <code>SAMPLE</code>, <code>LOWPASS</code>, <code>HIGHPASS</code>, <code>EQUALISER</code>, <code>DIST</code>, <code>HARMONY</code>, <code>RING</code>, <code>DELAY</code>, <code>REVERB</code>. no <code>BUS</code> routing or other undocumented keys.</li>
<li><code>DELAY</code>, <code>REVERB</code> and <code>HARMONY</code> appear at most once per chain (marked <span class="once">1×</span>).</li>
<li>position 0 is a sample‑only chain with no modulation. the mic's own built‑in no‑effect position is untouched.</li>
<li>no compressor, sidechain, gate, shimmer reverb or tempo sync: the ep–2350 doesn't have them, so nothing here pretends to. two fx are marked <i>closest achievable interpretation</i> and explain what they do instead.</li></ul>
<h3 id="specs">technical specifications</h3>
<div class="tablewrap"><table><tr><th>item</th><th>concrete pulse</th><th>neon euphoria</th></tr>
<tr><td><b>samples</b></td><td colspan="2">wav pcm · 22,050 hz · 16‑bit · mono · seven synthesized from scratch (deterministic, fixed seed), the candy chop recorded by <span class="nd">Nola Drift</span> · no teenage engineering factory sounds, no sampled records, no commercial presets</td></tr>
<tr><td><b>levels</b></td><td colspan="2">peaks −3 dbfs, tpdf dither, loops are two bars and repeat without a click</td></tr>
<tr><td><b>disk payload</b></td><td>{disk_cp}</td><td>{disk_ne}</td></tr>
<tr><td><b>tempo</b></td><td>130 bpm · 16th 0.115 s · dotted 8th 0.346 s · beat pulse 2.17 hz · rotor 4.33 hz</td><td>140 bpm · quarter 0.429 s · 8th 0.214 s · dotted 8th 0.321 s · pump 2.33 hz · sparkle 4.67 hz</td></tr>
<tr><td><b>feedback</b></td><td colspan="2">no delay feedback can exceed 0.82, even with handle, shake and lfo combined, so echoes always decay.</td></tr>
<tr><td><b>modulation</b></td><td colspan="2">every reachable value stays in range under the worst case: lfo treated as bipolar, handle + shake + lfo summed on a shared parameter.</td></tr></table></div>
<h3 id="limits">limitations</h3>
<div class="tablewrap"><table><tr><th>effect</th><th>ep–2350 limitation</th><th>what this collection does</th></tr>
<tr><td><b>hands up</b></td><td>no compressor or sidechain</td><td>a beat‑rate sawtooth lfo on a broad eq band makes the body duck and swell.</td></tr>
<tr><td><b>starlight lift</b></td><td>no shimmer reverb</td><td>a quiet <code>HARMONY</code> octave in front of a bright hall. how loud the octave sits depends on the firmware's <code>dry-level</code> reading.</td></tr>
<tr><td><b>pressure drop</b></td><td>no limiter</td><td>eq and capped saturation; peaks aren't controlled.</td></tr>
<tr><td><b>all echoes and pulses</b></td><td>no tempo sync</td><td>130 / 140 bpm values; each fx says how to retune.</td></tr></table></div>
<h3 id="confirm">to confirm on hardware</h3>
<p>these packs pass static validation (below) and this hub's installation checker. <b>they haven't been played on a physical ep–2350 yet.</b> the official guide doesn't specify these, so values were chosen to be safe under either reading:</p>
<ul>
<li><b>delay <code>time</code></b> read as seconds; <b>lfo speed</b> as cycles per second.</li>
<li><b>filter cutoffs</b> are normalised 0–1; their hz mapping isn't published.</li>
<li><b>lfo polarity</b> treated as bipolar, so either reading stays in range.</li>
<li><b>harmony <code>dry-level</code></b>: the mix between your voice and the harmony voice isn't documented.</li>
</ul>
<h3 id="validation">validation</h3>
<p>checked by <code>tools/validate.py</code> in the source repo: strict json, exactly four presets at <code>pos 0–3</code>, documented effect and parameter names only, every value and every modulated value in range, delay/reverb/harmony once per chain, sample block at row 0 with the trigger on it, valid handle/shake/lfo targets, no duplicate chains, samples named 1–4.wav in an accepted format, and the disk payload within ≈1 mb. the same rules as this hub's <span class="nd">ND FX Maker</span>, where all six effects and all eight sounds are available.</p>
<p class="note">the two previews are offline renders of the pack samples through software models of each position, two bars each (0 → 1 → 2 → 3), made to show what each one is for. the mic's own sound will differ.</p>
</section>"""


def quick_section():
    head = "".join(f"<th>{e(u.lower())}</th>" for u in USES)
    rows = ""
    for k, pk in PACKS.items():
        for p in pack_presets(k):
            cells = "".join(f'<td class="s{v}">{"★★" if v == 2 else "★" if v else "·"}</td>' for v in QUICK[p["name"]])
            rows += (f'<tr><td><a href="#{pid(k, p)}"><b>{e(p["name"].lower())}</b></a> '
                     f'<span class="mute">· {e(pk["title"].lower())} {p["pos"]}</span></td>{cells}</tr>')
    return (f'<section id="quick"><div class="secnum">01</div><h2>which position for what</h2>'
            f'<p class="lead">a quick reference across both packs. ★★ best fit · ★ works well · · not what it\'s for.</p>'
            f'<div class="tablewrap"><table class="qref"><tr><th>position</th>{head}</tr>{rows}</table></div></section>')


def downloads_section(rel):
    rows = [f'<tr><td><b>complete collection</b></td><td>both packs in separate folders (each with its fx-mic-disk '
            f'folder, readme and per‑position json), documentation, licence</td><td><a href="{zip_url(ALL_ZIP)}" {dl_attrs(ALL_KEY)}>'
            f'zip · {zip_kb(ALL_ZIP)} ↓</a></td></tr>']
    for k, pk in PACKS.items():
        rows.append(f'<tr><td><b>{e(pk["title"].lower())}</b></td><td>config.json and 1–4.wav, the '
                    f'five files to copy to the mic, plus the pack readme</td><td><a href="{zip_url(pk["zip"])}" '
                    f'{dl_attrs(KEYS[k])}>zip · {zip_kb(pk["zip"])} ↓</a></td></tr>')
    for k, pk in PACKS.items():
        c = f"{COLL}/{pk['slug']}/config.json"
        rows.append(f'<tr><td>{e(pk["title"].lower())} config</td><td>the pack\'s config.json on its own</td>'
                    f'<td><a href="{c}?v={ver(os.path.join(rel, c))}" download="{pk["slug"]}-config.json">'
                    f'json ↓</a></td></tr>')
    for k, (fn, label) in PREVIEWS.items():
        f = f"{COLL}/previews/{fn}"
        rows.append(f'<tr><td>preview · {e(label)}</td><td>rendered demo of the pack, all four positions</td>'
                    f'<td><a href="{f}?v={ver(os.path.join(rel, f))}" download>mp3 · {kb(os.path.join(rel, f))} ↓</a> · '
                    f'<a href="{RAW}previews/{fn.replace(".mp3", ".wav")}">wav ↓</a></td></tr>')
    for k, pk in PACKS.items():
        rows.append(f'<tr><td>{e(pk["title"].lower())} readme</td><td>the pack guide: positions, every fx, '
                    f'parameters, install, limitations</td>'
                    f'<td><a href="{REPO}/blob/main/{pk["folder"]}/README.md">github ↗</a></td></tr>')
    for fn, what in [("FX-Reference.md", "all 8 positions in depth: chain, parameters, handle min/mid/max, shake, limits"),
                     ("Quick-Reference.md", "which position for clean vocals, chants, hooks, builds, breakdowns, sample play"),
                     ("Installation.md", "install, mobile, restore, troubleshooting"),
                     ("Sample-Inventory.md", "the eight samples and how they were made"),
                     ("Design-Notes.md", "design decisions, compromises and safety margins")]:
        rows.append(f'<tr><td>{e(fn.rsplit(".", 1)[0].lower().replace("-", " "))}</td><td>{what}</td>'
                    f'<td><a href="{REPO}/blob/main/Documentation/{fn}">github ↗</a></td></tr>')
    rows.append(f'<tr><td>artwork</td><td>collection and pack artwork, svg and png</td>'
                f'<td><a href="{REPO}/tree/main/Artwork">github ↗</a></td></tr>')
    rows.append(f'<tr><td>licence</td><td>cc by 4.0 for sounds, presets and docs · mit for scripts</td>'
                f'<td><a href="{REPO}/blob/main/LICENSE">github ↗</a></td></tr>')
    return (f'<section id="downloads"><div class="secnum">05</div><h2>downloads</h2>'
            f'<p class="lead">the zips come straight from the <a href="{REPO}">github repository ↗</a>. '
            f'free for any music, including commercial releases: credit "<span class="nd">Nola Drift</span>". '
            f'the collection is also in the hub\'s <a href="./">download all</a> zip.</p>'
            f'<div class="tablewrap"><table class="fileslist"><tr><th>file</th><th>what\'s inside</th><th></th></tr>'
            f'{"".join(rows)}</table></div><p class="note">single samples and single fx: use the download links on '
            f'each sample and in each position\'s "technical" panel above.</p></section>')


CALLOUT_HEAR = ('<p class="callout" style="margin:18px 0">what the effects hear: your voice (or anything near the mic) '
                'through its built‑in microphone, plus the pack&#x27;s four samples. the fx‑mic has no audio input, so beats, '
                'loops and tracks reach it as samples you load, or through the air from a speaker it can hear. '
                '<a href="academy.html#/l/instruments-how-the-mic-hears">more in the academy</a>.</p>')
CALLOUT_HELP = ('<div class="callout" style="margin-top:34px"><b>not working?</b> the hub has a <a href="./#help">troubleshooting '
                'guide</a> for the most common problems: the drive not showing up, the mic not starting, "not enough disk space", '
                'built‑in sounds playing instead of the pack, and more. <b>having trouble installing?</b> the '
                '<a href="recovery.html?from=collection#wizard">recovery &amp; safety center</a> walks you back step by step, '
                'with backups, a config checker and the white + grey recovery start‑up.</div>')


def write_page(hub):
    src = open(os.path.join(hub, "dream-eater.html")).read()
    head_css = src[src.index("<style>"):src.index('<style id="dream-eater">')]
    tail = src[src.index("<script>\nlet cur=null;"):]
    pz = {k: os.path.join(hub, COLL, PACKS[k]["slug"]) for k in PACKS}

    def disk(k):
        b = sum(-(-os.path.getsize(os.path.join(pz[k], f)) // 4096) * 4096
                for f in ["config.json"] + [f"{i}.wav" for i in range(1, 5)])
        return f"{b:,} bytes in 4 kb blocks ({b / 983616:.0%} of the safe ≈1 mb)"

    zall_link = zip_url(ALL_ZIP)
    aside = ['<a href="#overview"><span class="n">00</span>overview</a>',
             '<a class="h" href="#quick"><span class="n">01</span>which position for what</a>']
    for i, (k, pk) in enumerate(PACKS.items(), 2):
        aside.append(f'<a class="h" href="#{pk["slug"]}"><span class="n">0{i}</span>{e(pk["title"].lower())}</a>')
        aside += [f'<a href="#{pid(k, p)}">{p["pos"]} · {e(p["name"].lower())}</a>' for p in pack_presets(k)]
    aside += ['<a class="h" href="#docs"><span class="n">04</span>documentation</a>',
              '<a href="#install">install</a>', '<a href="#controls">controls</a>',
              '<a href="#compat">compatibility</a>', '<a href="#specs">specifications</a>',
              '<a href="#limits">limitations</a>',
              '<a href="#confirm">to confirm on hardware</a>', '<a href="#validation">validation</a>',
              '<a class="h" href="#downloads"><span class="n">05</span>downloads</a>']
    cmp_rows = (
        '<tr><td><b>positions</b></td>' + "".join(
            f'<td>{" · ".join(e(p["name"].lower()) for p in pack_presets(k))}</td>' for k in PACKS) + '</tr>'
        '<tr><td><b>samples</b></td>' + "".join(
            f'<td>{" · ".join(e(s["label"]) for s in SAMPLES[k])}</td>' for k in PACKS) + '</tr>'
        '<tr><td><b>tempo</b></td><td>130 bpm</td><td>140 bpm</td></tr>'
        '<tr><td><b>processing</b></td><td>low eq, saturation, ring mod, rotating resonant band, 16th and dotted‑8th delay, dark reverb</td><td>air eq, octave and fifth harmony, hall, beat‑rate eq pump, 8th and ping‑pong delay</td></tr>'
        '<tr><td><b>handle feel</b></td><td>drive it, add steel, flood the tunnel</td><td>lift it, bounce it, bend it</td></tr>'
        '<tr><td><b>start here if…</b></td><td>you perform over warehouse techno</td><td>you sing or shout over rave and eurodance</td></tr>')
    k1, k2 = list(PACKS)
    body = f"""<body>
<div class="top"><a class="logo" href="./"><span class="dot"></span><span class="nd">Nola Drift</span> · fx‑mic hub</a>
<nav><a href="./">← all collections</a><a href="#{PACKS[k1]["slug"]}">concrete pulse</a><a href="#{PACKS[k2]["slug"]}">neon euphoria</a><a href="#docs">docs</a><a href="./?assist=techno#assistant">install</a><a href="./#help">not working?</a><a class="dl" href="{zall_link}" {dl_attrs(ALL_KEY)}>download ↓</a><a class="coffee" href="https://buymeacoffee.com/sammibabe666" target="_blank" rel="noopener" aria-label="buy me a coffee" data-goatcounter-click="buy-me-a-coffee" data-goatcounter-title="Buy me a coffee">☕<span class="ctext"> buy me a coffee</span></a></nav></div>
<div class="wrap"><aside>
{chr(10).join(aside)}
</aside><main>
<div class="hero" id="overview"><div>
<div class="eyebrow">collection 10 · unofficial fx packs for the ep–2350 fx‑mic</div>
<h1>techno<br><em>collection.</em></h1>
<p class="cline" style="font:14px var(--mono);color:var(--o);margin:0 0 12px">two worlds of electronic movement. one microphone.</p>
<p class="lead">{lo(DESC)}</p>
<div class="stats"><div><b>2</b>packs</div><div><b>8</b>positions</div><div><b>8</b>original samples</div><div><b>free</b>commercial use</div><div data-dlwrap hidden><b data-dl="technoall">0</b>lifetime downloads</div></div>
<div class="cta"><a class="button primary" href="{zall_link}" {dl_attrs(ALL_KEY)}>download the complete collection ({zip_kb(ALL_ZIP)}) ↓</a><a class="button" href="./?assist=techno#assistant">install assistant</a><a class="button" href="#docs">install guide</a><a class="button" href="{REPO}">github ↗</a></div>
<p class="note">an independent community project by <span class="nd">Nola Drift</span> · original sounds (synthesized, plus one recorded voice), free for any music including commercial releases · unofficial fan project, not made or endorsed by teenage engineering.</p>
</div>{art_hero()}</div>

<section style="padding-top:40px"><div class="secnum">00</div><h2>two sides of the same dance floor</h2>
<p class="lead">concrete pulse is the machine beneath the city: dark, hypnotic, physical, built for the warehouse at 130 bpm. neon euphoria is the sunrise after the rave: bright, euphoric and colourful at 140 bpm. each pack has a clean position 0, three effects and four original samples. one pack lives on the mic at a time.</p>
<div class="prevrow">{preview_player(k1, hub)}{preview_player(k2, hub)}</div>
<div class="ovw">{overview_card(k1, hub)}{overview_card(k2, hub)}</div>
<div class="tablewrap" style="margin-top:18px"><table class="cmp"><tr><th></th><th>concrete pulse</th><th>neon euphoria</th></tr>
{cmp_rows}</table></div>
</section>

{quick_section()}

{CALLOUT_HEAR}
{pack_section(1, k1, hub)}
{pack_section(2, k2, hub)}
{docs_section(disk(k1), disk(k2))}

{downloads_section(hub)}

{CALLOUT_HELP}
<div class="support"><p><b>these packs are free, forever.</b> if they found a place in your sets, you can say thanks with a coffee. 🖤</p><a class="button" href="https://buymeacoffee.com/sammibabe666" target="_blank" rel="noopener" data-goatcounter-click="buy-me-a-coffee" data-goatcounter-title="Buy me a coffee">☕ buy me a coffee</a></div>
<div class="brandfoot"><img src="media/nola_drift_logo.png" alt="Nola Drift" width="900" height="569" loading="lazy"></div>
<footer><span class="nd">Nola Drift</span> · <a href="./">fx‑mic hub</a> · <a href="{REPO}">techno collection on github</a> · <a href="https://teenage.engineering/guides/ep-2350">official ep–2350 guide</a><br>
an independent community project. ep–2350 and fx‑mic are products of teenage engineering. these packs are not made, endorsed or supported by them.<br><a href="https://buymeacoffee.com/sammibabe666" data-goatcounter-click="buy-me-a-coffee" data-goatcounter-title="Buy me a coffee">☕ buy me a coffee</a></footer>
</main></div>
"""
    head = (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width,initial-scale=1">\n<title>techno collection · Nola Drift fx‑mic hub</title>\n'
        '<meta name="description" content="TECHNO COLLECTION for the FX-MIC: Concrete Pulse (underground techno) and '
        'Neon Euphoria (90s Eurodance). A clean position plus 3 effects per pack, 8 original samples, previews, '
        'downloads, USB and mobile install and full documentation. Unofficial, by Nola Drift.">\n'
        '<link rel="icon" type="image/png" href="favicon.png">\n'
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
        f'{head_css}<style id="techno">{PAGE_CSS}</style></head>')
    with open(os.path.join(hub, PAGE), "w") as f:
        f.write(head + body + tail)


# ---------------------------------------------------------------- assets
def copy_assets(hub):
    base = os.path.join(hub, COLL)
    shutil.rmtree(base, ignore_errors=True)
    for k, pk in PACKS.items():
        d = os.path.join(base, pk["slug"])
        os.makedirs(os.path.join(d, "fx"))
        for fn in ["config.json"] + [f"{i}.wav" for i in range(1, 5)]:
            shutil.copy(os.path.join(ROOT, pk["folder"], DISK, fn), os.path.join(d, fn))
        for p in pack_presets(k):
            with open(os.path.join(hub, fx_file(k, p)), "w") as f:
                json.dump(preset_json(p), f, indent=2, ensure_ascii=False)
                f.write("\n")
    os.makedirs(os.path.join(base, "previews"))
    for fn, _ in PREVIEWS.values():
        shutil.copy(os.path.join(ROOT, "previews", fn), os.path.join(base, "previews", fn))


def update_builder(hub):
    path = os.path.join(hub, "build.html")
    src = open(path).read()
    m = re.search(r'(<script id="catalog" type="application/json">)(.*?)(</script>)', src, re.S)
    cat = json.loads(m.group(2))
    cat["collections"] = [c for c in cat["collections"] if c["id"] != "techno"] + [{
        "id": "techno", "name": "techno collection", "glyph": "■", "color": "#e3261b",
        "page": PAGE, "commercial": True}]
    cat["fx"] = [f for f in cat["fx"] if f["c"] != "techno"]
    cat["sounds"] = [s for s in cat["sounds"] if s["c"] != "techno"]
    for pi, (k, pk) in enumerate(PACKS.items()):
        for fi, p in enumerate(pack_presets(k)):
            if not p.get("handle") and len(p["chain"]) == 1:
                continue  # CLEAN SIGNAL: a SAMPLE-only chain, not an effect to mix in
            pj = preset_json(p)
            cat["fx"].append({
                "id": f"techno{pi}f{fi}", "c": "techno", "pack": pk["title"].lower(),
                "name": p["name"].lower(),
                "desc": f"{p['purpose']} Handle: {p['handle_text']} Shake: {p['shake_text']}",
                "chain": [x["effect"].lower() for x in p["chain"]], "sfirst": True,
                "preset": {kk: pj[kk] for kk in ("name", "list", "handle", "shake", "lfo", "trigger")
                           if kk in pj},
                "bad": []})
        for si, s in enumerate(SAMPLES[k]):
            url = f"{COLL}/{pk['slug']}/{s['pos'] + 1}.wav"
            with wave.open(os.path.join(hub, url)) as w:
                dur, sr = round(w.getnframes() / w.getframerate(), 2), w.getframerate()
            cat["sounds"].append({"id": f"techno{pi}s{si}", "c": "techno", "pack": pk["title"].lower(),
                                  "name": s["label"], "url": url,
                                  "bytes": os.path.getsize(os.path.join(hub, url)),
                                  "dur": dur, "sr": sr, "mode": s["playmode"]})
    new = json.dumps(cat, ensure_ascii=False, separators=(",", ":"))
    src = src[:m.start(2)] + new + src[m.end(2):]
    open(path, "w").write(src)
    return len(cat["fx"]), len(cat["sounds"]), len(cat["collections"])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    hub = os.path.abspath(sys.argv[1])
    if not os.path.exists(os.path.join(hub, "dream-eater.html")):
        sys.exit("that doesn't look like the hub repo")
    copy_assets(hub)
    write_page(hub)
    nfx, nsnd, ncoll = update_builder(hub)
    print(f"hub updated: {PAGE}, {COLL}/, ND FX Maker catalog now {nfx} fx / {nsnd} sounds / {ncoll} collections")


if __name__ == "__main__":
    main()
