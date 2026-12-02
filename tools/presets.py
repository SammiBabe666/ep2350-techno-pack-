"""
EP-2350 TECHNO COLLECTION — single source of truth.

Two packs, four presets each. tools/build.py turns this file into the
config.json files, the zips, the pack READMEs and the FX reference.

Hardware facts this file is built around (teenage.engineering/guides/ep-2350):
  * A config holds four presets, pos 0-3. The orange button steps through the
    mic's own built-in "no effect" position and then pos 0, 1, 2, 3.
  * In this collection POSITION 0 is CLEAN SIGNAL: a chain holding only the
    SAMPLE block, with no handle, shake or LFO. The live mic passes untouched
    and the four samples still play. Positions 1-3 are the three effects.
    (The built-in no-effect position stays where it always is, untouched.)
  * One "handle", one "shake", one "lfo" block per preset.
  * DELAY, REVERB, HARMONY and SSB may appear once per chain.
  * There is no compressor, sidechain, gate, bit-crusher, noise generator or
    tempo sync. "Pumping" in Hands Up is an LFO on an EQ band; delays and LFOs
    are free-running and tuned to a stated tempo.

Conventions shared with the rest of the Nola Drift FX-MIC hub:
  * SAMPLE is row 0 of every chain and `trigger` points at it, so the four
    samples always run through the active effect.
  * No BUS routing: every preset also loads in the hub's ND FX Maker.
  * Modulation is checked worst-case: LFOs bipolar (base ± depth), and
    handle + shake + LFO depths summed where they touch the same parameter.
    Every reachable value stays inside its documented range, and delay
    feedback never passes 0.85.
  * Delay `time` is read as seconds and LFO `speed` as cycles per second
    (the guide doesn't give units). Concrete Pulse is tuned for 130 BPM,
    Neon Euphoria for 140 BPM.
"""

CP_BPM = 130
CP_BEAT = round(60 / CP_BPM, 3)            # 0.462 s
CP_DOT8 = round(CP_BEAT * 0.75, 3)         # 0.346 s
CP_16TH = round(CP_BEAT / 4, 3)            # 0.115 s
CP_4TH_HZ = round(CP_BPM / 60, 2)          # 2.17 Hz: one cycle per beat
CP_8TH_HZ = round(CP_BPM / 60 * 2, 2)      # 4.33 Hz: one cycle per 8th note

NE_BPM = 140
NE_BEAT = round(60 / NE_BPM, 3)            # 0.429 s
NE_8TH = round(NE_BEAT / 2, 3)             # 0.214 s
NE_DOT8 = round(NE_BEAT * 0.75, 3)         # 0.321 s
NE_4TH_HZ = round(NE_BPM / 60, 2)          # 2.33 Hz: one cycle per beat
NE_8TH_HZ = round(NE_BPM / 60 * 2, 2)      # 4.67 Hz: one cycle per 8th note

COLLECTION = {
    "title": "TECHNO COLLECTION",
    "tagline": "TWO WORLDS OF ELECTRONIC MOVEMENT. ONE MICROPHONE.",
    "description": "From the relentless pressure of underground warehouse techno to the "
                   "euphoric glow of 90s European rave culture. Two original performance "
                   "collections built for the EP-2350 FX-Mic.",
}

