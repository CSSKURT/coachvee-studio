"""Size the title so its widest line fills the same share of the frame every time (Kurt's edits: about 84% wide)."""
import os
from PIL import ImageFont
from fontTools.ttLib import TTFont

def _ass_scale(font_file):
    """libass font size = ascent + descent height, not the em. Convert em-based widths to libass size."""
    f = TTFont(font_file, lazy=True); hh = f["hhea"]; os2 = f["OS/2"]
    asc, desc = (os2.usWinAscent, os2.usWinDescent) if os2.usWinAscent else (hh.ascent, -hh.descent)
    return (asc + desc) / f["head"].unitsPerEm

def fit_size(lines, font_file, base_size, squeeze, width, share, spacing=0):
    """libass font size so the widest line, squeezed, is `share` of `width`. Never bigger than base_size (the style size is the maximum)."""
    if not lines or not os.path.exists(font_file): return base_size
    f = ImageFont.truetype(font_file, 200)
    w = max(f.getlength(ln) for ln in lines) * squeeze / 100.0
    if w <= 0: return base_size
    em = 200 * share * width / w
    return int(min(base_size, em * _ass_scale(font_file)))
