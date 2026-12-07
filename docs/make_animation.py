"""Draw the README animation from the files in this repository: one GIF that plays the five
parts in order (docs/defectleveldb.gif) and each part on its own (docs/parts/).

Usage (from the repository root):  python docs/make_animation.py [scale]   (default scale 4)
Needs Pillow. Fonts: Arial and Menlo if present, otherwise DejaVu.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
S = int(sys.argv[1]) if len(sys.argv) > 1 else 4   # pixels per layout unit
W, H = 1200, 720                                  # layout units
INK, GRAY, LINE, BOX, BLUE, TEAL, CORAL = "#1a1a1a", "#5f6368", "#b8bcc6", "#f2f3f5", "#2c5d8a", "#1f7a6d", "#c0504d"


def font(size, bold=False, mono=False):
    names = (["Menlo.ttc", "DejaVuSansMono.ttf"] if mono else
             ["Arial Bold.ttf", "DejaVuSans-Bold.ttf"] if bold else ["Arial.ttf", "DejaVuSans.ttf"])
    for name in names:
        for folder in ("/System/Library/Fonts/Supplemental/", "/System/Library/Fonts/", "/usr/share/fonts/truetype/dejavu/", ""):
            try:
                return ImageFont.truetype(folder + name, size * S)
            except OSError:
                pass
    return ImageFont.load_default()


F = {"title": font(30, True), "sub": font(23), "head": font(23), "body": font(20), "small": font(17),
     "mono": font(17, mono=True), "big": font(30)}


def read_json(text):
    text = re.sub(r"^```(json)?|```$", "", text.strip()).strip()
    return json.loads(text)


class Draw:
    """ImageDraw in layout units: every coordinate and width is multiplied by S."""

    def __init__(self, im):
        self.d = ImageDraw.Draw(im)

    def text(self, xy, text, **kw):
        self.d.text((xy[0] * S, xy[1] * S), text, **kw)

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S)

    def rounded_rectangle(self, xy, radius, fill, outline, width):
        self.d.rounded_rectangle([v * S for v in xy], radius=radius * S, fill=fill, outline=outline, width=width * S)

    def textlength(self, text, font):
        return self.d.textlength(text, font=font) / S


def frame(subtitle):
    im = Image.new("RGB", (W * S, H * S), "white")
    d = Draw(im)
    d.text((32, 26), "DefectLevelDB", font=F["title"], fill=INK)
    d.text((W - 32, 30), subtitle, font=F["sub"], fill=GRAY, anchor="ra")
    d.line([(32, 78), (W - 32, 78)], fill=LINE, width=2)
    return im, d


def wrap(d, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def box(d, xy, fill=BOX, outline=LINE):
    d.rounded_rectangle(xy, radius=8, fill=fill, outline=outline, width=2)


def chain(d, y, labels, active=None):
    x = 32
    for i, label in enumerate(labels):
        w = d.textlength(label, font=F["body"]) + 36
        box(d, (x, y, x + w, y + 50), fill="#eef3f8" if i == active else "white", outline=BLUE if i == active else LINE)
        d.text((x + 18, y + 13), label, font=F["body"], fill=INK)
        x += w
        if i < len(labels) - 1:
            d.text((x + 14, y + 12), "→", font=F["body"], fill=GRAY)
            x += 50


STEPS = ["1  Paper", "2  Opus 5 collects", "3  Opus 5 reviews", "4  Four models check", "5  Database"]
PAPER = "The dynamic adsorption affinity of ligands is a surrogate for the passivation of surface defects"
QUOTE = "VI defects on the subsurface became deep with (0/1+) and (0/1−) CTLs located at 0.38 eV and 0.32 eV below the CBM"
CH = lambda s: s.replace("-", "−")


def part1():
    im, d = frame("One open-access paper in, defect levels out")
    d.text((32, 104), "Paper", font=F["head"], fill=INK)
    box(d, (32, 140, 560, 470))
    y = 156
    for line in wrap(d, PAPER, F["body"], 495):
        d.text((50, y), line, font=F["body"], fill=INK)
        y += 28
    d.text((50, y + 6), "Nature Communications (2024), CC BY 4.0", font=F["small"], fill=GRAY)
    d.text((50, y + 30), "doi.org/10.1038/s41467-024-46368-8", font=F["small"], fill=GRAY)
    y += 72
    d.text((50, y), "The sentence that holds the levels:", font=F["small"], fill=GRAY)
    y += 28
    for line in wrap(d, "“" + QUOTE + "”", F["body"], 495):
        d.text((50, y), line, font=F["body"], fill=BLUE)
        y += 28
    d.text((600, 104), "Prompts sent", font=F["head"], fill=INK)
    sizes = {p: len((ROOT / "prompts" / f"{p}_prompt.txt").read_text()) for p in ("collect", "review", "check")}
    rows = [("Collection", "rules, record schema and the full paper text", sizes["collect"], "Opus 5"),
            ("Review", "the same text plus the collected records", sizes["review"], "Opus 5"),
            ("Check", "title, DOI and excerpts, no stored values", sizes["check"], "4 models")]
    y = 140
    for name, what, n, model in rows:
        box(d, (600, y, W - 32, y + 98))
        d.text((618, y + 12), name, font=F["body"], fill=INK)
        d.text((W - 50, y + 12), model, font=F["body"], fill=BLUE, anchor="ra")
        d.text((618, y + 42), what, font=F["small"], fill=GRAY)
        d.text((618, y + 66), f"{n:,} characters", font=F["small"], fill=GRAY)
        y += 110
    chain(d, 640, STEPS, active=0)
    return [(im, 3500)]


def part2():
    rows = [r for p in read_json((ROOT / "stored_answers" / "collect_answer.txt").read_text()) for r in p["rows"]]
    keys = ["compound", "defect_notation", "level_ev", "reference_edge", "charge_transition", "method"]
    blocks = []
    for r in rows:
        body = ",\n".join(f'  "{k}": {json.dumps(r[k], ensure_ascii=False)}' for k in keys)
        blocks.append("{\n" + body + "\n}")
    text = ",\n".join(blocks)
    ends = [len(",\n".join(blocks[: i + 1])) for i in range(len(blocks))]
    cuts = list(range(0, len(text), 24)) + [len(text)]
    frames, durations = [], []
    for c in cuts:
        im, d = frame("Opus 5 writes each level as a JSON record")
        d.text((32, 100), "Answer", font=F["head"], fill=INK)
        d.text((560, 104), f"{len(keys)} of {len(rows[0])} fields per record shown", font=F["small"], fill=GRAY, anchor="ra")
        shown = text[:c].split("\n")[-22:]
        for i, line in enumerate(shown):
            d.text((40, 140 + i * 21), line, font=F["mono"], fill=INK)
        d.text((620, 100), "Collected levels", font=F["head"], fill=INK)
        d.text((620, 140), "defect", font=F["small"], fill=GRAY)
        d.text((760, 140), "level (eV)", font=F["small"], fill=GRAY)
        d.text((890, 140), "edge", font=F["small"], fill=GRAY)
        d.text((990, 140), "charge", font=F["small"], fill=GRAY)
        d.line([(620, 168), (W - 32, 168)], fill=LINE, width=1)
        for i, r in enumerate(rows):
            if c >= ends[i]:
                y = 182 + i * 40
                d.text((620, y), r["defect_notation"], font=F["body"], fill=INK)
                d.text((760, y), f'{r["level_ev"]:.2f}', font=F["body"], fill=INK)
                d.text((890, y), r["reference_edge"], font=F["body"], fill=INK)
                d.text((990, y), CH(r["charge_transition"]), font=F["body"], fill=INK)
        d.text((620, 330), "Each record also keeps the quote, the method", font=F["small"], fill=GRAY)
        d.text((620, 354), "and the calculation settings of the paper.", font=F["small"], fill=GRAY)
        chain(d, 640, STEPS, active=1)
        frames.append(im)
        durations.append(70)
    durations[-1] = 2500
    return list(zip(frames, durations))


def part3():
    review = read_json((ROOT / "stored_answers" / "review_answer.txt").read_text())
    rows = [r for p in read_json((ROOT / "stored_answers" / "collect_answer.txt").read_text()) for r in p["rows"]]
    notes = {"confirm": "value, edge, charge pair and method match the text",
             "dispute": "the paper prints (0/2+) but calls V_Sn acceptor-like"}
    frames = []
    for k in range(len(rows) + 1):
        im, d = frame("Opus 5 reviews each record against the paper")
        d.text((32, 100), "Record", font=F["head"], fill=INK)
        d.text((420, 100), "Verdict", font=F["head"], fill=INK)
        for i, (r, v) in enumerate(zip(rows, review)):
            y = 150 + i * 110
            box(d, (32, y, W - 32, y + 90), fill=BOX if i >= k else "white")
            d.text((50, y + 16), f'{r["defect_notation"]}  {r["level_ev"]:.2f} eV  {r["reference_edge"]}  {CH(r["charge_transition"])}', font=F["body"], fill=INK)
            if i < k:
                ok = v["verdict"] == "confirm"
                d.text((420, y + 16), v["verdict"], font=F["body"], fill=TEAL if ok else CORAL)
                d.text((420, y + 50), notes[v["verdict"]], font=F["small"], fill=GRAY)
                d.text((W - 50, y + 16), "stored" if ok else "not stored", font=F["body"], fill=TEAL if ok else CORAL, anchor="ra")
        chain(d, 640, STEPS, active=2)
        frames.append(im)
    return list(zip(frames, [900] * len(rows) + [2500]))


def part4():
    records = json.loads((ROOT / "database_records.json").read_text())
    models = [("GPT Sol 6.1", "gpt_sol_6_1"), ("Opus 5.5", "opus_5_5"), ("Muse Spark 1.3", "muse_spark_1_3"), ("Fable 5.2", "fable_5_2")]
    levels = {m: read_json((ROOT / "stored_answers" / f"check_answer_{s}.txt").read_text())["levels"] for m, s in models}
    frames = []
    for k in range(len(models) + 1):
        im, d = frame("Four models read the excerpts without the stored values")
        d.text((32, 100), "Stored level", font=F["head"], fill=INK)
        for j, (m, _) in enumerate(models):
            d.text((300 + j * 220, 104), m, font=F["body"], fill=INK)
        for i, r in enumerate(records):
            y = 150 + i * 150
            box(d, (32, y, 270, y + 120))
            d.text((48, y + 16), r["defect_notation"], font=F["body"], fill=INK)
            d.text((48, y + 46), f'{r["level_ev"]:.2f} eV {r["reference_edge"]}', font=F["body"], fill=INK)
            d.text((48, y + 76), CH(r["charge_transition"]), font=F["body"], fill=INK)
            for j, (m, _) in enumerate(models):
                x = 300 + j * 220
                box(d, (x, y, x + 200, y + 120), fill="white" if j < k else BOX)
                if j < k:
                    lv = [l for l in levels[m] if abs(float(l["energy_ev"]) - r["level_ev"]) <= 0.01][0]
                    d.text((x + 14, y + 16), lv["defect"], font=F["body"], fill=INK)
                    d.text((x + 14, y + 46), f'{float(lv["energy_ev"]):.2f} eV {lv["edge"]}', font=F["body"], fill=INK)
                    d.text((x + 14, y + 76), CH(lv["charge_pair"]), font=F["body"], fill=INK)
                    d.text((x + 186, y + 76), "same", font=F["small"], fill=TEAL, anchor="ra")
        msg = ("Matched by energy within 0.01 eV, then defect and charge pair compared."
               if k < len(models) else "No model disagrees on any field, so both levels enter the database.")
        d.text((32, 470), msg, font=F["body"], fill=INK if k < len(models) else TEAL)
        d.text((32, 504), "A level is removed when three or more of the four models read one field differently.", font=F["small"], fill=GRAY)
        chain(d, 640, STEPS, active=3)
        frames.append(im)
    return list(zip(frames, [900] * len(models) + [2500]))


def part5():
    im, d = frame("The same two steps across the whole database")
    rows = [("32,731", "levels collected"),
            ("648", "removed: three or more of the four models read a field differently"),
            ("32,083", "levels in DefectLevelDB, from 1,264 papers on 461 semiconductors"),
            ("1,714", "of them experimental")]
    y = 120
    for i, (n, what) in enumerate(rows):
        box(d, (32, y, W - 32, y + 86), fill="#eef3f8" if i == 2 else BOX, outline=BLUE if i == 2 else LINE)
        d.text((60, y + 24), n, font=F["big"], fill=CORAL if i == 1 else INK)
        d.text((260, y + 30), what, font=F["body"], fill=INK)
        y += 112
        if i < len(rows) - 1:
            d.text((W // 2, y - 13), "↓", font=F["body"], fill=GRAY, anchor="mm")
    d.text((32, 576), "defectleveldb.defect-informatics.org/defectleveldb", font=F["body"], fill=BLUE)
    chain(d, 640, STEPS, active=4)
    return [(im, 4000)]


def save_gif(path, frames):
    ims = [im.convert("P", palette=Image.ADAPTIVE, colors=64) for im, _ in frames]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=[ms for _, ms in frames], loop=0, optimize=True)


if __name__ == "__main__":
    (OUT / "parts").mkdir(exist_ok=True)
    names = ["1_paper", "2_collect", "3_review", "4_check", "5_database"]
    every = []
    for name, part in zip(names, (part1, part2, part3, part4, part5)):
        frames = part()
        if len(frames) == 1:
            frames[0][0].save(OUT / "parts" / f"{name}.png")
        else:
            save_gif(OUT / "parts" / f"{name}.gif", frames)
        every += frames
    save_gif(OUT / "defectleveldb.gif", every)