PACKS = {
    "concrete": {
        "title": "CONCRETE PULSE",
        "folder": "Concrete-Pulse",
        "slug": "concrete-pulse",
        "zip": "EP2350-Techno-Concrete-Pulse",
        "tagline": "FEEL THE PRESSURE. BECOME THE MACHINE.",
        "subtitle": "Underground Techno — Mechanical Pressure",
        "genre": "underground techno · warehouse · industrial club",
        "bpm": CP_BPM,
        "identity": "Dark, hypnotic, physical and mechanical. The machine beneath the city.",
        "description": "Warehouse techno for the voice: a clean reference position, a heavy "
                       "low-end pressure drive, a metallic ring-modulated rotor that ticks in "
                       "8th notes, and a dark dotted-8th tunnel of filtered feedback. Every "
                       "effect rests close to a usable voice and turns into the machine as "
                       "you push.",
    },
    "neon": {
        "title": "NEON EUPHORIA",
        "folder": "Neon-Euphoria",
        "slug": "neon-euphoria",
        "zip": "EP2350-Techno-Neon-Euphoria",
        "tagline": "HANDS UP. HEARTS OPEN. NEVER STOP DANCING.",
        "subtitle": "Eurodance Techno — The Golden Rave",
        "genre": "eurodance · 90s rave · trance pop",
        "bpm": NE_BPM,
        "identity": "Bright, uplifting, colourful and euphoric. The sunrise after the rave.",
        "description": "90s Eurodance and golden-rave energy: a clean reference position, a "
                       "bright octave shimmer that lifts into a huge hall, a vocal that pumps "
                       "on every beat with echoes on the handle, and a candy-coloured "
                       "harmony voice that slides from a fifth up to an octave while "
                       "ping-pong echoes sparkle around it.",
    },
}

ACHIEVABLE = "Achievable"
CLOSEST = "Closest achievable interpretation"

CLEAN_COMMON = {
    "status": ACHIEVABLE,
    "chain": [{"effect": "SAMPLE"}],
    "handle": None, "shake": None, "lfo": None,
    "trigger": {"row": 0},
    "processing": "SAMPLE only. No filters, no modulation: the live mic passes untouched "
                  "and the pack's samples play through dry.",
    "handle_text": "Does nothing, on purpose. The position stays clean however you move.",
    "handle_min": "Clean.", "handle_mid": "Clean.", "handle_max": "Clean.",
    "curve": "No handle mapping.",
    "shake_text": "Does nothing, on purpose.",
    "lfo_text": "None.",
    "limits": "The mic also has its own built-in no-effect position before position 0. "
              "CLEAN SIGNAL is the clean position that can still play this pack's samples.",
}

