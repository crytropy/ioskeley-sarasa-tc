"""Make the slashed zero the default in Ioskeley Sarasa TC.

usage: python slashed_zero.py FONT_DIR OUT_DIR
FONT_DIR holds IoskeleySarasaTC-*.ttf. Run it on OUT_DIR to get the dotted zero back.
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont


def alternate_zero(font, zero):
    gsub = font["GSUB"].table
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag != "zero":
            continue
        for index in record.Feature.LookupListIndex:
            for subtable in gsub.LookupList.Lookup[index].SubTable:
                subtable = getattr(subtable, "ExtSubTable", subtable)
                if zero in getattr(subtable, "mapping", {}):
                    return subtable.mapping[zero]
                if zero in getattr(subtable, "alternates", {}):
                    return subtable.alternates[zero][0]
    sys.exit("no alternate zero in this font")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    fonts, out = Path(sys.argv[1]), Path(sys.argv[2])
    paths = sorted(fonts.glob("IoskeleySarasaTC-*.ttf"))
    if not paths:
        sys.exit(f"no IoskeleySarasaTC-*.ttf in {fonts}")
    out.mkdir(parents=True, exist_ok=True)
    if fonts.resolve() == out.resolve():
        sys.exit("OUT_DIR must not be FONT_DIR")
    for path in paths:
        font = TTFont(path)
        zero = font.getBestCmap()[ord("0")]
        other = alternate_zero(font, zero)
        # Swap the outlines, not the cmap, so the other features still find "zero".
        for table in (font["glyf"].glyphs, font["hmtx"].metrics):
            table[zero], table[other] = table[other], table[zero]
        font.save(out / path.name)
        print(f"{path.name}: swapped", flush=True)


if __name__ == "__main__":
    main()
