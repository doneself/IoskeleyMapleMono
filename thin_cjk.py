#!/usr/bin/env python3
"""Slightly thin CJK glyphs so Maple Mono's Chinese matches Ioskeley Mono's weight.

Maple Mono v8.0 CJK strokes are heavier than Ioskeley Mono's Latin strokes.
This script shrinks CJK outlines inward using a pathops difference against the
stroked contour, leaving Latin / Nerd Font / metrics untouched.

The inset is proportional to the weight's measured stem thickness, so every
weight is thinned by roughly the same percentage rather than the same absolute
amount (which would make Thin/Light disproportionately thin).

Usage: thin_cjk.py <font.ttf> <maple-style.ttf> <delta> [<maple-regular.ttf>]
  <delta> is the inset (in 1/1000 em units) applied to Regular; when
  <maple-regular.ttf> is given, other styles scale by stem_width(style) /
  stem_width(regular).
"""

import statistics
import sys
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen, replayRecording
from fontTools.pens.ttGlyphPen import TTGlyphPen

font_path, maple_path, delta_str = sys.argv[1], sys.argv[2], sys.argv[3]
regular_path = sys.argv[4] if len(sys.argv) > 4 else None
delta = float(delta_str)
if delta <= 0:
    sys.exit(0)


def is_cjk(cp):
    return (
        0x2E80 <= cp <= 0x33FF  # CJK radicals, Kangxi radicals, punctuation, compatibility
        or 0x3400 <= cp <= 0x4DBF  # CJK Unified Ideographs Extension A
        or 0x4E00 <= cp <= 0x9FFF  # CJK Unified Ideographs
        or 0xF900 <= cp <= 0xFAFF  # CJK Compatibility Ideographs
        or 0xFE30 <= cp <= 0xFE4F  # CJK Compatibility Forms
        or 0xFF00 <= cp <= 0xFFEF  # Fullwidth Forms
    )


def to_path(glyph_set, name):
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[name].draw(recording)
    path = pathops.Path()
    replayRecording(recording.value, pathops.PathPen(path))
    return path


def measure_stem(font):
    """Median vertical-stem width of U+4E2D, sampled at several heights."""
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    path = to_path(glyph_set, cmap[ord("中")])
    xmin, ymin, xmax, ymax = path.bounds
    samples = []
    for t in (0.35, 0.45, 0.55, 0.65):
        y = ymin + t * (ymax - ymin)
        x, start = xmin, None
        while x <= xmax:
            inside = path.contains((x, y))
            if inside and start is None:
                start = x
            elif not inside and start is not None:
                width = x - start
                if 8 < width < 200:
                    samples.append(width)
                start = None
            x += 1
    if not samples:
        raise SystemExit("Could not measure CJK stem width")
    return statistics.median(samples)


maple = TTFont(maple_path)
effective_delta = delta
if regular_path:
    with TTFont(regular_path) as regular:
        effective_delta = delta * measure_stem(maple) / measure_stem(regular)
    print(f"Stem-scaled inset: {effective_delta:.2f} units (Regular baseline {delta})")
else:
    print(f"Fixed inset: {effective_delta:.2f} units")

font = TTFont(font_path)
glyf = font["glyf"]
glyph_set = font.getGlyphSet()
maple_cmap = maple.getBestCmap()
target = sorted({g for cp, g in maple_cmap.items() if is_cjk(cp) and g in glyf})

failed = []
emptied = []
for name in target:
    try:
        outline = to_path(glyph_set, name)
        if not outline.area:
            continue
        band = to_path(glyph_set, name)
        band.stroke(
            2 * effective_delta,
            pathops.LineCap.BUTT_CAP,
            pathops.LineJoin.MITER_JOIN,
            4,
        )
        thinned = pathops.op(outline, band, pathops.PathOp.DIFFERENCE)
        pen = TTGlyphPen(glyph_set)
        thinned.draw(pen)
        glyph = pen.glyph()
        if glyph.numberOfContours == 0:
            emptied.append(name)
            continue
        glyf[name] = glyph
    except Exception as exc:
        failed.append((name, type(exc).__name__, str(exc)))

if failed or emptied:
    print(f"Thin CJK: {len(failed)} failed, {len(emptied)} emptied", file=sys.stderr)
    for item in (failed + emptied)[:10]:
        print(" ", item, file=sys.stderr)
    if len(failed) + len(emptied) > max(1, len(target) // 1000):
        raise SystemExit("Too many CJK glyphs failed to thin")

font.save(font_path)
font.close()
maple.close()
print(f"Thinned {len(target)} CJK glyphs by {effective_delta:.2f} units")