PRESETS = [
    # ============================ CONCRETE PULSE =============================
    dict(CLEAN_COMMON, **{
        "pack": "concrete", "pos": 0, "name": "CLEAN SIGNAL",
        "comment": "Completely clean. The voice passes untouched; samples play dry.",
        "purpose": "A completely clean, unaffected performance position: your real voice, "
                   "with the pack's samples still on the white and grey buttons.",
        "sonic": "Exactly what goes into the microphone. No colour, no movement.",
        "live": "Talk to the floor between drops, then step into Pressure Drop. Use it to "
                "check your level before a set.",
        "sources": "Anything. Start the concrete loop here as a clean reference beat.",
        "application": "Announcements, clean verses, level checks, A/B against the effects.",
    }),
    {
        "pack": "concrete", "pos": 1, "name": "PRESSURE DROP",
        "comment": "Heavy low end and controlled saturation with a beat-rate filter pulse. "
                   "Handle drives the saturation, shake slams it.",
        "status": ACHIEVABLE,
        "purpose": "Make the voice heavy and physical: low end forward, controlled "
                   "saturation, and a pulse that moves on the beat.",
        "sonic": "At rest: a chesty, warm voice with a little grit and a top end that "
                 "breathes once per beat at 130 BPM. Pushing in drives the saturation until "
                 "it's a distorted transmission over the kick. A shake slams the drive for "
                 "a moment.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.04},
            {"effect": "EQUALISER", "CUTOFF": 0.2, "Q": 0.4, "GAIN": 0.3},
            {"effect": "DIST", "amount": 10.0, "mix": 0.25, "lowpass-cutoff": 0.6,
             "highpass-cutoff": 0.08},
            {"effect": "LOWPASS", "cutoff": 0.85},
        ],
        "handle": {"row": 3, "param": "mix", "depth": 0.55},
        "shake": {"row": 3, "param": "amount", "depth": 25.0},
        "lfo": {"row": 4, "param": "cutoff", "depth": 0.08, "shape": "sine",
                "speed": CP_4TH_HZ, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS (rumble) → low EQ boost → DIST, mix on the handle "
                      "→ LOWPASS pulsing once per beat.",
        "handle_text": "Drives the saturation: distortion mix rises.",
        "handle_min": "Mix 0.25: warm, heavy, still clear.",
        "handle_mid": "Mix 0.53: gritty, pushed, in your face.",
        "handle_max": "Mix 0.80: a distorted transmission.",
        "curve": "Linear. The LFO keeps the low-pass between 0.77 and 0.93.",
        "shake_text": "Slam: distortion amount jumps from 10 to 35 for a moment.",
        "lfo_text": f"Sine at {CP_4TH_HZ} Hz (one cycle per beat at 130 BPM), ±0.08 on the "
                    "low-pass: the top end breathes with the kick.",
        "live": "Rest on it for a chant over the groove, push on the last bar before the "
                "drop, shake on the downbeat.",
        "sources": "Shouted or spoken phrases, low chants, beatbox kicks, and the rumble "
                   "loop.",
        "application": "Peak-time chants, drops, low spoken phrases over the kick.",
        "limits": "The beat pulse is free-running at 130 BPM: the mic has no tempo sync. "
                  "For another tempo set the LFO `speed` to BPM ÷ 60.",
    },
    {
        "pack": "concrete", "pos": 2, "name": "STEEL ROTOR",
        "comment": "Metallic ring modulation, a resonant band that rotates in 8th notes and "
                   "short 16th echoes. Handle adds steel, shake makes it rattle.",
        "status": ACHIEVABLE,
        "purpose": "Turn the voice into a machine part: metallic resonance and rhythmic "
                   "mechanical movement.",
        "sonic": "At rest: a voice with a faint metallic edge, a resonant band sweeping up "
                 "and down twice per beat and a quick 16th-note ricochet. Pushing in adds "
                 "ring modulation until it's a robotic steel voice. A shake rattles the "
                 "16th echoes.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.15},
            {"effect": "RING", "frequency": 330.0, "mix": 0.12},
            {"effect": "EQUALISER", "CUTOFF": 0.62, "Q": 0.75, "GAIN": 0.3},
            {"effect": "DELAY", "time": CP_16TH, "echo": 0.35, "wet-level": 0.2,
             "dry-level": 1.0, "cross-feed": 0.3, "lowpass-cutoff": 0.75,
             "highpass-cutoff": 0.35, "balance": 0.5},
            {"effect": "LOWPASS", "cutoff": 0.9},
        ],
        "handle": {"row": 2, "param": "mix", "depth": 0.5},
        "shake": {"row": 4, "param": "echo", "depth": 0.4},
        "lfo": {"row": 3, "param": "CUTOFF", "depth": 0.15, "shape": "sine",
                "speed": CP_8TH_HZ, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → RING at 330 Hz, mix on the handle → resonant EQ "
                      "band rotating in 8ths → 16th-note DELAY → LOWPASS.",
        "handle_text": "Adds steel: ring-modulator mix rises.",
        "handle_min": "Ring 0.12: a voice with a metallic edge.",
        "handle_mid": "Ring 0.37: half voice, half machine.",
        "handle_max": "Ring 0.62: a robotic steel voice.",
        "curve": "Linear. The resonant band moves between 0.47 and 0.77.",
        "shake_text": "Rattle: the 16th echoes' feedback jumps from 0.35 to 0.75.",
        "lfo_text": f"Sine at {CP_8TH_HZ} Hz (one cycle per 8th note at 130 BPM), ±0.15 on "
                    "the resonant band: the rotor.",
        "live": "Repeat one short word in time with the hats and let the rotor move it. "
                "Push in for the robot voice, shake on the off-beat.",
        "sources": "Short words, counts, mouth clicks and percussion, and the steel "
                   "percussion loop.",
        "application": "Rhythmic chants, robotic hooks, breakdown textures.",
        "limits": f"Free-running: {CP_16TH} s echoes and {CP_8TH_HZ} Hz rotation are 130 BPM "
                  "values. For other tempos set `time` to 15 ÷ BPM and `speed` to BPM ÷ 30.",
    },
    {
        "pack": "concrete", "pos": 3, "name": "TUNNEL FEEDBACK",
        "comment": "Dark dotted-8th echoes, filtered feedback and warehouse reverb. Handle "
                   "floods the tunnel, shake builds feedback.",
        "status": ACHIEVABLE,
        "purpose": "Dark spatial echoes, filtered feedback and the size of an empty "
                   "warehouse.",
        "sonic": "At rest: a darkened voice with dotted-8th echoes trailing into a concrete "
                 "room, the repeats slowly opening and closing. Pushing in floods the "
                 "tunnel until the echoes are as loud as the voice. A shake swells the "
                 "feedback, which then dies away.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.08},
            {"effect": "LOWPASS", "cutoff": 0.6},
            {"effect": "DELAY", "time": CP_DOT8, "echo": 0.6, "wet-level": 0.3,
             "dry-level": 1.0, "cross-feed": 0.6, "lowpass-cutoff": 0.25,
             "highpass-cutoff": 0.3, "balance": 0.5},
            {"effect": "REVERB", "time": 0.9, "wet-level": 0.22, "dry-level": 1.0,
             "spring-mix": 0.0, "highpass-cutoff": 0.3},
        ],
        "handle": {"row": 3, "param": "wet-level", "depth": 0.55},
        "shake": {"row": 3, "param": "echo", "depth": 0.22},
        "lfo": {"row": 3, "param": "lowpass-cutoff", "depth": 0.1, "shape": "sine",
                "speed": 0.1, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → LOWPASS (dark) → dotted-8th DELAY, cross-fed, "
                      "wet on the handle → long REVERB.",
        "handle_text": "Floods the tunnel: delay wet level rises.",
        "handle_min": "Wet 0.30: echoes trail behind the voice.",
        "handle_mid": "Wet 0.58: the voice sits inside the tunnel.",
        "handle_max": "Wet 0.85: echoes as loud as the voice.",
        "curve": "Linear. Feedback rests at 0.60 and peaks at 0.82, so it always decays.",
        "shake_text": "Feedback swell: echo jumps from 0.60 to 0.82 and the repeats build "
                      "before fading.",
        "lfo_text": "Very slow sine (one cycle every 10 s), ±0.10 on the repeats' "
                    "low-pass: the tunnel opens and closes.",
        "live": "One word on the last beat of a phrase, then pull back and let the tunnel "
                "answer. For a breakdown, push in and shake.",
        "sources": "Single words, breaths, long notes, and the tunnel stab.",
        "application": "Breakdowns, intros, outros, dub-techno answers.",
        "limits": f"Not tempo-synced: {CP_DOT8} s is a dotted 8th at 130 BPM. For other "
                  "tempos set `time` to 45 ÷ BPM.",
    },
    # ============================= NEON EUPHORIA ==============================
    dict(CLEAN_COMMON, **{
        "pack": "neon", "pos": 0, "name": "CLEAN SIGNAL",
        "comment": "Completely clean. The voice passes untouched; samples play dry.",
        "purpose": "A completely clean, unaffected performance position: your real voice, "
                   "with the rave piano and the rest of the pack's samples ready to play.",
        "sonic": "Exactly what goes into the microphone. No colour, no movement.",
        "live": "Sing the verse clean over the rave piano, then step into Starlight Lift "
                "for the chorus.",
        "sources": "Anything. Start the rave piano here as a clean reference.",
        "application": "Verses, talk-overs, level checks, A/B against the effects.",
        # its chain is the same as Concrete Pulse's on purpose; the comment differs
    }),
    {
        "pack": "neon", "pos": 1, "name": "STARLIGHT LIFT",
        "comment": "Bright air, a quiet octave-up shimmer and a big hall. Handle lifts "
                   "into the reverb, shake stretches it.",
        "status": CLOSEST,
        "purpose": "Bright, spacious, uplifting: the chorus lift of a 90s rave anthem.",
        "sonic": "At rest: a bright, airy voice with a soft octave-up shimmer, quarter-note "
                 "echoes and a wide hall, the air band slowly glittering. Pushing in lifts "
                 "the voice into the hall. A shake stretches the reverb tail.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.12},
            {"effect": "EQUALISER", "CUTOFF": 0.85, "Q": 0.3, "GAIN": 0.3},
            {"effect": "HARMONY", "dry-level": 0.8, "pitch": 2.0},
            {"effect": "DELAY", "time": NE_BEAT, "echo": 0.35, "wet-level": 0.15,
             "dry-level": 1.0, "cross-feed": 0.5, "lowpass-cutoff": 0.7,
             "highpass-cutoff": 0.4, "balance": 0.5},
            {"effect": "REVERB", "time": 0.8, "wet-level": 0.3, "dry-level": 1.0,
             "spring-mix": 0.0, "highpass-cutoff": 0.45},
        ],
        "handle": {"row": 5, "param": "wet-level", "depth": 0.5},
        "shake": {"row": 5, "param": "time", "depth": 0.15},
        "lfo": {"row": 2, "param": "GAIN", "depth": 0.12, "shape": "sine",
                "speed": 0.25, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → air EQ (glittering) → HARMONY one octave up "
                      "→ quarter-note DELAY → REVERB hall, wet on the handle.",
        "handle_text": "Lifts into the hall: reverb wet level rises.",
        "handle_min": "Wet 0.30: bright and present.",
        "handle_mid": "Wet 0.55: the chorus opens up.",
        "handle_max": "Wet 0.80: floating in the hall.",
        "curve": "Linear. The air boost moves between +0.18 and +0.42.",
        "shake_text": "Stretch: reverb time jumps from 0.80 to 0.95 for a long tail.",
        "lfo_text": "Slow sine (one cycle every 4 s), ±0.12 on the air band: shimmer.",
        "live": "Sing the hook at rest, push in on the last held note. A shake on the "
                "final word leaves a long glowing tail.",
        "sources": "Sung hooks, long vowels, \"oh\" and \"yeah\" calls, and the starlight "
                   "swell.",
        "application": "Choruses, build-ups, the emotional lift before the drop.",
        "limits": "The EP-2350 has no shimmer reverb, so the shimmer is a quiet HARMONY "
                  "octave before the hall: closest achievable interpretation. How loud the "
                  "octave sits depends on how the firmware treats `dry-level`. The echoes "
                  "are quarter notes at 140 BPM; for other tempos set `time` to 60 ÷ BPM.",
    },
    {
        "pack": "neon", "pos": 2, "name": "HANDS UP",
        "comment": "A body that pumps on every beat, presence and a little excitement. "
                   "Handle brings in 8th echoes, shake fires up the drive.",
        "status": CLOSEST,
        "purpose": "Energetic rhythmic pumping, movement and vocal excitement.",
        "sonic": "At rest: a bright, forward voice whose body ducks and swells on every "
                 "beat like a sidechained rave chord, with a touch of excited drive. Pushing "
                 "in brings bouncing 8th-note echoes. A shake fires up the drive for a "
                 "shouted moment.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.1},
            {"effect": "EQUALISER", "CUTOFF": 0.35, "Q": 0.25, "GAIN": 0.0},
            {"effect": "EQUALISER", "CUTOFF": 0.7, "Q": 0.4, "GAIN": 0.25},
            {"effect": "DIST", "amount": 4.0, "mix": 0.1, "lowpass-cutoff": 0.8,
             "highpass-cutoff": 0.2},
            {"effect": "DELAY", "time": NE_8TH, "echo": 0.3, "wet-level": 0.18,
             "dry-level": 1.0, "cross-feed": 0.4, "lowpass-cutoff": 0.6,
             "highpass-cutoff": 0.35, "balance": 0.5},
        ],
        "handle": {"row": 5, "param": "wet-level", "depth": 0.45},
        "shake": {"row": 4, "param": "mix", "depth": 0.4},
        "lfo": {"row": 2, "param": "GAIN", "depth": 0.35, "shape": "sawtooth",
                "speed": NE_4TH_HZ, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → body EQ band pumped by a beat-rate sawtooth → "
                      "presence EQ → light DIST → 8th-note DELAY, wet on the handle.",
        "handle_text": "Brings in the bounce: 8th-note echo wet level rises.",
        "handle_min": "Wet 0.18: a pumping voice with a hint of echo.",
        "handle_mid": "Wet 0.41: echoes bounce between words.",
        "handle_max": "Wet 0.63: the voice bounces with the beat.",
        "curve": "Linear. The pump swings the body band from −0.35 to +0.35 every beat.",
        "shake_text": "Fire up: drive mix jumps from 0.10 to 0.50 for a shouted moment.",
        "lfo_text": f"Sawtooth at {NE_4TH_HZ} Hz (one cycle per beat at 140 BPM), ±0.35 on "
                    "the body band: the pump.",
        "live": "Call-and-response with the crowd: shout \"hands up\" at rest, push in for "
                "the echo, shake on the last word.",
        "sources": "Shouts, chants, rap-style Eurodance verses, and the pump bass loop.",
        "application": "Crowd calls, rap verses, the energy before a drop.",
        "limits": "There is no compressor or sidechain on the mic, so the pump is an LFO on "
                  "an EQ band: closest achievable interpretation. It runs freely at 140 "
                  "BPM, so set `speed` to BPM ÷ 60 for other tempos and expect it to drift "
                  "against the track over long phrases.",
    },
    {
        "pack": "neon", "pos": 3, "name": "CANDY RAVE",
        "comment": "A harmony voice a fifth up that slides to an octave, sparkling ping-pong "
                   "echoes. Handle bends the harmony, shake builds the echoes.",
        "status": ACHIEVABLE,
        "purpose": "Playful pitch character, colourful echoes and sparkling space.",
        "sonic": "At rest: your voice plus a bright harmony a fifth above, bouncing in "
                 "dotted-8th ping-pong echoes whose tone flickers. Pushing in bends the "
                 "harmony up to a full octave, through cartoonish in-between pitches. A "
                 "shake piles up the echoes.",
        "chain": [
            {"effect": "SAMPLE"},
            {"effect": "HIGHPASS", "cutoff": 0.12},
            {"effect": "HARMONY", "dry-level": 0.7, "pitch": 1.5},
            {"effect": "DELAY", "time": NE_DOT8, "echo": 0.45, "wet-level": 0.3,
             "dry-level": 1.0, "cross-feed": 0.85, "lowpass-cutoff": 0.7,
             "highpass-cutoff": 0.3, "balance": 0.5},
            {"effect": "REVERB", "time": 0.55, "wet-level": 0.18, "dry-level": 1.0,
             "spring-mix": 0.0, "highpass-cutoff": 0.4},
        ],
        "handle": {"row": 2, "param": "pitch", "depth": 0.5},
        "shake": {"row": 3, "param": "echo", "depth": 0.35},
        "lfo": {"row": 3, "param": "lowpass-cutoff", "depth": 0.2, "shape": "random",
                "speed": NE_8TH_HZ, "phase": 0},
        "trigger": {"row": 0},
        "processing": "SAMPLE → HIGHPASS → HARMONY a fifth up, pitch on the handle → "
                      "dotted-8th ping-pong DELAY with flickering tone → small REVERB.",
        "handle_text": "Bends the harmony: from a fifth up (1.5) to an octave up (2.0).",
        "handle_min": "Pitch 1.5: a bright fifth above your voice.",
        "handle_mid": "Pitch 1.75: a playful, off-kilter interval.",
        "handle_max": "Pitch 2.0: an octave up, pure candy.",
        "curve": "Linear in pitch ratio, so the middle of the throw is between notes on "
                 "purpose. Rest at either end for an in-tune harmony.",
        "shake_text": "Echo pile-up: feedback jumps from 0.45 to 0.80.",
        "lfo_text": f"Random steps at {NE_8TH_HZ} Hz (8th notes at 140 BPM), ±0.20 on the "
                    "echoes' tone: sparkle.",
        "live": "Sing short phrases and bend the harmony on the last syllable. Leave the "
                "handle at rest or fully in when you need it in tune.",
        "sources": "Short sung phrases, \"oh-oh\" hooks, whistles, and the candy chop.",
        "application": "Hooks, playful ad-libs, breakdown sparkle.",
        "limits": f"Free-running: {NE_DOT8} s is a dotted 8th at 140 BPM; for other tempos "
                  "set `time` to 45 ÷ BPM.",
    },
]

