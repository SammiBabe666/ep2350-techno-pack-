# Design Notes

> Two sides of the same dance floor. Concrete Pulse is the machine beneath the city. Neon Euphoria is the sunrise after the rave.

## The brief

Two original EP-2350 FX packs that contrast as hard as possible while sharing one layout: position 0 clean, three effects, four original samples, each sample written for one position.

## Position 0: CLEAN SIGNAL

The mic already has a built-in no-effect position before preset `pos 0`. This collection still makes `pos 0` a clean position on purpose: a chain with only `SAMPLE`, no handle, no shake, no LFO. That gives performers a clean voice **with** the pack's samples available, and a fixed reference to A/B the three effects against. Sample 1 in each pack is the matching clean reference sound (a dry warehouse groove, a dry rave piano riff).

## Concrete Pulse — mechanical pressure, 130 BPM

- **PRESSURE DROP** stacks a low EQ boost under `DIST`, with the distortion **mix** on the handle (not the amount), so the voice gets heavier without the level jumping. Shake slams the amount (10 → 35). A sine LFO on the final low-pass at one cycle per beat makes the top end breathe with the kick.
- **STEEL ROTOR** is the "machine part": `RING` at 330 Hz for metal, a resonant EQ band swept at 8th-note rate (the rotor), and a 16th-note delay. Handle adds ring mix; shake raises the 16th feedback for a rattle (max 0.75).
- **TUNNEL FEEDBACK** darkens the input, then feeds a cross-fed dotted-8th delay with a very dark repeat filter into a long reverb. Handle floods the delay (wet 0.30 → 0.85); shake swells feedback to 0.82, under the 0.85 safety ceiling, so it always decays.

## Neon Euphoria — the golden rave, 140 BPM

- **STARLIGHT LIFT**: the mic has no shimmer reverb, so a quiet `HARMONY` octave sits in front of a bright air EQ, quarter-note echoes and a long hall. A slow LFO glitters the air band. Handle lifts into the hall; shake stretches the tail.
- **HANDS UP**: the mic has no compressor or sidechain. The pump is a beat-rate **sawtooth LFO** on a broad low-mid EQ band (−0.35 ↔ +0.35), which reads as a body that ducks and swells with the kick. Presence EQ and light drive add excitement; handle brings in 8th-note echoes, shake fires the drive.
- **CANDY RAVE**: `HARMONY` a perfect fifth up (1.5) that the handle bends to an octave (2.0), through deliberately cartoonish in-between pitches. Dotted-8th ping-pong echoes (cross-feed 0.15) with a random-step LFO on their tone make the sparkle.

## Samples

Seven samples are synthesized in `tools/generate_samples.py` with a fixed seed: kicks from pitch-swept sines, hats from filtered noise, FM clangs, a comb-filter rumble tail, additive "rave piano" partials and 7-voice detuned saw stacks. The candy chop is a real voice: Nola Drift's own recording of four short sung hits, trimmed and converted by the same script. Chord progressions and patterns are generic genre building blocks written for this pack; nothing imitates a specific record or commercial preset.

## Limits we designed around

- No tempo sync: every time-based value is stated in BPM terms with a retune formula.
- `DELAY`, `REVERB`, `HARMONY` and `SSB` at most once per chain.
- Worst-case modulation is checked: handle + shake + LFO on the same parameter can never leave the documented range, and delay feedback never passes 0.85.
- Disk payload under the ≈1 MB limit with room to spare (see the root README).
