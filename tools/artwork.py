"""
Original artwork for the EP-2350 TECHNO COLLECTION, drawn as plain SVG.

Shared by tools/build.py (writes Artwork/*.svg and *.png) and tools/export_hub.py
(inlines it on the hub page). No teenage engineering marks, logos or product
renders are used, and nothing is traced from album covers or flyers: the
imagery is generic (a concrete tunnel, a rotor, a kick meter; a sunrise,
laser fans and sparkles).

    python3 tools/artwork.py      # writes Artwork/ (PNG needs rsvg-convert)
"""
import math
import os
import random
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONO = "ui-monospace,Menlo,Consolas,monospace"

CP = {"bg": "#0b0b0c", "panel": "#18181a", "concrete": "#8d8c87", "steel": "#c9ccd1",
      "red": "#e3261b", "line": "#2a2a2d"}
NE = {"bg": "#16063d", "pink": "#ff2fa8", "cyan": "#22e4ff", "yellow": "#ffe14d",
      "violet": "#8b5cff", "white": "#fff6fb"}


def concrete_pulse(cls="art", uid="cp"):
    rnd = random.Random(130)
    # concrete tunnel: nested frames shrinking toward a vanishing point
    tunnel = "".join(
        f'<rect x="{145 - s / 2:.1f}" y="{120 - s / 2 * .82:.1f}" width="{s:.1f}" '
        f'height="{s * .82:.1f}" rx="3" fill="none" stroke="{CP["concrete"]}" '
        f'stroke-width="{1.6 - i * .12:.2f}" opacity="{.85 - i * .07:.2f}"/>'
        for i, s in enumerate([176, 134, 102, 78, 60, 46, 35, 27]))
    light = (f'<rect x="139" y="115" width="12" height="10" fill="{CP["red"]}"/>'
             f'<rect x="133" y="110" width="24" height="20" fill="{CP["red"]}" opacity=".25"/>')
    # rotor (bottom left)
    spokes = "".join(
        f'<line x1="70" y1="226" x2="{70 + 26 * math.cos(math.radians(a)):.1f}" '
        f'y2="{226 + 26 * math.sin(math.radians(a)):.1f}" stroke="{CP["steel"]}" stroke-width="2"/>'
        for a in range(15, 375, 45))
    rotor = (f'<circle cx="70" cy="226" r="32" fill="{CP["panel"]}" stroke="{CP["steel"]}" stroke-width="1.4"/>'
             f'{spokes}<circle cx="70" cy="226" r="6" fill="{CP["red"]}"/>')
    # kick meter (bottom right): 16 steps, every 4th lit
    steps = "".join(
        f'<rect x="{124 + i * 9}" y="{248 - (26 if i % 4 == 0 else 10)}" width="6" '
        f'height="{26 if i % 4 == 0 else 10}" fill="{CP["red"] if i % 4 == 0 else CP["concrete"]}"/>'
        for i in range(16))
    grit = "".join(f'<circle cx="{rnd.uniform(14, 276):.0f}" cy="{rnd.uniform(14, 276):.0f}" '
                   f'r="{rnd.uniform(.3, 1.1):.1f}" fill="{CP["steel"]}" opacity="{rnd.uniform(.05, .22):.2f}"/>'
                   for _ in range(90))
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 290 290" role="img" '
            f'aria-label="Concrete Pulse artwork: a concrete tunnel with a red light, a steel rotor and a kick meter on black">'
            f'<defs><radialGradient id="{uid}g" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#232325"/>'
            f'<stop offset="1" stop-color="{CP["bg"]}"/></radialGradient></defs>'
            f'<rect width="290" height="290" rx="18" fill="url(#{uid}g)"/>'
            f'<rect x="16" y="16" width="258" height="258" rx="10" fill="none" stroke="{CP["line"]}"/>'
            f'{tunnel}{light}{rotor}{steps}{grit}'
            f'<text x="28" y="40" font-family="{MONO}" font-size="8" fill="{CP["steel"]}" '
            f'letter-spacing="1.5">CONCRETE PULSE · 130</text>'
            f'<text x="262" y="40" text-anchor="end" font-family="{MONO}" font-size="8" fill="{CP["red"]}">■ PRESSURE</text></svg>')