# ---------------------------------------------------------------------------
# Samples (white button = select, grey button = play)
# Made by tools/generate_samples.py: seven synthesized, candy chop recorded by Nola Drift.
# ---------------------------------------------------------------------------

SAMPLES = {
    "concrete": [
        {"pos": 0, "name": "concrete-loop", "label": "concrete loop", "playmode": "startstop",
         "fx": "CLEAN SIGNAL",
         "desc": "Clean reference: 2-bar 130 BPM warehouse groove, four-to-the-floor kick, "
                 "off-beat open hats, 16th closed hats and a dry clap. Seamless loop."},
        {"pos": 1, "name": "rumble-loop", "label": "rumble loop", "playmode": "startstop",
         "fx": "PRESSURE DROP",
         "desc": "2-bar 130 BPM rolling rumble: a distorted kick feeding a dark sub tail "
                 "and an off-beat bass pulse. Seamless loop."},
        {"pos": 2, "name": "steel-perc", "label": "steel perc", "playmode": "startstop",
         "fx": "STEEL ROTOR",
         "desc": "2-bar 130 BPM metallic percussion: FM clangs, ticking 16ths and a "
                 "rim pattern, like a machine shop in time. Seamless loop."},
        {"pos": 3, "name": "tunnel-stab", "label": "tunnel stab", "playmode": "oneshot",
         "fx": "TUNNEL FEEDBACK",
         "desc": "Dark minor dub-chord stab with a short filtered tail, made to be echoed."},
    ],
    "neon": [
        {"pos": 0, "name": "rave-piano", "label": "rave piano", "playmode": "startstop",
         "fx": "CLEAN SIGNAL",
         "desc": "Clean reference: 2-bar 140 BPM rave piano riff, bright stacked chords "
                 "moving A minor, F major, G major. Seamless loop."},
        {"pos": 1, "name": "starlight-swell", "label": "starlight swell", "playmode": "oneshot",
         "fx": "STARLIGHT LIFT",
         "desc": "Detuned supersaw chord swelling up over two bars, with a rising filter: "
                 "the lift before the chorus."},
        {"pos": 2, "name": "pump-bass", "label": "pump bass", "playmode": "startstop",
         "fx": "HANDS UP",
         "desc": "2-bar 140 BPM Eurodance groove: kick, off-beat bass and a pumping chord "
                 "that ducks on every kick. Seamless loop."},
        {"pos": 3, "name": "candy-chop", "label": "candy chop", "playmode": "oneshot",
         "fx": "CANDY RAVE",
         "desc": "Nola Drift's own vocal recording: four short, bright sung hits in a "
                 "row, made to be harmonized and echoed."},
    ],
}
