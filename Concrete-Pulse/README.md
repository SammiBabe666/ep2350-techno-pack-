# CONCRETE PULSE

### Underground Techno — Mechanical Pressure

**Feel the pressure. Become the machine.** · part of the **TECHNO COLLECTION**, an independent community project by **Nola Drift** for the teenage engineering EP-2350 FX MIC.

> Unofficial fan project. Not made, endorsed or supported by teenage engineering.

## The collection

From the relentless pressure of underground warehouse techno to the euphoric glow of 90s European rave culture. Two original performance collections built for the EP-2350 FX-Mic.

This is pack 1 of 2. The other one is [NEON EUPHORIA](../Neon-Euphoria/README.md).

## This pack

Warehouse techno for the voice: a clean reference position, a heavy low-end pressure drive, a metallic ring-modulated rotor that ticks in 8th notes, and a dark dotted-8th tunnel of filtered feedback. Every effect rests close to a usable voice and turns into the machine as you push.

*Dark, hypnotic, physical and mechanical. The machine beneath the city.* Tuned for **130 BPM** (underground techno · warehouse · industrial club).

## The four positions

The orange button steps through the mic's own built-in **no-effect** position and then **positions 0 → 1 → 2 → 3** from `config.json`. **Position 0 is CLEAN SIGNAL**: a chain that holds only the `SAMPLE` block, with no handle, shake or LFO, so your voice passes completely untouched while the pack's samples still play. Positions 1–3 are the three effects.

| Position | Effect | What it is | Handle | Shake | LFO |
|---|---|---|---|---|---|
| **0** | **CLEAN SIGNAL** | A completely clean, unaffected performance position: your real voice, with the pack's samples still on the white and grey buttons. | Does nothing, on purpose. The position stays clean however you move. | Does nothing, on purpose. | None. |
| **1** | **PRESSURE DROP** | Make the voice heavy and physical: low end forward, controlled saturation, and a pulse that moves on the beat. | Drives the saturation: distortion mix rises. | Slam: distortion amount jumps from 10 to 35 for a moment. | Sine at 2.17 Hz (one cycle per beat at 130 BPM), ±0.08 on the low-pass: the top end breathes with the kick. |
| **2** | **STEEL ROTOR** | Turn the voice into a machine part: metallic resonance and rhythmic mechanical movement. | Adds steel: ring-modulator mix rises. | Rattle: the 16th echoes' feedback jumps from 0.35 to 0.75. | Sine at 4.33 Hz (one cycle per 8th note at 130 BPM), ±0.15 on the resonant band: the rotor. |
| **3** | **TUNNEL FEEDBACK** | Dark spatial echoes, filtered feedback and the size of an empty warehouse. | Floods the tunnel: delay wet level rises. | Feedback swell: echo jumps from 0.47 to 0.64 and the repeats build before fading. | Very slow sine (one cycle every 10 s), ±0.10 on the repeats' low-pass: the tunnel opens and closes. |

## The effects

### 0 · CLEAN SIGNAL

Exactly what goes into the microphone. No colour, no movement.

- **When to use it:** Announcements, clean verses, level checks, A/B against the effects.
- **Works on:** Anything. Start the concrete loop here as a clean reference beat.
- **Perform:** Talk to the floor between drops, then step into Pressure Drop. Use it to check your level before a set.
- **Handle:** 0% Clean. · 50% Clean. · 100% Clean.
- **Status:** Achievable. The mic also has its own built-in no-effect position before position 0. CLEAN SIGNAL is the clean position that can still play this pack's samples.

### 1 · PRESSURE DROP

At rest: a chesty, warm voice with a little grit and a top end that breathes once per beat at 130 BPM. Pushing in drives the saturation until it's a distorted transmission over the kick. A shake slams the drive for a moment.

- **When to use it:** Peak-time chants, drops, low spoken phrases over the kick.
- **Works on:** Shouted or spoken phrases, low chants, beatbox kicks, and the rumble loop.
- **Perform:** Rest on it for a chant over the groove, push on the last bar before the drop, shake on the downbeat.
- **Handle:** 0% Mix 0.25: warm, heavy, still clear. · 50% Mix 0.53: gritty, pushed, in your face. · 100% Mix 0.80: a distorted transmission.
- **Status:** Achievable. The beat pulse is free-running at 130 BPM: the mic has no tempo sync. For another tempo set the LFO `speed` to BPM ÷ 60.

