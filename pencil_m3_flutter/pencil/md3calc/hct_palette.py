"""
Material Design 3 HCT palette generator.
Uses materialyoucolor (official Python port of material-color-utilities).

Usage:
    python3 hct_palette.py <seed_hex>
    python3 hct_palette.py "#6750A4"
"""
import json
import re
import sys

from materialyoucolor.hct import Hct
from materialyoucolor.palettes.core_palette import CorePalette

TONES = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 99, 100]
# The surface container roles need these too, in the neutral palette only.
SURFACE_TONES = [4, 6, 12, 17, 22, 24, 87, 92, 94, 96, 98]


def tones_of(palette_name: str) -> list[int]:
    return sorted(TONES + SURFACE_TONES) if palette_name == "neutral" else TONES


def argb_to_hex(argb: int) -> str:
    r = (argb >> 16) & 0xFF
    g = (argb >> 8) & 0xFF
    b = argb & 0xFF
    return f"#{r:02X}{g:02X}{b:02X}"


def normalize_hex(hex_str: str) -> str:
    """'6750a4', '#6750A4' or '#RGB' -> '#RRGGBB'. Anything else stops the run."""
    h = hex_str.strip().lstrip("#").upper()
    if re.fullmatch(r"[0-9A-F]{3}", h):
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9A-F]{6}", h):
        sys.exit(f"Error: not a #RRGGBB color: {hex_str!r}")
    return f"#{h}"


def hex_to_argb(hex_str: str) -> int:
    return 0xFF000000 | int(normalize_hex(hex_str)[1:], 16)


def palette_tones(name: str, tonal_palette) -> dict[str, str]:
    return {str(t): argb_to_hex(tonal_palette.tone(t)) for t in tones_of(name)}


def generate(seed_hex: str) -> dict:
    seed_hex = normalize_hex(seed_hex)
    seed_argb = hex_to_argb(seed_hex)
    palette = CorePalette.of(seed_argb)
    seed_hct = Hct.from_int(seed_argb)

    return {
        "seedColor": seed_hex,
        "hct": {
            "hue": round(seed_hct.hue, 2),
            "chroma": round(seed_hct.chroma, 2),
            "tone": round(seed_hct.tone, 2),
        },
        "palettes": {
            "primary": palette_tones("primary", palette.a1),
            "secondary": palette_tones("secondary", palette.a2),
            "tertiary": palette_tones("tertiary", palette.a3),
            "neutral": palette_tones("neutral", palette.n1),
            "neutralVariant": palette_tones("neutralVariant", palette.n2),
            "error": palette_tones("error", palette.error),
        },
    }


if __name__ == "__main__":
    seed = sys.argv[1] if len(sys.argv) > 1 else "#E91E63"
    print(json.dumps(generate(seed), indent=2))
