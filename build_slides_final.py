"""Final Topic 3 deck: template THEME only (gradient bg, purple palette, Garet),
original 13-slide content unchanged, NO stock photos — only verified result figures.
Clean custom layouts on the template's 20x11.25 canvas, generous text boxes.
Output replaces slides/T3_Bagging_RandomForests_ExtraTrees.pptx
"""
import copy, os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(BASE, "slides", "Black Purple and White Futuristic Deep Learning Presentation.pptx")
FIG = os.path.join(BASE, "figures")
OUT = os.path.join(BASE, "slides", "T3_Bagging_RandomForests_ExtraTrees.pptx")

WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)
LAV = RGBColor(0xC4, 0xB5, 0xFD)
GREY = RGBColor(0xB9, 0xBE, 0xC9)
PANEL = RGBColor(0x1B, 0x1A, 0x21)
PANEL2 = RGBColor(0x24, 0x23, 0x2C)
FONT = "Garet"

prs = Presentation(TPL)


def duplicate_slide(src_idx):
    src = prs.slides[src_idx]
    dest = prs.slides.add_slide(src.slide_layout)
    for sh in list(dest.shapes):
        sh._element.getparent().remove(sh._element)
    relmap = {}
    for rId, rel in list(src.part.rels.items()):
        if rel.reltype.endswith("slideLayout") or rel.is_external:
            continue
        try:
            relmap[rId] = dest.part.relate_to(rel.target_part, rel.reltype)
        except Exception:
            relmap[rId] = rId
    src_cSld = src._element.find(qn("p:cSld"))
    dest_cSld = dest._element.find(qn("p:cSld"))
    bg = src_cSld.find(qn("p:bg")) if src_cSld is not None else None
    if bg is not None:
        dest_cSld.insert(0, copy.deepcopy(bg))
    for child in list(src.shapes._spTree)[2:]:
        nc = copy.deepcopy(child)
        for el in nc.iter():
            for k, v in list(el.attrib.items()):
                if v in relmap:
                    el.set(k, relmap[v])
        dest.shapes._spTree.append(nc)
    return dest


def blank():
    """A clean slide carrying only the template gradient background."""
    s = duplicate_slide(1)
    for sh in list(s.shapes):
        sh._element.getparent().remove(sh._element)
    return s


