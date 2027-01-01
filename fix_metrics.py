#!/usr/bin/env python3
"""Align vertical metrics with JetBrains Mono / Maple Mono (1.32 em line height).

FontForge keeps the base font's hhea / OS/2 metrics when merging, so the fused
font inherits Ioskeley Mono's tighter 1.25 em line height. This script sets
hhea, OS/2 typo and win metrics explicitly.

Usage: fix_metrics.py <font.ttf> <ascent> <descent> <line_gap>
"""

import sys
from fontTools.ttLib import TTFont

font_path = sys.argv[1]
ascent, descent, line_gap = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])

font = TTFont(font_path)
hhea = font["hhea"]
os2 = font["OS/2"]

hhea.ascent = ascent
hhea.descent = descent
hhea.lineGap = line_gap

os2.sTypoAscender = ascent
os2.sTypoDescender = descent
os2.sTypoLineGap = line_gap
os2.usWinAscent = max(0, ascent)
os2.usWinDescent = max(0, -descent)
os2.fsSelection |= 0x80  # USE_TYPO_METRICS

font.save(font_path)
font.close()
print(f"Vertical metrics set to {ascent} / {descent} / {line_gap}")