### 2 · STEEL ROTOR

At rest: a voice with a faint metallic edge, a resonant band sweeping up and down twice per beat and a quick 16th-note ricochet. Pushing in adds ring modulation until it's a robotic steel voice. A shake rattles the 16th echoes.

- **When to use it:** Rhythmic chants, robotic hooks, breakdown textures.
- **Works on:** Short words, counts, mouth clicks and percussion, and the steel percussion loop.
- **Perform:** Repeat one short word in time with the hats and let the rotor move it. Push in for the robot voice, shake on the off-beat.
- **Handle:** 0% Ring 0.12: a voice with a metallic edge. · 50% Ring 0.37: half voice, half machine. · 100% Ring 0.62: a robotic steel voice.
- **Status:** Achievable. Free-running: 0.116 s echoes and 4.33 Hz rotation are 130 BPM values. For other tempos set `time` to 15 ÷ BPM and `speed` to BPM ÷ 30.

### 3 · TUNNEL FEEDBACK

At rest: a darkened voice with dotted-8th echoes trailing into a concrete room, the repeats slowly opening and closing. Pushing in floods the tunnel until the echoes are as loud as the voice. A shake swells the feedback, which then dies away.

- **When to use it:** Breakdowns, intros, outros, dub-techno answers.
- **Works on:** Single words, breaths, long notes, and the tunnel stab.
- **Perform:** One word on the last beat of a phrase, then pull back and let the tunnel answer. For a breakdown, push in and shake.
- **Handle:** 0% Wet 0.30: echoes trail behind the voice. · 50% Wet 0.58: the voice sits inside the tunnel. · 100% Wet 0.85: echoes as loud as the voice.
- **Status:** Achievable. Not tempo-synced: 0.347 s is a dotted 8th at 130 BPM. For other tempos set `time` to 45 ÷ BPM.

## Technical parameters

Every chain starts with `SAMPLE` (row 0, the trigger row), so the pack's sounds play through whichever position is active. Handle value = base + depth × handle position.

**0. CLEAN SIGNAL** · SAMPLE  
handle none · shake none · LFO none

**1. PRESSURE DROP** · SAMPLE → HIGHPASS (cutoff 0.04) → EQUALISER (CUTOFF 0.2, Q 0.4, GAIN 0.3) → DIST (amount 10.0, mix 0.25, lowpass-cutoff 0.6, highpass-cutoff 0.08) → LOWPASS (cutoff 0.85)  
handle `{"row": 3, "param": "mix", "depth": 0.55}` · shake `{"row": 3, "param": "amount", "depth": 25.0}` · LFO `{"row": 4, "param": "cutoff", "depth": 0.08, "shape": "sine", "speed": 2.17, "phase": 0}`

**2. STEEL ROTOR** · SAMPLE → HIGHPASS (cutoff 0.15) → RING (frequency 330.0, mix 0.12) → EQUALISER (CUTOFF 0.62, Q 0.75, GAIN 0.3) → DELAY (time 0.116, echo 0.30, wet-level 0.2, dry-level 1.0, cross-feed 0.15, lowpass-cutoff 0.75, highpass-cutoff 0.35, balance 0.5) → LOWPASS (cutoff 0.9)  
handle `{"row": 2, "param": "mix", "depth": 0.5}` · shake `{"row": 4, "param": "echo", "depth": 0.4}` · LFO `{"row": 3, "param": "CUTOFF", "depth": 0.15, "shape": "sine", "speed": 4.33, "phase": 0}`

**3. TUNNEL FEEDBACK** · SAMPLE → HIGHPASS (cutoff 0.08) → LOWPASS (cutoff 0.6) → DELAY (time 0.347, echo 0.47, wet-level 0.3, dry-level 1.0, cross-feed 0.15, lowpass-cutoff 0.25, highpass-cutoff 0.3, balance 0.5) → REVERB (time 0.9, wet-level 0.22, dry-level 1.0, spring-mix 0.0, highpass-cutoff 0.3)  
handle `{"row": 3, "param": "wet-level", "depth": 0.55}` · shake `{"row": 3, "param": "echo", "depth": 0.22}` · LFO `{"row": 3, "param": "lowpass-cutoff", "depth": 0.1, "shape": "sine", "speed": 0.1, "phase": 0}`

Each effect is also in [`presets/`](presets/) as its own JSON, and in the hub's [ND FX Maker](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/build.html).

## The four samples

