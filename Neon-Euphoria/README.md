# NEON EUPHORIA

### Eurodance Techno — The Golden Rave

**Hands up. Hearts open. Never stop dancing.** · part of the **TECHNO COLLECTION**, an independent community project by **Nola Drift** for the teenage engineering EP-2350 FX MIC.

> Unofficial fan project. Not made, endorsed or supported by teenage engineering.

## The collection

From the relentless pressure of underground warehouse techno to the euphoric glow of 90s European rave culture. Two original performance collections built for the EP-2350 FX-Mic.

This is pack 2 of 2. The other one is [CONCRETE PULSE](../Concrete-Pulse/README.md).

## This pack

90s Eurodance and golden-rave energy: a clean reference position, a bright octave shimmer that lifts into a huge hall, a vocal that pumps on every beat with echoes on the handle, and a candy-coloured harmony voice that slides from a fifth up to an octave while ping-pong echoes sparkle around it.

*Bright, uplifting, colourful and euphoric. The sunrise after the rave.* Tuned for **140 BPM** (eurodance · 90s rave · trance pop).

## The four positions

The orange button steps through the mic's own built-in **no-effect** position and then **positions 0 → 1 → 2 → 3** from `config.json`. **Position 0 is CLEAN SIGNAL**: a chain that holds only the `SAMPLE` block, with no handle, shake or LFO, so your voice passes completely untouched while the pack's samples still play. Positions 1–3 are the three effects.

| Position | Effect | What it is | Handle | Shake | LFO |
|---|---|---|---|---|---|
| **0** | **CLEAN SIGNAL** | A completely clean, unaffected performance position: your real voice, with the rave piano and the rest of the pack's samples ready to play. | Does nothing, on purpose. The position stays clean however you move. | Does nothing, on purpose. | None. |
| **1** | **STARLIGHT LIFT** | Bright, spacious, uplifting: the chorus lift of a 90s rave anthem. | Lifts into the hall: reverb wet level rises. | Stretch: reverb time jumps from 0.63 to 0.74 for a long tail. | Slow sine (one cycle every 4 s), ±0.12 on the air band: shimmer. |
| **2** | **HANDS UP** | Energetic rhythmic pumping, movement and vocal excitement. | Brings in the bounce: 8th-note echo wet level rises. | Fire up: drive mix jumps from 0.10 to 0.50 for a shouted moment. | Sawtooth at 2.33 Hz (one cycle per beat at 140 BPM), ±0.35 on the body band: the pump. |
| **3** | **CANDY RAVE** | Playful pitch character, colourful echoes and sparkling space. | Bends the harmony: from a fifth up (1.5) to an octave up (2.0). | Echo pile-up: feedback jumps from 0.33 to 0.59. | Random steps at 4.67 Hz (8th notes at 140 BPM), ±0.20 on the echoes' tone: sparkle. |

## The effects

### 0 · CLEAN SIGNAL

Exactly what goes into the microphone. No colour, no movement.

- **When to use it:** Verses, talk-overs, level checks, A/B against the effects.
- **Works on:** Anything. Start the rave piano here as a clean reference.
- **Perform:** Sing the verse clean over the rave piano, then step into Starlight Lift for the chorus.
- **Handle:** 0% Clean. · 50% Clean. · 100% Clean.
- **Status:** Achievable. The mic also has its own built-in no-effect position before position 0. CLEAN SIGNAL is the clean position that can still play this pack's samples.

### 1 · STARLIGHT LIFT

At rest: a bright, airy voice with a soft octave-up shimmer, quarter-note echoes and a wide hall, the air band slowly glittering. Pushing in lifts the voice into the hall. A shake stretches the reverb tail.

- **When to use it:** Choruses, build-ups, the emotional lift before the drop.
- **Works on:** Sung hooks, long vowels, "oh" and "yeah" calls, and the starlight swell.
- **Perform:** Sing the hook at rest, push in on the last held note. A shake on the final word leaves a long glowing tail.
- **Handle:** 0% Wet 0.30: bright and present. · 50% Wet 0.55: the chorus opens up. · 100% Wet 0.80: floating in the hall.
- **Status:** Closest achievable interpretation. The EP-2350 has no shimmer reverb, so the shimmer is a quiet HARMONY octave before the hall: closest achievable interpretation. How loud the octave sits depends on how the firmware treats `dry-level`. The echoes are quarter notes at 140 BPM; for other tempos set `time` to 60 ÷ BPM.

