"""Draw the search animation of the README from the released levels: one GIF with three panels (a-c)
that fill in order (docs/search.gif) and each panel on its own (docs/search_parts/).

Usage (from the repository root):  python docs/make_search_animation.py [scale]   (default scale 3)
Reads defectleveldb_collected_levels.csv from the repository root if it is there, otherwise downloads it
from the release data-v1.0. Needs Pillow. Same fonts and colours as docs/make_animation.py.
"""
import csv
import io
import urllib.request

from PIL import Image

from make_animation import (ACTIVE, BLUE, BOXEDGE, CARD, EDGE, FAINT, GAP, GRAY, INK, M, OUT, PH, PW, ROOT, S, TEAL, TOP, W,
                            Draw, caption, palette_image, save_gif, sub, tint)

URL = "https://github.com/msehabibur/DefectLevelDB/releases/download/data-v1.0/defectleveldb_collected_levels.csv"
FORMULA, METHOD, EDGE_NAME, ENERGY, TOL = "GaN", "experiment", "CBM", 0.60, 0.05
AXIS_MAX = 1.0                                        # eV below the CBM drawn in panel b
H = TOP + PH + 16
BOXES = [(M + c * (PW + GAP), TOP) for c in range(3)]

# ---- the search of the README, on the released file -----------------------------------------
local = ROOT / "defectleveldb_collected_levels.csv"
text = local.read_text() if local.exists() else urllib.request.urlopen(URL).read().decode()
LEVELS = [r for r in csv.DictReader(io.StringIO(text)) if r["in_database"] == "True"]
FOUND = sorted((r for r in LEVELS if r["formula"] == FORMULA and r["method"] == METHOD and r["reference_edge"] == EDGE_NAME),
               key=lambda r: float(r["level_ev"]))
HITS = [r for r in FOUND if abs(float(r["level_ev"]) - ENERGY) <= TOL]
BEYOND = [float(r["level_ev"]) for r in FOUND if float(r["level_ev"]) > AXIS_MAX]
FIELDS = [("semiconductor", FORMULA), ("method", METHOD), ("reference edge", EDGE_NAME), ("energy", f"{ENERGY:.2f} eV"),
          ("tolerance", f"± {TOL:.2f} eV")]
GROW = 12                                             # frames in which the levels of panel b appear


def panel_a(d, im, ox, oy, k):
    for i, (name, value) in enumerate(FIELDS):
        y = oy + 48 + i * 50
        shown = i < k
        d.rect((ox + 14, y, ox + PW - 14, y + 42), fill="white" if shown else CARD, outline=BOXEDGE, radius=6)
        d.text((ox + 26, y + 11), name, 17, GRAY if shown else FAINT)
        if shown:
            d.text((ox + PW - 26, y + 10), value, 19, INK, align="right")
    caption(d, ox, oy, f"a trap {ENERGY:.2f} eV below the {EDGE_NAME} of {FORMULA}",
            f"{len(LEVELS):,} levels searched" if k == len(FIELDS) else "")


def panel_b(d, im, ox, oy, k):
    left, right, top, bot, r = ox + 76, ox + PW - 118, oy + 74, oy + PH - 84, 4.5
    d.rect((left, oy + 46, ox + PW - 14, top), fill="#e9ebee", radius=3)
    d.text((left + 10, oy + 50), "conduction band", 15, GRAY)
    ey = lambda e: top + (bot - top) * e / AXIS_MAX
    d.line([(left, top), (left, bot)], fill=FAINT, width=1)
    for i in range(6):
        e = AXIS_MAX * i / 5
        d.line([(left - 5, ey(e)), (left, ey(e))], fill=FAINT, width=1)
        d.text((left - 9, ey(e) - 9), f"{e:.1f}", 15, GRAY, align="right")
    d.vtext(im, (ox + 26, (top + bot) / 2), f"energy below the {EDGE_NAME} (eV)", 15, GRAY)
    window, marked = k > GROW, k > GROW + 1
    if window:
        d.rect((left + 1, ey(ENERGY - TOL), ox + PW - 14, ey(ENERGY + TOL)), fill=tint(BLUE, 0.18), radius=3)
        d.text((ox + PW - 20, ey(ENERGY) - 9), f"{ENERGY:.2f} ± {TOL:.2f} eV", 15, BLUE, align="right")
    inside = [x for x in FOUND if float(x["level_ev"]) <= AXIS_MAX]
    placed = []
    for x in inside[: round(len(inside) * min(k, GROW) / GROW)]:
        y, cx = ey(float(x["level_ev"])), left + 14
        while any((cx - px) ** 2 + (y - py) ** 2 < (2 * r + 1) ** 2 for px, py in placed):
            cx += 2 * r + 1
        placed.append((cx, y))
        d.d.ellipse([(cx - r) * S, (y - r) * S, (cx + r) * S, (y + r) * S], fill=TEAL if marked and x in HITS else GRAY)
    assert all(px + r < right for px, _ in placed)
    if BEYOND and k >= GROW:
        d.text((left + 8, bot + 6), "further down: " + ", ".join(f"{e:.2f} eV" for e in BEYOND), 15, GRAY)
    caption(d, ox, oy, f"{len(FOUND)} experimental {FORMULA} levels referred to the {EDGE_NAME}",
            f"{len(HITS)} within {TOL:.2f} eV of {ENERGY:.2f} eV" if marked else "")


