#!/usr/bin/env python3
"""Slightly thin CJK glyphs so Maple Mono's Chinese matches Ioskeley Mono's weight.

Maple Mono v8.0 CJK strokes are about 10% heavier than Ioskeley Mono's Latin
strokes. This script shrinks CJK outlines inward by `delta` font units using a
pathops difference against the stroked contour, leaving Latin / Nerd Font /
metrics untouched.

Usage: thin_cjk.py <font.ttf> <maple-source.ttf> <delta>
"""

import sys
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen, replayRecording
from fontTools.pens.ttGlyphPen import TTGlyphPen

font_path, maple_path, delta_str = sys.argv[1], sys.argv[2], sys.argv[3]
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


font = TTFont(font_path)
maple = TTFont(maple_path)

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
            2 * delta,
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
print(f"Thinned {len(target)} CJK glyphs by {delta} units")
