#!/usr/bin/env python3
"""Draw the profile banners. Optional tool: only needed when the wording or design changes.

Text is converted to outlines, so the banner looks the same on every device.
Needs fontTools with brotli, and an Inter SemiBold and an Inter Regular font file:

    pip install fonttools brotli
    python scripts/build-banner.py Inter-SemiBold.woff2 Inter-Regular.woff2
"""
import math
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"
NAME = "Mohamed Rami Kethiri"
FIELDS = ["AI Engineering", "Cybersecurity", "Product Building"]
THEMES = {
    "dark": dict(text="#F0F6FC", soft="#9198A1", line="#9198A1", blue="#58A6FF", violet="#A78BFA"),
    "light": dict(text="#1F2328", soft="#59636E", line="#59636E", blue="#0969DA", violet="#7C3AED"),
}


def outline(font, text, x, y, size, tracking=0.0):
    """Return one SVG path for a line of text, and the x position where it ends."""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for char in text:
        glyph = glyphs[cmap[ord(char)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale + tracking * size
    return pen.getCommands(), x


def point(cx, cy, radius, degrees):
    angle = math.radians(degrees)
    return cx + radius * math.cos(angle), cy + radius * math.sin(angle)


def signal(cx, cy, scale, theme):
    """A path that crosses three perimeters, with one checkpoint at each, to reach a core."""
    outer, core, start, sweep = 224 * scale, 14 * scale, 152, 330
    rings = [152 * scale, 108 * scale, 64 * scale]
    at = lambda t: (outer + (core - outer) * t ** 0.8, start + sweep * t)
    track = " ".join(
        f"{'M' if i == 0 else 'L'}{x:.1f} {y:.1f}"
        for i in range(121)
        for x, y in [point(cx, cy, *at(i / 120))]
    )
    parts = [f'<path d="{track}" fill="none" stroke="{theme["blue"]}" stroke-width="1.5" stroke-opacity=".55"/>']
    for index, radius in enumerate(rings):
        t = ((outer - radius) / (outer - core)) ** (1 / 0.8)
        angle, gap = at(t)[1], math.degrees(11 * scale / radius)
        x1, y1 = point(cx, cy, radius, angle + gap)
        x2, y2 = point(cx, cy, radius, angle - gap)
        parts.append(
            f'<path d="M{x1:.1f} {y1:.1f}A{radius:.1f} {radius:.1f} 0 1 1 {x2:.1f} {y2:.1f}" fill="none" '
            f'stroke="{theme["line"]}" stroke-opacity="{(.4, .55, .7)[index]}"/>'
        )
        x, y = point(cx, cy, radius, angle)
        half = 4 * scale
        parts.append(
            f'<rect x="{x - half:.1f}" y="{y - half:.1f}" width="{2 * half:.1f}" height="{2 * half:.1f}" '
            f'transform="rotate({angle % 90:.1f} {x:.1f} {y:.1f})" fill="{theme["blue"]}"/>'
        )
    parts.append(f'<path class="pulse" d="{track}" pathLength="100" fill="none" stroke="{theme["violet"]}" stroke-width="3" stroke-linecap="round"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{7 * scale:.1f}" fill="{theme["violet"]}"/>')
    return "".join(parts)


def grid(width, height, left, step, theme):
    vertical = "".join(f"M{x}.5 0V{height}" for x in range(left, width, step))
    horizontal = "".join(f"M{left} {y}.5H{width}" for y in range(step // 2, height, step))
    return f'<path d="{vertical}{horizontal}" stroke="{theme["line"]}" stroke-opacity=".16" mask="url(#fade)"/>'


def banner(bold, regular, theme, mobile):
    if mobile:
        width, height, left, step, centre = 720, 470, 300, 36, (546, 320, 0.74)
        first, last = NAME.rsplit(" ", 1)
        lines = [outline(bold, first, 0, 78, 82, -0.035)[0], outline(bold, last, 0, 166, 82, -0.035)[0]]
        lines = [f'<path d="{d}" fill="{theme["text"]}"/>' for d in lines]
        lines += [f'<path d="{outline(regular, field, 1, 282 + i * 50, 34, -0.01)[0]}" fill="{theme["soft"]}"/>' for i, field in enumerate(FIELDS)]
    else:
        width, height, left, step, centre = 1280, 340, 760, 40, (1068, 170, 1.0)
        lines = [f'<path d="{outline(bold, NAME, 0, 166, 76, -0.035)[0]}" fill="{theme["text"]}"/>']
        lines.append(f'<path d="{outline(regular, "  ·  ".join(FIELDS), 2, 226, 28, -0.005)[0]}" fill="{theme["soft"]}"/>')
    cx, cy, scale = centre
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">'
        f'<title id="t">{NAME}: {", ".join(FIELDS)}</title>'
        # Without animation support, or with reduced motion, the drawing is complete and still.
        "<style>.pulse{opacity:0;stroke-dasharray:5 100;stroke-dashoffset:5}"
        "@media (prefers-reduced-motion:no-preference){.pulse{animation:go 9s linear infinite}}"
        "@keyframes go{0%{stroke-dashoffset:5;opacity:0}6%{opacity:1}56%{opacity:1}62%,100%{stroke-dashoffset:-96;opacity:0}}</style>"
        f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{250 * scale:.0f}">'
        '<stop offset=".35" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
        f'<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{width}" height="{height}"><rect width="{width}" height="{height}" fill="url(#g)"/></mask></defs>'
        + grid(width, height, left, step, theme) + signal(cx, cy, scale, theme) + "".join(lines) + "</svg>\n"
    )


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    bold, regular = (TTFont(path) for path in sys.argv[1:])
    for mode, theme in THEMES.items():
        (ASSETS / f"banner-{mode}.svg").write_text(banner(bold, regular, theme, False), encoding="utf-8")
        (ASSETS / f"banner-mobile-{mode}.svg").write_text(banner(bold, regular, theme, True), encoding="utf-8")


if __name__ == "__main__":
    main()