def panel_c(d, im, ox, oy, k):
    cols = [(ox + 16, "defect"), (ox + 76, "level (eV)"), (ox + 146, "technique"), (ox + 214, "paper (DOI)")]
    for x, name in cols:
        d.text((x, oy + 48), name, 15, GRAY)
    d.line([(ox + 14, oy + 70), (ox + PW - 14, oy + 70)], fill=EDGE, width=1)
    for i, row in enumerate(HITS[:k]):
        y = oy + 76 + i * 32
        d.text((cols[0][0], y), sub(row["defect"]), 17, INK)
        d.text((cols[1][0], y), f'{float(row["level_ev"]):.2f}', 17, TEAL)
        d.text((cols[2][0], y), row["technique"], 17, INK)
        assert d.width(row["doi"], 14) < ox + PW - 12 - cols[3][0], row["doi"]
        d.text((cols[3][0], y + 2), row["doi"], 14, BLUE)
    names = list(dict.fromkeys(sub(row["defect"]) for row in HITS))
    caption(d, ox, oy, "each match names the paper that reported it",
            "defects named: " + ", ".join(sorted(names)) if k == len(HITS) else "")


PANELS = [("a", "the search", panel_a, len(FIELDS), "search"), ("b", f"levels in {FORMULA}", panel_b, GROW + 2, "levels"),
          ("c", "the matches", panel_c, len(HITS), "matches")]
STEP_MS = {"a": 650, "b": 90, "c": 650}
HOLD_MS = {"a": 1300, "b": 1800, "c": 4000}


def render(states, active):
    im = Image.new("RGB", (round(W * S), round(H * S)), "white")
    d = Draw(im)
    d.text((M, 18), "Searching DefectLevelDB for a trap signal", 28, INK)
    d.text((W - M, 26), "search, levels, matches", 18, GRAY, align="right")
    for (letter, title, draw, _, _), (ox, oy), k, i in zip(PANELS, BOXES, states, range(3)):
        on = i == active
        d.rect((ox, oy, ox + PW, oy + PH), fill=CARD, outline=ACTIVE if on else EDGE, width=2.4 if on else 1, radius=10)
        x = d.text((ox + 14, oy + 10), letter, 24, INK)
        d.text((x + 6, oy + 12), title, 21, INK)
        draw(d, im, ox, oy, k)
    return im


if __name__ == "__main__":
    pal = palette_image()
    q = lambda im: im.quantize(palette=pal, dither=Image.Dither.NONE)
    frames, segments = [], []
    states = [0] * 3
    frames.append((q(render(states, 0)), 600))
    for i, (letter, _, _, steps, _) in enumerate(PANELS):
        start = len(frames)
        for k in range(1, steps + 1):
            states[i] = k
            ms = STEP_MS[letter]
            if k == steps or (letter == "b" and k >= GROW):
                ms = HOLD_MS[letter] if k == steps else 900
            frames.append((q(render(states, i)), ms))
        segments.append((start, len(frames)))
    parts = OUT / "search_parts"
    parts.mkdir(exist_ok=True)
    for old in parts.glob("*"):
        old.unlink()
    for (letter, _, _, _, name), (ox, oy), (a, b) in zip(PANELS, BOXES, segments):
        box = tuple(round(v * S) for v in (ox - 4, oy - 4, ox + PW + 4, oy + PH + 4))
        save_gif(parts / f"{letter}_{name}.gif", [(frames[a - 1][0].crop(box), 600)] + [(im.crop(box), ms) for im, ms in frames[a:b]])
    save_gif(OUT / "search.gif", frames)