def neon_euphoria(cls="art", uid="ne"):
    rnd = random.Random(140)
    # sunrise: striped sun on the horizon
    stripes = "".join(
        f'<rect x="60" y="{170 + i * 9}" width="170" height="{4 + i * .6:.1f}" fill="{NE["bg"]}"/>'
        for i in range(5))
    sun = (f'<circle cx="145" cy="190" r="72" fill="url(#{uid}s)"/><g clip-path="url(#{uid}k)">{stripes}</g>'
           f'<rect x="16" y="214" width="258" height="60" fill="{NE["bg"]}"/>')
    # laser fan from the bottom centre
    lasers = "".join(
        f'<line x1="145" y1="262" x2="{145 + 190 * math.cos(math.radians(a)):.1f}" '
        f'y2="{262 - 190 * math.sin(math.radians(a)):.1f}" stroke="{c}" stroke-width="1.3" opacity=".75"/>'
        for a, c in zip(range(28, 160, 12), [NE["cyan"], NE["pink"], NE["yellow"], NE["cyan"], NE["violet"],
                                             NE["pink"], NE["cyan"], NE["yellow"], NE["pink"], NE["violet"],
                                             NE["cyan"], NE["pink"]]))
    # floor grid
    grid = "".join(f'<line x1="{145 + (x - 145) * .2:.1f}" y1="214" x2="{x}" y2="274" stroke="{NE["violet"]}" '
                   f'stroke-width=".8" opacity=".7"/>' for x in range(-40, 340, 30))
    grid += "".join(f'<line x1="16" y1="{y}" x2="274" y2="{y}" stroke="{NE["violet"]}" stroke-width=".8" '
                    f'opacity=".6"/>' for y in (222, 234, 250, 270))
    def star(x, y, r, c):
        return (f'<path d="M{x} {y - r}L{x + r * .25:.1f} {y - r * .25:.1f}L{x + r} {y}L{x + r * .25:.1f} '
                f'{y + r * .25:.1f}L{x} {y + r}L{x - r * .25:.1f} {y + r * .25:.1f}L{x - r} {y}L{x - r * .25:.1f} '
                f'{y - r * .25:.1f}Z" fill="{c}"/>')
    sparks = "".join(star(round(rnd.uniform(30, 260)), round(rnd.uniform(50, 150)), round(rnd.uniform(3, 8)),
                          rnd.choice([NE["white"], NE["yellow"], NE["cyan"], NE["pink"]])) for _ in range(14))
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 290 290" role="img" '
            f'aria-label="Neon Euphoria artwork: a striped neon sunrise, laser beams, a glowing grid and sparkles on indigo">'
            f'<defs><linearGradient id="{uid}s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NE["yellow"]}"/>'
            f'<stop offset=".55" stop-color="{NE["pink"]}"/><stop offset="1" stop-color="{NE["violet"]}"/></linearGradient>'
            f'<radialGradient id="{uid}g" cx=".5" cy=".7" r=".85"><stop offset="0" stop-color="#4a1072"/>'
            f'<stop offset="1" stop-color="{NE["bg"]}"/></radialGradient>'
            f'<clipPath id="{uid}k"><circle cx="145" cy="190" r="72.5"/></clipPath><clipPath id="{uid}c"><rect x="16" y="16" width="258" height="258" rx="10"/></clipPath></defs>'
            f'<rect width="290" height="290" rx="18" fill="url(#{uid}g)"/>'
            f'<g clip-path="url(#{uid}c)">{lasers}{sun}{grid}</g>{sparks}'
            f'<rect x="16" y="16" width="258" height="258" rx="10" fill="none" stroke="{NE["violet"]}" opacity=".6"/>'
            f'<text x="28" y="40" font-family="{MONO}" font-size="8" fill="{NE["white"]}" '
            f'letter-spacing="1.5">NEON EUPHORIA · 140</text>'
            f'<text x="262" y="40" text-anchor="end" font-family="{MONO}" font-size="8" fill="{NE["cyan"]}">✦ HANDS UP</text></svg>')


def hero(cls="art"):
    def inner(svg):
        return svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 290 290" role="img" '
            'aria-label="Techno Collection artwork: a concrete warehouse tunnel and a neon rave sunrise, split diagonally">'
            '<defs><clipPath id="tctl"><path d="M0 0H290L0 290Z"/></clipPath>'
            '<clipPath id="tcbr"><path d="M290 0V290H0Z"/></clipPath></defs>'
            f'<g clip-path="url(#tctl)">{inner(concrete_pulse("x", "hcp"))}</g>'
            f'<g clip-path="url(#tcbr)">{inner(neon_euphoria("x", "hne"))}</g>'
            '<path d="M290 0L0 290" stroke="#fff6fb" stroke-width="3"/></svg>')


def write_all():
    out = os.path.join(ROOT, "Artwork")
    os.makedirs(out, exist_ok=True)
    files = {"techno-collection": hero(), "concrete-pulse": concrete_pulse(),
             "neon-euphoria": neon_euphoria()}
    for name, svg in files.items():
        p = os.path.join(out, name + ".svg")
        with open(p, "w") as f:
            f.write(svg + "\n")
        if shutil.which("rsvg-convert"):
            subprocess.run(["rsvg-convert", "-w", "1200", "-h", "1200", p, "-o",
                            os.path.join(out, name + ".png")], check=True)
    return list(files)


if __name__ == "__main__":
    print("artwork:", ", ".join(write_all()))
