"""Draw the README animation from the files in this repository: one GIF with six panels (a-f) that
fill in order (docs/defectleveldb.gif) and each panel on its own (docs/parts/).

Usage (from the repository root):  python docs/make_animation.py [scale]   (default scale 3)
Needs Pillow. Font: Arial Narrow if present, otherwise DejaVu Sans Condensed.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
S = int(sys.argv[1]) if len(sys.argv) > 1 else 3      # pixels per layout unit
W, H = 1200, 840                                     # layout units
INK, GRAY, FAINT = "#222222", "#5f6368", "#a3a8ae"
CARD, EDGE, ACTIVE, BOXEDGE = "#f6f7f9", "#dde1e6", "#5aaec8", "#e2e5e9"
BLUE, PINK, ORANGE, PURPLE, GREEN, CORAL, TEAL = "#4a9fc0", "#d9709a", "#de9a45", "#8f78d2", "#3d8b40", "#d5603f", "#2f8f83"
INKS = [INK, GRAY, FAINT, EDGE, ACTIVE, BOXEDGE, BLUE, PINK, ORANGE, PURPLE, GREEN, CORAL, TEAL]

M, TOP, GAP = 20, 66, 14
PW, PH = (W - 2 * M - 2 * GAP) / 3, (H - TOP - 16 - GAP) / 2
BOXES = [(M + c * (PW + GAP), TOP + r * (PH + GAP)) for r in range(2) for c in range(3)]

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        names = ["Arial Narrow Bold.ttf", "DejaVuSansCondensed-Bold.ttf"] if bold else ["Arial Narrow.ttf", "DejaVuSansCondensed.ttf"]
        folders = ["/System/Library/Fonts/Supplemental/", "/Library/Fonts/", str(Path.home() / ".fonts") + "/",
                   "/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/", ""]
        for name in names:
            for folder in folders:
                try:
                    _fonts[key] = ImageFont.truetype(folder + name, round(size * S))
                    break
                except OSError:
                    pass
            if key in _fonts:
                break
        else:
            _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def read_json(text):
    text = re.sub(r"^```(json)?|```$", "", text.strip()).strip()
    return json.loads(text)


def pair(s):
    return s.replace("-", "−")


def sub(s):
    """V_I -> V_{I}; MAPb0.5Sn0.5I3 -> subscripted counts."""
    s = re.sub(r"_(\w+)", r"_{\1}", s)
    return re.sub(r"(?<=[A-Za-z])(\d+(?:\.\d+)?)", r"_{\1}", s) if "_{" not in s else s


class Draw:
    """ImageDraw in layout units, with _{...} subscripts in text."""

    def __init__(self, im):
        self.d = ImageDraw.Draw(im)

    def rect(self, xy, fill=None, outline=None, width=1, radius=0):
        self.d.rounded_rectangle([v * S for v in xy], radius=radius * S, fill=fill, outline=outline,
                                 width=round(width * S) if outline else 0)

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=round(width * S))

    @staticmethod
    def _parts(text):
        return [(m.group(1), False) if m.group(1) is not None else (m.group(2), True)
                for m in re.finditer(r"([^_]+|_(?!\{))|_\{([^}]*)\}", text)]

    def width(self, text, size, bold=False):
        return sum(self.d.textlength(t, font=font(size * (0.72 if s else 1), bold)) for t, s in self._parts(text)) / S

    def text(self, xy, text, size, fill=INK, bold=False, align="left"):
        x, y = xy
        if align == "right":
            x -= self.width(text, size, bold)
        elif align == "center":
            x -= self.width(text, size, bold) / 2
        for t, s in self._parts(text):
            f = font(size * (0.72 if s else 1), bold)
            self.d.text((x * S, (y + (size * 0.42 if s else 0)) * S), t, font=f, fill=fill)
            x += self.d.textlength(t, font=f) / S
        return x

    def vtext(self, im, center, text, size, fill):
        f = font(size)
        w, h = round(self.d.textlength(text, font=f)) + 4, round(size * S * 1.3)
        tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((2, 0), text, font=f, fill=fill)
        tile = tile.rotate(90, expand=True)
        im.paste(tile, (round(center[0] * S - tile.width / 2), round(center[1] * S - tile.height / 2)), tile)


def wrap(d, words, size, width):
    lines, line = [], []
    for w in words:
        if line and d.width(" ".join(line + [w]), size) > width:
            lines.append(line)
            line = []
        line.append(w)
    return lines + [line]


def tick(d, x, y, color=GREEN):
    d.line([(x, y + 5), (x + 4, y + 9), (x + 11, y)], fill=color, width=2.2)


def caption(d, ox, oy, first, second):
    d.text((ox + 14, oy + PH - 54), first, 16, INK)
    d.text((ox + 14, oy + PH - 30), second, 16, GREEN)


# ---- data from the repository ---------------------------------------------------------------
PAPER = "The dynamic adsorption affinity of ligands is a surrogate for the passivation of surface defects"
QUOTE = ("However, V_{I} defects on the subsurface (L1 layer, Supplementary Fig. 2) became deep with (0/1+) and (0/1−) CTLs "
         "located at 0.38 eV and 0.32 eV below the CBM, acting as potential non-radiative recombination centers.")
ROWS = [r for p in read_json((ROOT / "stored_answers" / "collect_answer.txt").read_text()) for r in p["rows"]]
REVIEW = read_json((ROOT / "stored_answers" / "review_answer.txt").read_text())
RECORDS = json.loads((ROOT / "database_records.json").read_text())
MODELS = [("GPT Sol", "6.1", "gpt_sol_6_1"), ("Opus", "5.5", "opus_5_5"), ("Muse Spark", "1.3", "muse_spark_1_3"), ("Fable", "5.2", "fable_5_2")]
CHECK = {s: read_json((ROOT / "stored_answers" / f"check_answer_{s}.txt").read_text())["levels"] for _, _, s in MODELS}
PROMPT_CHARS = len((ROOT / "prompts" / "collect_prompt.txt").read_text())
KEYS = ["compound", "defect_notation", "level_ev", "reference_edge", "charge_transition", "method"]
BLOCKS = ["{\n" + ",\n".join(f'  "{k}": {json.dumps(r[k], ensure_ascii=False)}' for k in KEYS) + "\n}" for r in ROWS]
JSON = ",\n".join(BLOCKS)
JSON_ENDS = [len(",\n".join(BLOCKS[: i + 1])) for i in range(len(BLOCKS))]
JSON_CUTS = list(range(0, len(JSON), 30))[1:] + [len(JSON)]
TOTALS = [("32,731", "levels collected", BLUE), ("613", "removed: 603 by the check, 10 preprint copies", CORAL),
          ("32,118", "levels in DefectLevelDB", TEAL)]
LEVEL_COLORS = {"+1/0": PURPLE, "0/-1": ORANGE}


# ---- panels: draw(d, im, ox, oy, k) for k = 0 (empty) .. STEPS (complete) ---------------------
def panel_a(d, im, ox, oy, k):
    words = PAPER.split()
    y = oy + 46
    for line in wrap(d, words, 18, PW - 28):
        d.text((ox + 14, y), " ".join(line), 18, INK)
        y += 23
    d.text((ox + 14, y + 2), "Nature Communications (2024), CC BY 4.0", 15, GRAY)
    d.text((ox + 14, y + 22), "doi.org/10.1038/s41467-024-46368-8", 15, BLUE)
    top = y + 50
    d.rect((ox + 14, top, ox + PW - 14, oy + PH - 66), fill="white", outline=BOXEDGE, radius=6)
    groups = [(1, PURPLE, lambda w: w.startswith("(0/1")), (2, BLUE, lambda w: w in ("0.38", "0.32")),
              (2, BLUE, lambda w: w == "eV"), (3, TEAL, lambda w: w.strip(",.") == "CBM")]
    y = top + 10
    for line in wrap(d, ["“" + QUOTE.split()[0]] + QUOTE.split()[1:-1] + [QUOTE.split()[-1] + "”"], 18, PW - 52):
        x = ox + 26
        for w in line:
            hit = next((c for step, c, test in groups if k >= step and test(w.strip("“”"))), None)
            wd = d.width(w, 18)
            if hit:
                d.rect((x - 2, y + 1, x + wd + 2, y + 22), fill=tint(hit, 0.18), radius=3)
            d.text((x, y), w, 18, hit or INK)
            x += wd + d.width(" ", 18)
        y += 25
    caption(d, ox, oy, "the sentence that holds both levels", f"collection prompt with the paper text: {PROMPT_CHARS:,} characters")


def panel_b(d, im, ox, oy, k):
    cut = 0 if k == 0 else JSON_CUTS[k - 1]
    d.rect((ox + 14, oy + 46, ox + PW - 14, oy + 200), fill="white", outline=BOXEDGE, radius=6)
    lines = JSON[:cut].split("\n")[-8:] if cut else []
    for i, line in enumerate(lines):
        key = re.match(r'(\s*)("[a-z_]+":)(.*)', line)
        x = ox + 24
        if key:
            x = d.text((x + 8, oy + 54 + i * 18), key.group(2), 15, BLUE)
            d.text((x, oy + 54 + i * 18), key.group(3), 15, INK)
        else:
            d.text((x, oy + 54 + i * 18), line, 15, GRAY)
    cols = [(ox + 16, "defect"), (ox + 110, "level (eV)"), (ox + 200, "edge"), (ox + 270, "charge")]
    for x, name in cols:
        d.text((x, oy + 208), name, 15, GRAY)
    d.line([(ox + 14, oy + 230), (ox + PW - 14, oy + 230)], fill=EDGE, width=1)
    for i, r in enumerate(ROWS):
        if cut >= JSON_ENDS[i]:
            y = oy + 234 + i * 22
            for (x, _), v in zip(cols, (sub(r["defect_notation"]), f'{r["level_ev"]:.2f}', r["reference_edge"], pair(r["charge_transition"]))):
                d.text((x, y), v, 17, INK)
    n = sum(cut >= e for e in JSON_ENDS)
    caption(d, ox, oy, "Opus 5 writes one JSON record per level", f"{n} record{'s' if n != 1 else ''} collected" if n else "")


def panel_c(d, im, ox, oy, k):
    notes = {"confirm": "value, edge, charge pair and method match", "dispute": "prints (0/2+) but calls V_{Sn} acceptor-like"}
    for i, (r, v) in enumerate(zip(ROWS, REVIEW)):
        y = oy + 48 + i * 82
        shown = i < k
        d.rect((ox + 14, y, ox + PW - 14, y + 72), fill="white" if shown else CARD, outline=BOXEDGE, radius=6)
        d.text((ox + 26, y + 10), f'{sub(r["defect_notation"])}   {r["level_ev"]:.2f} eV {r["reference_edge"]}   {pair(r["charge_transition"])}', 18,
               INK if shown else FAINT)
        if shown:
            ok = v["verdict"] == "confirm"
            c = GREEN if ok else CORAL
            w = d.width(v["verdict"], 16) + 20
            d.rect((ox + PW - 26 - w, y + 10, ox + PW - 26, y + 34), fill=tint(c, 0.15), outline=c, width=1.2, radius=12)
            d.text((ox + PW - 26 - w / 2, y + 13), v["verdict"], 16, c, align="center")
            d.text((ox + 26, y + 42), notes[v["verdict"]] + ("" if ok else ", not stored"), 15, GRAY)
    n_ok = sum(v["verdict"] == "confirm" for v in REVIEW[:k])
    caption(d, ox, oy, "Opus 5 reviews each record against the paper",
            f"{n_ok} confirmed" + (", V_{Sn} disputed" if k > 2 else "") if k else "")


def panel_d(d, im, ox, oy, k):
    x0, cw = ox + 104, (PW - 118) / 4
    d.text((ox + 16, oy + 52), "stored", 15, GRAY)
    for j, (name, ver, _) in enumerate(MODELS):
        d.text((x0 + j * cw + cw / 2, oy + 46), name, 15, INK if j < k else FAINT, align="center")
        d.text((x0 + j * cw + cw / 2, oy + 64), ver, 15, INK if j < k else FAINT, align="center")
    for i, r in enumerate(RECORDS):
        y = oy + 92 + i * 104
        c = LEVEL_COLORS[r["charge_transition"]]
        d.rect((ox + 14, y, ox + 96, y + 94), fill="white", outline=c, width=1.4, radius=6)
        d.text((ox + 22, y + 8), sub(r["defect_notation"]), 18, INK)
        d.text((ox + 22, y + 36), f'{r["level_ev"]:.2f} eV', 16, c)
        d.text((ox + 22, y + 62), pair(r["charge_transition"]), 16, INK)
        for j, (_, _, s) in enumerate(MODELS):
            x = x0 + j * cw + 3
            shown = j < k
            d.rect((x, y, x + cw - 6, y + 94), fill="white" if shown else CARD, outline=BOXEDGE, radius=6)
            if shown:
                lv = [l for l in CHECK[s] if abs(float(l["energy_ev"]) - r["level_ev"]) <= 0.01][0]
                d.text((x + 8, y + 8), sub(lv["defect"]), 16, INK)
                d.text((x + 8, y + 36), f'{float(lv["energy_ev"]):.2f}', 16, INK)
                d.text((x + 8, y + 62), pair(lv["charge_pair"]), 16, INK)
                tick(d, x + cw - 26, y + 66)
    caption(d, ox, oy, "four models read passages of the paper, no stored values",
            "no model disagrees on any field" if k == len(MODELS) else "")


def panel_e(d, im, ox, oy, k):
    left, right, top, bot, emax = ox + 76, ox + 210, oy + 74, oy + PH - 78, 0.6
    d.rect((left, oy + 46, ox + PW - 14, top), fill="#e9ebee", radius=3)
    d.text((left + 10, oy + 50), "conduction band", 15, GRAY)
    ey = lambda e: top + (bot - top) * e / emax
    d.line([(left, top), (left, bot)], fill=FAINT, width=1)
    for e in (0, 0.2, 0.4, 0.6):
        d.line([(left - 5, ey(e)), (left, ey(e))], fill=FAINT, width=1)
        d.text((left - 9, ey(e) - 9), f"{e:.1f}", 15, GRAY, align="right")
    d.vtext(im, (ox + 26, (top + bot) / 2), "energy below the CBM (eV)", 15, GRAY)
    f = k / 12
    for r in RECORDS if k else []:
        c = LEVEL_COLORS[r["charge_transition"]]
        e = r["level_ev"] * f
        d.line([(left + 8, ey(e)), (right, ey(e))], fill=c, width=3)
        dy = -21 if r["charge_transition"] == "0/-1" else 3
        d.text((right + 8, ey(e) + dy), f'({pair(r["charge_transition"])})  {e:.2f} eV', 16, c)
    caption(d, ox, oy, "V_{I} in MAPb_{0.5}Sn_{0.5}I_{3}, HSE + SOC (α = 0.30)",
            "both levels enter the database" if k == 12 else "")


def panel_f(d, im, ox, oy, k):
    f = k / 12
    y = oy + 48
    for n, what, c in TOTALS:
        v = round(int(n.replace(",", "")) * f)
        x = d.text((ox + 14, y), ("−" if c == CORAL else "") + f"{v:,}", 28, c) + 8 if k else ox + 14
        d.text((x, y + 10), what, 16, GRAY if k else FAINT)
        bw = (PW - 28) * int(n.replace(",", "")) / 32731 * f
        d.rect((ox + 14, y + 40, ox + PW - 14, y + 52), fill="#eceef1", radius=6)
        if v:
            d.rect((ox + 14, y + 40, ox + 14 + max(bw, 6), y + 52), fill=c, radius=6)
        y += 70
    d.text((ox + 14, y + 4), "from 1,256 papers on 446 semiconductors", 16, INK)
    d.text((ox + 14, y + 28), "defectleveldb.defect-informatics.org", 16, BLUE)
    caption(d, ox, oy, "the same steps for every paper", "32,118 levels, 1,712 of them experimental" if k == 12 else "")


PANELS = [("a", "the paper", panel_a, 3, "paper"), ("b", "Opus 5 collects", panel_b, len(JSON_CUTS), "collect"),
          ("c", "Opus 5 reviews", panel_c, len(ROWS), "review"), ("d", "four models check", panel_d, len(MODELS), "check"),
          ("e", "the stored levels", panel_e, 12, "levels"), ("f", "the database", panel_f, 12, "database")]
STEP_MS = {"a": 800, "b": 70, "c": 900, "d": 750, "e": 80, "f": 80}
HOLD_MS = {"a": 1500, "b": 1500, "c": 1600, "d": 1600, "e": 1500, "f": 3500}


def tint(color, a):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(round(255 - (255 - v) * a) for v in (r, g, b))


def render(states, active):
    im = Image.new("RGB", (round(W * S), round(H * S)), "white")
    d = Draw(im)
    d.text((M, 18), "DefectLevelDB on one open-access paper", 28, INK)
    d.text((W - M, 26), "collect, review, check, store", 18, GRAY, align="right")
    for (letter, title, draw, _, _), (ox, oy), k, i in zip(PANELS, BOXES, states, range(6)):
        on = i == active
        d.rect((ox, oy, ox + PW, oy + PH), fill=CARD, outline=ACTIVE if on else EDGE, width=2.4 if on else 1, radius=10)
        x = d.text((ox + 14, oy + 10), letter, 24, INK)
        d.text((x + 6, oy + 12), title, 21, INK)
        draw(d, im, ox, oy, k)
    return im


def palette_image():
    """Fixed palette: every ink blended into white and into the card colour, so rare hues keep their slots."""
    cols = []
    for c in INKS:
        rgb = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        for bg in ((255, 255, 255), (246, 247, 249)):
            for t in range(10):
                a = t / 9
                cols.append(tuple(round(bg[j] + (rgb[j] - bg[j]) * a) for j in range(3)))
    for c in ("#e9ebee", "#eceef1"):
        cols.append(tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)))
    for c in (GREEN, CORAL, BLUE, PURPLE, ORANGE, PINK, TEAL):
        cols += [tuple(int(tint(c, a)[i:i + 2], 16) for i in (1, 3, 5)) for a in (0.15, 0.18)]
    cols = list(dict.fromkeys(cols))[:256]
    flat = [v for c in cols for v in c] + [0] * (768 - 3 * len(cols))
    pal = Image.new("P", (1, 1))
    pal.putpalette(flat)
    return pal


def save_gif(path, frames):
    frames[0][0].save(path, save_all=True, append_images=[im for im, _ in frames[1:]],
                      duration=[ms for _, ms in frames], loop=0, optimize=False, disposal=1)


if __name__ == "__main__":
    pal = palette_image()
    q = lambda im: im.quantize(palette=pal, dither=Image.Dither.NONE)
    frames, segments = [], []
    states = [0] * 6
    frames.append((q(render(states, 0)), 600))
    for i, (letter, _, _, steps, _) in enumerate(PANELS):
        start = len(frames)
        for k in range(1, steps + 1):
            states[i] = k
            frames.append((q(render(states, i)), HOLD_MS[letter] if k == steps else STEP_MS[letter]))
        segments.append((start, len(frames)))
    frames[-1] = (frames[-1][0], HOLD_MS["f"])
    (OUT / "parts").mkdir(exist_ok=True)
    for old in (OUT / "parts").glob("*"):
        old.unlink()
    for (letter, _, _, _, name), (ox, oy), (a, b) in zip(PANELS, BOXES, segments):
        box = tuple(round(v * S) for v in (ox - 4, oy - 4, ox + PW + 4, oy + PH + 4))
        save_gif(OUT / "parts" / f"{letter}_{name}.gif", [(frames[a - 1][0].crop(box), 600)] + [(im.crop(box), ms) for im, ms in frames[a:b]])
    save_gif(OUT / "defectleveldb.gif", frames)