White button picks a sample, grey plays it. All original: synthesized from scratch, except Neon Euphoria's candy chop, which is Nola Drift's own vocal recording. Sample 1 is the clean reference sound that goes with position 0.

| Sample | Name | Mode | Made for | Description |
|---|---|---|---|---|
| 1.wav | **concrete loop** | start/stop loop | position 0 · CLEAN SIGNAL | Clean reference: 2-bar 130 BPM warehouse groove, four-to-the-floor kick, off-beat open hats, 16th closed hats and a dry clap. Seamless loop. |
| 2.wav | **rumble loop** | start/stop loop | position 1 · PRESSURE DROP | 2-bar 130 BPM rolling rumble: a distorted kick feeding a dark sub tail and an off-beat bass pulse. Seamless loop. |
| 3.wav | **steel perc** | start/stop loop | position 2 · STEEL ROTOR | 2-bar 130 BPM metallic percussion: FM clangs, ticking 16ths and a rim pattern, like a machine shop in time. Seamless loop. |
| 4.wav | **tunnel stab** | one-shot | position 3 · TUNNEL FEEDBACK | Dark minor dub-chord stab with a short filtered tail, made to be echoed. |

## Quick reference

| Effect | Clean vocals | Chants & calls | Hooks | Builds & drops | Breakdowns | Sample play |
|---|---|---|---|---|---|---|
| **CLEAN SIGNAL** | ★★ | ★ | ★ | · | ★ | ★★ |
| **PRESSURE DROP** | · | ★★ | ★ | ★★ | · | ★★ |
| **STEEL ROTOR** | · | ★★ | ★ | ★ | ★★ | ★★ |
| **TUNNEL FEEDBACK** | · | ★ | ★ | ★ | ★★ | ★★ |

★★ best fit · ★ works well · · not what it's for

## Installation

1. Update the mic to the latest firmware from teenage.engineering/downloads (reloading a config by ejecting needs 1.0.5 or newer).
2. Remove the lower lid, connect USB-C to your computer and push the handle to power on. A drive called **fx-mic disk** appears.
3. **Back up** every file already on the drive into a folder on your computer. That backup is how you get your original setup back.
4. Find the pack's **five files**, `config.json` and `1.wav`–`4.wav` (in the single-pack zip they sit directly in the pack folder; in this repo and the complete zip they're in the pack's `fx-mic-disk` folder) and copy them to the **root** of the drive, replacing what's there. Copy the files, not the folder.
5. On a Mac, run `dot_clean "/Volumes/fx-mic disk"` to remove hidden `._` files.
6. Eject. The mic restarts with the pack loaded.

One pack lives on the mic at a time. If it won't start, hold **white + grey** while it powers on and replace `config.json`. To restore, copy your backup back and eject.

**Phone or tablet?** iPhone, iPad and Android can't write to the mic over USB from a browser. Download the zip, open it in the Files app (it unzips on tap), and copy the five files from a computer, or follow the mobile path in the hub's [installation assistant](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/#assistant).

## Performance suggestions

- Every effect rests close to a usable voice. Leave it on and push only when you need the move.
- Shake is punctuation: one flick on the word or beat you want to hit.
- Set the output volume under the lid with the handle **fully pushed**, so the loudest setting never clips your interface or PA.
- Keep position 0 (CLEAN SIGNAL) for words that matter and switch in for chants, hooks, builds and breakdowns.
- Delays and LFOs run freely at 130 BPM: the EP-2350 has no tempo sync.

## Known limitations

- **Not yet tested on a physical EP-2350.** Every file passes static validation against the official guide (`tools/validate.py`), but the exact sound on hardware is unconfirmed.
- The guide doesn't give units for delay `time` or LFO `speed`. They're read as seconds and cycles per second.
- **No tempo sync.** The EP-2350 has none. Concrete Pulse's delays and LFOs are set for 130 BPM, Neon Euphoria's for 140 BPM, and they run freely. Each effect's note gives the formula to retune.
- No compressor, sidechain, gate, shimmer reverb or noise generator exists on the mic. Effects that suggest them (HANDS UP's pump, STARLIGHT LIFT's shimmer) are marked *closest achievable interpretation* and say how they work instead.

## Licence

Sounds, presets and docs: CC BY 4.0, free for any music including commercial releases; credit "Nola Drift". See [LICENSE](../LICENSE).

Guide with playable sounds: https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/techno.html
