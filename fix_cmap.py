#!/usr/bin/env python3
"""Restore alternate Unicode mappings lost by FontForge's MergeFonts.

Maple Mono CN shares one glyph between Kangxi radical codepoints (U+2F00..U+2FD5)
and the corresponding CJK ideographs, e.g. `uni2F7A` is mapped to both U+2F7A
and U+7F8A ("羊"). FontForge keeps only the primary codepoint of a glyph coming
from a merged font, so those CJK ideographs disappear from the fused font's cmap.

Usage: fix_cmap.py <fused.ttf> <maple-source.ttf>
"""

import sys
from fontTools.ttLib import TTFont

fused_path, maple_path = sys.argv[1], sys.argv[2]

fused = TTFont(fused_path)
maple = TTFont(maple_path)

fused_cmap = fused.getBestCmap()
maple_cmap = maple.getBestCmap()
glyph_order = set(fused.getGlyphOrder())

additions = {
    cp: glyph
    for cp, glyph in maple_cmap.items()
    if cp not in fused_cmap and glyph in glyph_order
}

if additions:
    for table in fused["cmap"].tables:
        if table.format in (4, 12):
            table.cmap.update(additions)
    fused.save(fused_path)

    still_missing = [
        cp
        for cp, glyph in maple_cmap.items()
        if cp not in additions and glyph in glyph_order and cp not in fused_cmap
    ]
    if still_missing:
        fused.close()
        maple.close()
        raise SystemExit(f"Failed to restore {len(still_missing)} cmap entries")

fused.close()
maple.close()
print(f"Restored {len(additions)} cmap entries from {maple_path}")