def rect(s, x, y, w, h, fill, line=None, rounded=False, adj=0.06):
    shp_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = s.shapes.add_shape(shp_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try: sh.adjustments[0] = adj
        except Exception: pass
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(1.5)
    sh.shadow.inherit = False
    return sh


def tb(s, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.1, space_after=8):
    """paras: list of paragraphs; each is list of (text, size, bold, color)."""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        for text, size, bold, color in runs:
            r = p.add_run(); r.text = text
            r.font.name = FONT; r.font.size = Pt(size)
            r.font.bold = bold; r.font.color.rgb = color
    return box


def bullets(s, x, y, w, h, items, size=27, gap=14):
    paras = []
    for head, rest in items:
        runs = [("▸  ", size, True, PURPLE)]
        if head:
            runs.append((head + " ", size, True, WHITE))
        runs.append((rest, size, False, WHITE))
        paras.append(runs)
    return tb(s, x, y, w, h, paras, spacing=1.12, space_after=gap)


def header(s, kicker, title, n=""):
    rect(s, 1.1, 0.62, 0.32, 0.32, PURPLE)
    tb(s, 1.6, 0.52, 14, 0.5, [[(kicker.upper(), 20, True, LAV)]])
    tb(s, 1.1, 1.05, 17.8, 1.35, [[(title, 56, True, WHITE)]])
    rect(s, 1.13, 2.28, 3.2, 0.09, PURPLE)
    if n:
        tb(s, 18.4, 0.55, 0.6, 0.5, [[(n, 20, True, GREY)]], align=PP_ALIGN.RIGHT)


def footer(s):
    tb(s, 1.1, 10.62, 15, 0.4, [[("Topic 3 · Bagging — Random Forests & Extra Trees · M1 IA 2026–2027", 14, False, GREY)]])


def fig_card(s, filename, x, y, w, h, pad=0.22):
    rect(s, x, y, w, h, WHITE, rounded=True, adj=0.04)
    path = os.path.join(FIG, filename)
    # Trim near-white margins so the actual plot fills the card (figures are on white).
    import tempfile
    img = Image.open(path).convert("RGB")
    gray = img.convert("L")
    mask = gray.point(lambda v: 255 if v < 248 else 0)
    bbox = mask.getbbox()
    if bbox:
        m = 12
        bbox = (max(0, bbox[0] - m), max(0, bbox[1] - m),
                min(img.width, bbox[2] + m), min(img.height, bbox[3] + m))
        img = img.crop(bbox)
    tmp = os.path.join(tempfile.gettempdir(), "trim_" + filename)
    img.save(tmp)
    iw, ih = img.size
    scale = min((w - 2 * pad) / iw, (h - 2 * pad) / ih)
    pw, ph = iw * scale, ih * scale
    s.shapes.add_picture(tmp, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def def_table(s, x, y, col_ws, row_h, rows, size=23):
    total_w = sum(col_ws)
    for i, row in enumerate(rows):
        cy = y + i * row_h
        cx = x
        fill = PURPLE if i == 0 else (PANEL2 if i % 2 else PANEL)
        for j, val in enumerate(row):
            rect(s, cx, cy, col_ws[j], row_h, fill)
            color = WHITE
            tb(s, cx + 0.2, cy, col_ws[j] - 0.4, row_h, [[(str(val), size, i == 0, color)]],
               align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
            cx += col_ws[j]
    return total_w


# --------------------------------------------------------------- 1 TITLE
s = blank()
rect(s, 0, 10.05, 20, 0.14, PURPLE)
tb(s, 1.1, 0.7, 17, 0.55, [[("MACHINE LEARNING · GROUP PROJECT (M1 IA)", 22, True, LAV)]])
tb(s, 1.1, 1.65, 17.8, 2.9, [
    [("Topic 3 — Ensemble Techniques", 60, True, WHITE)],
    [("Bagging: Random Forests & Extra Trees", 60, True, WHITE)],
], spacing=1.08, space_after=6)
tb(s, 1.1, 5.05, 17.5, 1.2, [
    [("“The wisdom of the crowd”: how averaging many unstable trees turns noise into stability.", 30, False, GREY)],
], spacing=1.15)
tb(s, 1.1, 6.9, 17.5, 1.6, [
    [("Group members:  ", 26, True, LAV), ("Abdelaziz Mouaici · Zekhref Aimene", 26, False, WHITE)],
    [("Hadj Djilani Abderahman · Mohammed Hacene Youcef", 26, False, WHITE)],
], spacing=1.2, space_after=6)
tb(s, 1.1, 9.15, 17.5, 0.5, [
    [("University Djilali Bounaama — Khemis Miliana  ·  Academic year 2026–2027  ·  10–12 min presentation", 20, False, GREY)],
])

# --------------------------------------------------------------- 2 ROADMAP
s = blank(); header(s, "Roadmap", "One question drives the whole talk", "2"); footer(s)
bullets(s, 1.1, 2.9, 11.2, 6.5, [
    ("1 · Concepts —", "why is one decision tree unstable? Bootstrap sampling, variance reduction, OOB error, and decorrelation via random features."),
    ("2 · Demo —", "single tree vs Bagging / Random Forest / Extra Trees on noisy data: smoother boundaries, measured variance, real datasets."),
    ("3 · Real world —", "remote sensing maps and bioinformatics pipelines that still run on bagging today, with recent research."),
], size=28, gap=20)
rect(s, 13.0, 2.8, 5.9, 5.6, PANEL, line=PURPLE, rounded=True)
tb(s, 13.5, 3.1, 5.0, 5.0, [
    [("Our headline result", 26, True, LAV)],
    [("Noisy data, 300-tree ensembles", 21, False, GREY)],
    [("Single tree        80.0%", 25, False, WHITE)],
    [("Bagging              85.7%", 25, False, WHITE)],
    [("Random Forest    87.0%", 25, True, WHITE)],
    [("Extra Trees        85.5%", 25, False, WHITE)],
    [("Prediction variance ÷ 5.6", 25, True, PURPLE)],
], spacing=1.25, space_after=10)

# --------------------------------------------------------------- 3 WHY TREES FAIL
s = blank(); header(s, "Core concepts · 1 of 3", "A deep tree: right idea, wrong stability", "3"); footer(s)
bullets(s, 1.1, 2.75, 17.8, 3.2, [
    ("High variance —", "a deep tree fits the training signal AND the noise in it. Change a few rows and the whole tree changes."),
    ("Low bias —", "it can represent almost any boundary, so the problem is not the average prediction… it is the swing around that average."),
    ("Bagging’s bet —", "train many trees on different resampled datasets and average."),
], size=28, gap=16)
for i, (t, b, c) in enumerate([
        ("Tree A", "memorises these\nnoisy points", PURPLE),
        ("Tree B", "memorises a different\nset of noise", LAV),
        ("… 300 trees", "random errors cancel out;\nthe signal stays", WHITE)]):
    x = 1.1 + i * 6.05
    rect(s, x, 6.35, 5.55, 2.5, PANEL, line=c, rounded=True)
    tb(s, x + 0.3, 6.6, 5.0, 0.6, [[(t, 30, True, c)]], align=PP_ALIGN.CENTER)
    tb(s, x + 0.3, 7.4, 5.0, 1.2, [[(ln, 24, False, WHITE)] for ln in b.split("\n")], align=PP_ALIGN.CENTER, spacing=1.15)
tb(s, 1.1, 9.35, 17.8, 0.6, [[("Averaging independent errors shrinks variance — it cannot create signal that is not there.", 24, True, LAV)]], align=PP_ALIGN.CENTER)

# --------------------------------------------------------------- 4 BOOTSTRAP
s = blank(); header(s, "Core concepts · 2 of 3", "Bootstrap: every tree sees a different dataset", "4"); footer(s)
fig_card(s, "fig_bootstrap.png", 1.1, 3.1, 10.6, 4.6)
tb(s, 1.1, 8.0, 10.6, 0.9, [[("Bootstrap sampling with replacement (n = 1,000) — repeated rows are expected.", 21, False, GREY)]], spacing=1.15)
bullets(s, 12.4, 3.0, 6.5, 5.2, [
    ("Draw n rows WITH replacement", "from the n training rows."),
    ("≈ 63.2% unique rows", "per tree — the rest are repeats."),
    ("≈ 36.8% left out", "(1 − e⁻¹) — these are out-of-bag rows."),
    ("Free validation set —", "each tree is tested on rows it never saw."),
], size=26, gap=18)
tb(s, 1.1, 9.55, 17.8, 0.6, [[("Our check (n = 1,000): 63.7% unique, 36.3% OOB — theory says 63.2% / 36.8%.", 24, True, LAV)]])

# --------------------------------------------------------------- 5 THREE FLAVOURS
s = blank(); header(s, "Core concepts · 3 of 3", "Bagging → Random Forest → Extra Trees", "5"); footer(s)
bullets(s, 1.1, 2.8, 17.8, 3.4, [
    ("Bagging —", "bootstrap rows only. Every tree may still split on the same dominant feature first."),
    ("Random Forest —", "also sample a random subset of features at EACH split (max_features, default √p) → decorrelated trees → averaging works far better. (Breiman, 2001)"),
    ("Extra Trees —", "also pick RANDOM split thresholds → even more diversity, faster training. (Geurts et al., 2006)"),
], size=28, gap=18)
def_table(s, 2.5, 6.9, [3.4, 3.4, 4.4, 3.6], 0.78, [
    ["", "Bootstrap rows?", "Random features / split?", "Random thresholds?"],
    ["Bagging", "✓", "✗", "✗"],
    ["Random Forest", "✓", "✓", "✗  (best split)"],
    ["Extra Trees", "optional", "✓", "✓"],
], size=24)

# --------------------------------------------------------------- 6 DEMO SETUP + TABLE
s = blank(); header(s, "Practical demo · 1 of 3", "Noisy moons: one tree vs the ensembles", "6"); footer(s)
bullets(s, 1.1, 2.9, 8.6, 4.6, [
    ("Data —", "2,000 points, two moons, 30% overlap + 5% flipped labels (label noise)."),
    ("Models —", "1 tree vs 300-tree Bagging / Random Forest / Extra Trees, same split."),
    ("Watch —", "not just accuracy: the shape of the decision boundary."),
], size=27, gap=18)
def_table(s, 10.3, 3.0, [5.4, 3.2], 0.82, [
    ["Model", "Test accuracy"],
    ["Decision Tree (single)", "0.800"],
    ["Bagging", "0.857"],
    ["Extra Trees", "0.855"],
    ["Random Forest", "0.870"],
    ["RF (max_depth = 6)", "0.870"],
], size=24)
rect(s, 1.1, 8.15, 17.8, 1.7, PANEL, line=PURPLE, rounded=True)
tb(s, 1.6, 8.45, 16.9, 1.2, [[("Accuracy rises by ~7 points — but the real story is stability. A tree that memorises noise draws hundreds of tiny rectangles; an ensemble draws one smooth boundary. Next slide proves it visually.", 26, False, WHITE)]], spacing=1.2)

# --------------------------------------------------------------- 7 BOUNDARIES
s = blank(); header(s, "Practical demo · 2 of 3", "Smoother boundaries = noise averaged away", "7"); footer(s)
fig_card(s, "fig_decision_boundaries.png", 1.1, 2.75, 17.8, 6.1)
tb(s, 1.1, 9.35, 17.8, 0.6, [[("Single tree: jagged, overfitted to flipped labels  ·  Random Forest / Extra Trees: one smooth curve.", 24, True, LAV)]], align=PP_ALIGN.CENTER)

# --------------------------------------------------------------- 8 VARIANCE
s = blank(); header(s, "Practical demo · 3 of 3", "Variance reduction, measured directly", "8"); footer(s)
fig_card(s, "fig_variance.png", 1.1, 3.0, 10.8, 5.4)
bullets(s, 12.6, 3.1, 6.3, 5.0, [
    ("10 training sets,", "1 fixed test set."),
    ("Tree —", "mean prediction variance = 0.086"),
    ("Forest —", "0.015 — 5.6× lower"),
    ("Accuracy spread —", "also halved (±0.016 → ±0.009)"),
], size=27, gap=20)
tb(s, 1.1, 9.35, 17.8, 0.6, [[("Same test points, new training data: the tree’s answer swings; the forest’s barely moves.", 24, True, LAV)]])

# --------------------------------------------------------------- 9 OOB
s = blank(); header(s, "Core concept in action", "OOB error: validation without holding out data", "9"); footer(s)
fig_card(s, "fig_oob.png", 1.1, 3.0, 10.4, 5.6)
bullets(s, 12.2, 3.0, 6.7, 6.2, [
    ("Each tree votes", "only on its ~37% OOB rows."),
    ("OOB score", "tracks held-out test accuracy closely (0.904 vs 0.910)."),
    ("More trees", "→ curves converge and stabilise. Forests do not overfit by adding trees."),
    ("Caveat —", "Extra Trees needs bootstrap=True for OOB (default is False)."),
], size=26, gap=18)

# --------------------------------------------------------------- 10 REAL DATA
s = blank(); header(s, "Same comparison, real data", "Stratified 5-fold CV: the gap is even bigger", "10"); footer(s)
fig_card(s, "fig_cv_comparison.png", 1.1, 3.0, 10.8, 5.4)
def_table(s, 12.5, 3.1, [3.0, 3.4], 0.82, [
    ["Dataset", "Tree → Best"],
    ["Wine (178×13)", "0.893 → 0.989"],
    ["Breast cancer", "0.910 → 0.965"],
    ["Digits (1797×64)", "0.855 → 0.981"],
], size=22)
bullets(s, 12.5, 7.1, 6.4, 2.4, [
    ("+9 to +13 points", "on every real dataset."),
    ("Bonus —", "forests also rank feature importance for free (next slide)."),
], size=25, gap=14)

# --------------------------------------------------------------- 11 FEATURES + MAX_FEATURES
s = blank(); header(s, "Practical demo · bonus", "Two free gifts: importance + decorrelation", "11"); footer(s)
fig_card(s, "fig_feature_importance.png", 1.1, 3.3, 9.2, 5.2)
bullets(s, 10.9, 3.0, 8.0, 6.4, [
    ("Feature importance —", "the Wine forest (100% test acc.) ranks color_intensity / proline / flavanoids highest — interpretable, no extra model needed."),
    ("max_features sweep —", "restricting features per split costs ~nothing (0.889 @√p vs 0.890 with all features) yet decorrelates the trees."),
    ("Lesson —", "pay almost nothing, buy robustness insurance."),
], size=27, gap=20)

# --------------------------------------------------------------- 12 REAL WORLD
s = blank(); header(s, "Real-world & research", "Where bagging runs today", "12"); footer(s)
for x, title, items in [
    (1.1, "Remote sensing / satellite imagery", [
        ("Land-cover mapping —", "RF is a default classifier (no scaling, handles noisy spectral bands)."),
        ("Belgiu & Drăguţ (2016) —", "the standard review: RF matches/beats SVM & neural nets."),
        ("Operational use —", "deforestation alerts, crop & flood mapping in Google Earth Engine."),
    ]),
    (10.25, "Bioinformatics", [
        ("Gene-expression classification —", "cancer subtypes with p ≫ n (thousands of genes, hundreds of patients)."),
        ("Biomarker selection —", "importance ranking finds candidate genes."),
        ("Extra Trees —", "popular in genomics: random splits scale, less feature bias."),
    ]),
]:
    rect(s, x, 2.8, 8.65, 5.9, PANEL, line=PURPLE, rounded=True)
    tb(s, x + 0.5, 3.1, 7.7, 0.7, [[(title, 30, True, LAV)]])
    bullets(s, x + 0.5, 4.05, 7.7, 4.4, items, size=24, gap=16)
rect(s, 1.1, 8.95, 17.8, 1.5, PANEL2, rounded=True)
tb(s, 1.6, 9.18, 16.9, 1.1, [[("Why it survives: tree ensembles still dominate tabular data (Grinsztajn et al., NeurIPS 2022) — parallel, no learning-rate tuning, OOB validation built in.", 23, True, WHITE)]], spacing=1.15)

# --------------------------------------------------------------- 13 CONCLUSION
s = blank()
rect(s, 0, 0, 20, 0.14, PURPLE)
tb(s, 1.1, 0.7, 17, 0.55, [[("CONCLUSION", 22, True, LAV)]])
tb(s, 1.1, 1.45, 18, 2.2, [
    [("One unstable learner + bootstrap + averaging", 54, True, WHITE)],
    [("= a stable, strong model", 54, True, WHITE)],
], spacing=1.08, space_after=2)
bullets(s, 1.1, 4.3, 17.8, 3.0, [
    ("Variance is the enemy, averaging is the cure —", "if the trees’ errors are independent."),
    ("Decorrelate first —", "random features per split make the averaging actually work."),
    ("OOB gives validation for free —", "and a 2001 idea still maps satellites and reads genomes today."),
], size=28, gap=16)
tb(s, 1.1, 7.9, 17.8, 1.2, [
    [("References: Breiman (2001) · Geurts, Ernst & Wehenkel (2006) · Belgiu & Drăguţ (2016) · Grinsztajn et al. (2022)", 21, False, GREY)],
    [("Code: 03_Bagging_RandomForest_ExtraTrees.ipynb · bagging_random_forest_demo.py · github.com/AzizSeiji/Machine-Learning-Project-M1-AI", 21, False, GREY)],
], spacing=1.25, space_after=4)
tb(s, 1.1, 9.6, 17.8, 0.8, [[("Questions?", 40, True, PURPLE)]])

# ---------------------------------------------------------------- save: drop template originals
sldIdLst = prs.slides._sldIdLst
for el in list(sldIdLst)[:10]:
    sldIdLst.remove(el)
prs.core_properties.title = "Topic 3 — Bagging (Random Forests & Extra Trees) · M1 IA"
prs.core_properties.author = "Abdelaziz Mouaici, Zekhref Aimene, Hadj Djilani Abderahman, Mohammed Hacene Youcef"
prs.save(OUT)
print("wrote", OUT, "| slides:", len(prs.slides._sldIdLst))