### 2 · HANDS UP

At rest: a bright, forward voice whose body ducks and swells on every beat like a sidechained rave chord, with a touch of excited drive. Pushing in brings bouncing 8th-note echoes. A shake fires up the drive for a shouted moment.

- **When to use it:** Crowd calls, rap verses, the energy before a drop.
- **Works on:** Shouts, chants, rap-style Eurodance verses, and the pump bass loop.
- **Perform:** Call-and-response with the crowd: shout "hands up" at rest, push in for the echo, shake on the last word.
- **Handle:** 0% Wet 0.18: a pumping voice with a hint of echo. · 50% Wet 0.41: echoes bounce between words. · 100% Wet 0.63: the voice bounces with the beat.
- **Status:** Closest achievable interpretation. There is no compressor or sidechain on the mic, so the pump is an LFO on an EQ band: closest achievable interpretation. It runs freely at 140 BPM, so set `speed` to BPM ÷ 60 for other tempos and expect it to drift against the track over long phrases.

### 3 · CANDY RAVE

At rest: your voice plus a bright harmony a fifth above, bouncing in dotted-8th ping-pong echoes whose tone flickers. Pushing in bends the harmony up to a full octave, through cartoonish in-between pitches. A shake piles up the echoes.

- **When to use it:** Hooks, playful ad-libs, breakdown sparkle.
- **Works on:** Short sung phrases, "oh-oh" hooks, whistles, and the candy chop.
- **Perform:** Sing short phrases and bend the harmony on the last syllable. Leave the handle at rest or fully in when you need it in tune.
- **Handle:** 0% Pitch 1.5: a bright fifth above your voice. · 50% Pitch 1.75: a playful, off-kilter interval. · 100% Pitch 2.0: an octave up, pure candy.
- **Status:** Achievable. Free-running: 0.322 s is a dotted 8th at 140 BPM; for other tempos set `time` to 45 ÷ BPM.

## Technical parameters

Every chain starts with `SAMPLE` (row 0, the trigger row), so the pack's sounds play through whichever position is active. Handle value = base + depth × handle position.

**0. CLEAN SIGNAL** · SAMPLE  
handle none · shake none · LFO none

**1. STARLIGHT LIFT** · SAMPLE → HIGHPASS (cutoff 0.12) → EQUALISER (CUTOFF 0.85, Q 0.3, GAIN 0.3) → HARMONY (dry-level 0.8, pitch 2.0) → DELAY (time 0.429, echo 0.35, wet-level 0.15, dry-level 1.0, cross-feed 0.45, lowpass-cutoff 0.7, highpass-cutoff 0.4, balance 0.5) → REVERB (time 0.75, wet-level 0.3, dry-level 1.0, spring-mix 0.0, highpass-cutoff 0.45)  
handle `{"row": 5, "param": "wet-level", "depth": 0.5}` · shake `{"row": 5, "param": "time", "depth": 0.15}` · LFO `{"row": 2, "param": "GAIN", "depth": 0.12, "shape": "sine", "speed": 0.25, "phase": 0}`

**2. HANDS UP** · SAMPLE → HIGHPASS (cutoff 0.1) → EQUALISER (CUTOFF 0.35, Q 0.25, GAIN 0.0) → EQUALISER (CUTOFF 0.7, Q 0.4, GAIN 0.25) → DIST (amount 4.0, mix 0.1, lowpass-cutoff 0.8, highpass-cutoff 0.2) → DELAY (time 0.214, echo 0.3, wet-level 0.18, dry-level 1.0, cross-feed 0.4, lowpass-cutoff 0.6, highpass-cutoff 0.35, balance 0.5)  
handle `{"row": 5, "param": "wet-level", "depth": 0.45}` · shake `{"row": 4, "param": "mix", "depth": 0.4}` · LFO `{"row": 2, "param": "GAIN", "depth": 0.35, "shape": "sawtooth", "speed": 2.33, "phase": 0}`

