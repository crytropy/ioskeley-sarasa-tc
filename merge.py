"""Merge Ioskeley Mono Term Nerd Font with the CJK glyphs of Sarasa Term TC.

usage: python merge.py FONT_DIR OUT_DIR
FONT_DIR holds IoskeleyMonoTermNerdFont-*.ttf and SarasaTermTC-*.ttf.
"""

import sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

FAMILY = "Ioskeley Sarasa TC"
VERSION = "1.000"
URL = "https://github.com/crytropy/ioskeley-sarasa-tc"
CELL = 600
COPYRIGHT = (
    "Copyright (c) 2015-2026, Renzhi Li (aka. Belleve Invis, belleve@typeof.net). "
    "Copyright (c) 2025, Ahmed Hatem (https://github.com/ahatem). "
    "Copyright (c) 2014, Ryan L McIntyre (https://ryanlmcintyre.com). "
    "Portions Copyright (c) 2016 The Inter Project Authors. "
    "Portions Copyright (c) 2014-2021 Adobe Systems Incorporated (http://www.adobe.com/), "
    "with Reserved Font Name 'Source'. "
    "Portions Copyright (c) 2012 Google Inc. "
    "Portions Copyright (c) 2021, Gabriele Lana, with Reserved Font Name Pomicons. "
    "Portions Copyright (c) Erik Flowers. "
    "Icon notices: " + URL + "/tree/main/licenses"
)
LICENSE = (
    "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
    "This license is available with a FAQ at: https://openfontlicense.org"
)

# file suffix, subfamily, weight, italic, Sarasa face (it has no Medium)
STYLES = [
    ("Regular", "Regular", 400, False, "Regular"),
    ("Italic", "Italic", 400, True, "Italic"),
    ("Medium", "Medium", 500, False, "Regular"),
    ("MediumItalic", "Medium Italic", 500, True, "Italic"),
    ("Bold", "Bold", 700, False, "Bold"),
    ("BoldItalic", "Bold Italic", 700, True, "BoldItalic"),
]

CJK_RANGES = [
    (0x2E80, 0xA4CF),
    (0xAC00, 0xD7A3),
    (0xF900, 0xFAFF),
    (0xFE10, 0xFE6F),
    (0xFF00, 0xFFEF),
    (0x20000, 0x3FFFF),
]


def is_cjk(code):
    return any(low <= code <= high for low, high in CJK_RANGES)


def add_cjk(base, cjk):
    base_cmap = base.getBestCmap()
    widths = cjk["hmtx"].metrics
    wanted = {
        code: glyph
        for code, glyph in cjk.getBestCmap().items()
        if code not in base_cmap and is_cjk(code) and widths[glyph][0] in (500, 1000)
    }
    names = {glyph: f"cjk.{glyph}" for glyph in wanted.values()}
    order = base.getGlyphOrder() + list(names.values())
    if len(order) > 65535:
        sys.exit(f"too many glyphs: {len(order)}")

    glyf = base["glyf"]
    base.setGlyphOrder(order)
    glyf.glyphOrder = order
    outlines = cjk.getGlyphSet()
    for glyph, name in names.items():
        width = widths[glyph][0]
        cell = CELL if width == 500 else CELL * 2
        flat = DecomposingRecordingPen(outlines)
        outlines[glyph].draw(flat)
        pen = TTGlyphPen(None)
        flat.replay(TransformPen(pen, (1, 0, 0, 1, (cell - width) // 2, 0)))
        outline = pen.glyph()
        outline.recalcBounds(None)
        glyf.glyphs[name] = outline
        base["hmtx"].metrics[name] = (cell, getattr(outline, "xMin", 0))

    added = {code: names[glyph] for code, glyph in wanted.items()}
    tables = base["cmap"].tables
    for table in tables:
        if table.isUnicode() and table.format in (4, 12):
            table.cmap.update(
                {c: g for c, g in added.items() if table.format == 12 or c < 0x10000}
            )
    if not any(table.format == 12 for table in tables):
        full = CmapSubtable.newSubtable(12)
        full.platformID, full.platEncID, full.language = 3, 10, 0
        full.cmap = {**base_cmap, **added}
        tables.append(full)
    return len(added)


def set_names(font, suffix, subfamily, weight, italic):
    medium = weight == 500
    sources = " + ".join(
        ["Ioskeley Mono Term 2.2.0", "Nerd Fonts 3.5.0", "Sarasa Term TC 1.0.44"]
    )
    names = {
        0: COPYRIGHT,
        1: FAMILY + (" Medium" if medium else ""),
        2: ("Italic" if italic else "Regular") if medium else subfamily,
        3: f"{VERSION};{FAMILY} {subfamily}",
        4: f"{FAMILY} {subfamily}",
        5: f"Version {VERSION}; {sources}",
        6: f"IoskeleySarasaTC-{suffix}",
        11: URL,
        13: LICENSE,
        14: "https://openfontlicense.org",
        16: FAMILY,
        17: subfamily,
    }
    font["name"].names = []
    for name_id, text in names.items():
        font["name"].setName(text, name_id, 3, 1, 0x409)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    fonts, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for suffix, subfamily, weight, italic, face in STYLES:
        base = TTFont(fonts / f"IoskeleyMonoTermNerdFont-{suffix}.ttf")
        cjk = TTFont(fonts / f"SarasaTermTC-{face}.ttf")
        count = add_cjk(base, cjk)
        set_names(base, suffix, subfamily, weight, italic)
        os2 = base["OS/2"]
        os2.usWeightClass = weight
        os2.ulUnicodeRange2 |= cjk["OS/2"].ulUnicodeRange2
        os2.ulCodePageRange1 |= cjk["OS/2"].ulCodePageRange1
        base["head"].fontRevision = float(VERSION)
        base["post"].formatType = 3.0
        if "PfEd" in base:
            del base["PfEd"]
        path = out / f"IoskeleySarasaTC-{suffix}.ttf"
        base.save(path)
        print(f"{path.name}: added {count} characters", flush=True)


if __name__ == "__main__":
    main()