**3. CANDY RAVE** · SAMPLE → HIGHPASS (cutoff 0.12) → HARMONY (dry-level 0.7, pitch 1.5) → DELAY (time 0.322, echo 0.36, wet-level 0.3, dry-level 1.0, cross-feed 0.15, lowpass-cutoff 0.7, highpass-cutoff 0.3, balance 0.5) → REVERB (time 0.55, wet-level 0.18, dry-level 1.0, spring-mix 0.0, highpass-cutoff 0.4)  
handle `{"row": 2, "param": "pitch", "depth": 0.5}` · shake `{"row": 3, "param": "echo", "depth": 0.35}` · LFO `{"row": 3, "param": "lowpass-cutoff", "depth": 0.2, "shape": "random", "speed": 4.67, "phase": 0}`

Each effect is also in [`presets/`](presets/) as its own JSON, and in the hub's [ND FX Maker](https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/build.html).

## The four samples

White button picks a sample, grey plays it. All original: synthesized from scratch, except Neon Euphoria's candy chop, which is Nola Drift's own vocal recording. Sample 1 is the clean reference sound that goes with position 0.

| Sample | Name | Mode | Made for | Description |
|---|---|---|---|---|
| 1.wav | **rave piano** | start/stop loop | position 0 · CLEAN SIGNAL | Clean reference: 2-bar 140 BPM rave piano riff, bright stacked chords moving A minor, F major, G major. Seamless loop. |
| 2.wav | **starlight swell** | one-shot | position 1 · STARLIGHT LIFT | Detuned supersaw chord swelling up over two bars, with a rising filter: the lift before the chorus. |
| 3.wav | **pump bass** | start/stop loop | position 2 · HANDS UP | 2-bar 140 BPM Eurodance groove: kick, off-beat bass and a pumping chord that ducks on every kick. Seamless loop. |
| 4.wav | **candy chop** | one-shot | position 3 · CANDY RAVE | Nola Drift's own vocal recording: four short, bright sung hits in a row, made to be harmonized and echoed. |

## Quick reference

| Effect | Clean vocals | Chants & calls | Hooks | Builds & drops | Breakdowns | Sample play |
|---|---|---|---|---|---|---|
| **CLEAN SIGNAL** | ★★ | ★ | ★ | · | ★ | ★★ |
| **STARLIGHT LIFT** | ★ | · | ★★ | ★★ | ★★ | ★ |
| **HANDS UP** | ★ | ★★ | ★ | ★★ | · | ★★ |
| **CANDY RAVE** | · | ★ | ★★ | ★ | ★★ | ★★ |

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
- Delays and LFOs run freely at 140 BPM: the EP-2350 has no tempo sync.

## Known limitations

- **Not yet tested on a physical EP-2350.** Every file passes static validation against the official guide (`tools/validate.py`), but the exact sound on hardware is unconfirmed.
- The guide doesn't give units for delay `time` or LFO `speed`. They're read as seconds and cycles per second.
- **No tempo sync.** The EP-2350 has none. Concrete Pulse's delays and LFOs are set for 130 BPM, Neon Euphoria's for 140 BPM, and they run freely. Each effect's note gives the formula to retune.
- No compressor, sidechain, gate, shimmer reverb or noise generator exists on the mic. Effects that suggest them (HANDS UP's pump, STARLIGHT LIFT's shimmer) are marked *closest achievable interpretation* and say how they work instead.
- STARLIGHT LIFT: The EP-2350 has no shimmer reverb, so the shimmer is a quiet HARMONY octave before the hall: closest achievable interpretation. How loud the octave sits depends on how the firmware treats `dry-level`. The echoes are quarter notes at 140 BPM; for other tempos set `time` to 60 ÷ BPM.
- HANDS UP: There is no compressor or sidechain on the mic, so the pump is an LFO on an EQ band: closest achievable interpretation. It runs freely at 140 BPM, so set `speed` to BPM ÷ 60 for other tempos and expect it to drift against the track over long phrases.

## Licence

Sounds, presets and docs: CC BY 4.0, free for any music including commercial releases; credit "Nola Drift". See [LICENSE](../LICENSE).

Guide with playable sounds: https://sammibabe666.github.io/unofficial-TE-FX-mic-hub/techno.html
