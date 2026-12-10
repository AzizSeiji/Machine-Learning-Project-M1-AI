"""Build presentation slides (.pptx) for Topic 3 - 13 slides, 16:9.
Uses only figures/numbers produced by bagging_random_forest_demo.py (verified run)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figures")
OUT = os.path.join(BASE, "slides", "T3_Bagging_RandomForests_ExtraTrees.pptx")

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
BLUE = RGBColor(0x4C, 0x78, 0xA8)
TEAL = RGBColor(0x1F, 0x9E, 0x8A)
LIGHT = RGBColor(0xF2, 0xF5, 0xF9)
DARK = RGBColor(0x22, 0x22, 0x22)
GREY = RGBColor(0x5A, 0x6B, 0x7D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xC0, 0x39, 0x2B)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = 13.333, 7.5


def slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb = bg; r.line.fill.background()
    return s


def box(s, x, y, w, h, fill=None, line=None):
    sh = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(1.25)
    return sh


def txt(s, x, y, w, h, text, size=20, bold=False, color=DARK, align=PP_ALIGN.LEFT,
        font="Calibri"):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln; p.alignment = align
        p.font.size = Pt(size); p.font.bold = bold; p.font.color.rgb = color; p.font.name = font
        p.space_after = Pt(4); p.line_spacing = 1.05
    return tb


def bullets(s, x, y, w, h, items, size=19, color=DARK, bullet_color=TEAL, gap=10):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, (head, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = 1.08
        r0 = p.add_run(); r0.text = "▸ "; r0.font.size = Pt(size)
        r0.font.color.rgb = bullet_color; r0.font.bold = True; r0.font.name = "Calibri"
        if head:
            r1 = p.add_run(); r1.text = head + " "
            r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = color; r1.font.name = "Calibri"
        r2 = p.add_run(); r2.text = rest
        r2.font.size = Pt(size); r2.font.color.rgb = color; r2.font.name = "Calibri"
    return tb


def header(s, kicker, title, n=""):
    box(s, 0, 0, W, 1.25, fill=NAVY)
    txt(s, 0.6, 0.12, 10, 0.4, kicker.upper(), size=13, bold=True, color=TEAL)
    txt(s, 0.6, 0.42, 11.5, 0.75, title, size=30, bold=True, color=WHITE)
    if n:
        txt(s, 12.3, 0.35, 0.7, 0.6, n, size=20, bold=True, color=GREY, align=PP_ALIGN.RIGHT)


def footer(s, text="Topic 3 · Bagging — Random Forests & Extra Trees · M1 IA 2026–2027"):
    txt(s, 0.6, 7.08, 12, 0.35, text, size=11, color=GREY)


def img(s, name, x, y, w=None, h=None):
    path = os.path.join(FIG, name)
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return s.shapes.add_picture(path, Inches(x), Inches(y), **kw)


def table_shape(s, x, y, w, rows, col_w, header_fill=NAVY, font=15):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                             Inches(w), Inches(0.42 * len(rows)))
    tbl = shp.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.text = ""
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(val)
            r.font.name = "Calibri"; r.font.size = Pt(font)
            r.font.bold = (i == 0)
            r.font.color.rgb = WHITE if i == 0 else DARK
            c.fill.solid()
            c.fill.fore_color.rgb = header_fill if i == 0 else (LIGHT if i % 2 else WHITE)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
    return shp


# ---------------------------------------------------------------- 1 TITLE
s = slide(NAVY)
box(s, 0, 5.55, W, 0.12, fill=TEAL)
txt(s, 0.9, 0.7, 11.5, 0.5, "MACHINE LEARNING · GROUP PROJECT (M1 IA)", size=16, bold=True, color=TEAL)
txt(s, 0.9, 1.35, 11.8, 2.2, "Topic 3 — Ensemble Techniques", size=44, bold=True, color=WHITE)
txt(s, 0.9, 2.35, 11.8, 1.2, "Bagging: Random Forests & Extra Trees", size=40, bold=True, color=WHITE)
txt(s, 0.9, 3.45, 11.5, 1.0,
    "“The wisdom of the crowd”: how averaging many unstable trees\nturns noise into stability", size=22, color=RGBColor(0xC9, 0xD6, 0xE8))
txt(s, 0.9, 4.9, 11.8, 0.9,
    "Group members:  Abdelaziz Mouaici  ·  Zekhref Aimene\n"
    "Hadj Djilani Abderahman  ·  Mohammed Hacene Youcef", size=18, color=WHITE)
txt(s, 0.9, 6.15, 11.5, 0.5,
    "University Djilali Bounaama — Khemis Miliana  ·  Academic year 2026–2027  ·  10–12 min presentation",
    size=15, color=GREY)

# ---------------------------------------------------------------- 2 ROADMAP
s = slide(); header(s, "Roadmap", "One question drives the whole talk", "2"); footer(s)
bullets(s, 0.7, 2.0, 7.6, 4.5, [
    ("1 · Concepts —", "why is one decision tree unstable? Bootstrap sampling, variance reduction, "
     "OOB error, and decorrelation via random features."),
    ("2 · Demo —", "single tree vs Bagging / Random Forest / Extra Trees on noisy data: "
     "smoother boundaries, measured variance, real datasets."),
    ("3 · Real world —", "remote sensing maps and bioinformatics pipelines that still run on "
     "bagging today, with recent research."),
], size=21, gap=16)
b = box(s, 8.7, 1.9, 3.9, 4.4, fill=LIGHT, line=TEAL)
txt(s, 9.0, 2.15, 3.3, 4.0,
    "Our headline result\n\n"
    "Noisy data, 300-tree ensembles\n\n"
    "Single tree      80.0%\n"
    "Bagging            85.7%\n"
    "Random Forest  87.0%\n"
    "Extra Trees      85.5%\n\n"
    "Prediction variance ÷ 5.6",
    size=19, bold=False, color=NAVY)

# ---------------------------------------------------------------- 3 WHY TREES FAIL
s = slide(); header(s, "Core concepts · 1 of 3", "A deep tree: right idea, wrong stability", "3"); footer(s)
bullets(s, 0.7, 1.8, 12.0, 2.6, [
    ("High variance —", "a deep tree fits the training signal AND the noise in it. "
     "Change a few rows and the whole tree changes."),
    ("Low bias —", "it can represent almost any boundary, so the problem is not the average "
     "prediction… it is the swing around that average."),
    ("Bagging’s bet —", "train many trees on different resampled datasets and average."),
], size=21, gap=14)
cards = [
    ("Tree A", "memorises\nthese noisy\npoints", RED),
    ("Tree B", "memorises\na different\nset of noise", BLUE),
    ("… 300 trees", "random errors\ncancel out;\nthe signal stays", TEAL),
]
for i, (t, btxt, c) in enumerate(cards):
    x = 0.9 + i * 4.15
    box(s, x, 4.45, 3.55, 1.95, fill=LIGHT, line=c)
    txt(s, x + 0.25, 4.6, 3.1, 0.5, t, size=22, bold=True, color=c, align=PP_ALIGN.CENTER)
    txt(s, x + 0.25, 5.2, 3.1, 1.1, btxt, size=18, color=DARK, align=PP_ALIGN.CENTER)
txt(s, 0.7, 6.6, 12, 0.4, "Averaging independent errors shrinks variance — it cannot create signal that is not there.",
    size=17, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 4 BOOTSTRAP
s = slide(); header(s, "Core concepts · 2 of 3", "Bootstrap: every tree sees a different dataset", "4"); footer(s)
img(s, "fig_bootstrap.png", 0.6, 1.7, w=7.4)
bullets(s, 8.4, 1.9, 4.3, 4.8, [
    ("Draw n rows WITH replacement", "from the n training rows."),
    ("≈ 63.2% unique rows", "per tree — the rest are repeats."),
    ("≈ 36.8% left out", "(1 − e⁻¹) — these are out-of-bag rows."),
    ("Free validation set", "each tree is tested on rows it never saw."),
], size=19, gap=12)
txt(s, 0.7, 6.55, 12, 0.4, "Our check (n = 1,000): 63.7% unique, 36.3% OOB — theory says 63.2% / 36.8%.",
    size=16, bold=True, color=NAVY)

# ---------------------------------------------------------------- 5 THREE FLAVOURS
s = slide(); header(s, "Core concepts · 3 of 3", "Bagging → Random Forest → Extra Trees", "5"); footer(s)
bullets(s, 0.7, 1.7, 7.2, 3.2, [
    ("Bagging —", "bootstrap rows only. Every tree may still split on the same dominant feature first."),
    ("Random Forest —", "also sample a random subset of features at EACH split (max_features, "
     "default √p) → decorrelated trees → averaging works far better. (Breiman, 2001)"),
    ("Extra Trees —", "also pick RANDOM split thresholds → even more diversity, faster training. "
     "(Geurts et al., 2006)"),
], size=20, gap=14)
table_shape(s, 0.7, 5.05, 12.0, [
    ["", "Bootstrap rows?", "Random features / split?", "Random thresholds?"],
    ["Bagging", "✓", "✗", "✗"],
    ["Random Forest", "✓", "✓", "✗  (best split)"],
    ["Extra Trees", "optional", "✓", "✓"],
], col_w=[2.6, 3.0, 3.9, 2.5], font=17)

# ---------------------------------------------------------------- 6 DEMO SETUP + TABLE
s = slide(); header(s, "Practical demo · 1 of 3", "Noisy moons: one tree vs the ensembles", "6"); footer(s)
bullets(s, 0.7, 1.7, 5.6, 3.4, [
    ("Data —", "2,000 points, two moons, 30% overlap + 5% flipped labels (label noise)."),
    ("Models —", "1 tree vs 300-tree Bagging / Random Forest / Extra Trees, same split."),
    ("Watch —", "not just accuracy: the shape of the decision boundary."),
], size=19, gap=12)
table_shape(s, 6.9, 1.85, 5.8, [
    ["Model", "Test accuracy"],
    ["Decision Tree (single)", "0.800"],
    ["Bagging", "0.857"],
    ["Extra Trees", "0.855"],
    ["Random Forest", "0.870"],
    ["RF (max_depth = 6)", "0.870"],
], col_w=[3.6, 2.2], font=17)
txt(s, 0.7, 5.35, 12, 1.2,
    "Accuracy rises by ~7 points — but the real story is stability. A tree that memorises noise "
    "draws 100s of tiny rectangles; an ensemble draws one smooth boundary. Next slide proves it visually.",
    size=19, color=NAVY)

# ---------------------------------------------------------------- 7 BOUNDARIES
s = slide(); header(s, "Practical demo · 2 of 3", "Smoother boundaries = noise averaged away", "7"); footer(s)
img(s, "fig_decision_boundaries.png", 0.55, 1.55, w=12.2)
txt(s, 0.7, 6.55, 12, 0.4,
    "Single tree: jagged, overfitted to flipped labels  ·  Random Forest / Extra Trees: one smooth curve.",
    size=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 8 VARIANCE
s = slide(); header(s, "Practical demo · 3 of 3", "Variance reduction, measured directly", "8"); footer(s)
img(s, "fig_variance.png", 0.6, 1.65, w=7.6)
bullets(s, 8.6, 1.9, 4.1, 4.2, [
    ("10 training sets,", "1 fixed test set."),
    ("Tree", "mean prediction variance = 0.086"),
    ("Forest", "0.015 — 5.6× lower"),
    ("Accuracy spread", "also halved (±0.016 → ±0.009)"),
], size=19, gap=12)
txt(s, 0.7, 6.55, 12, 0.4, "Same test points, new training data: the tree’s answer swings; the forest’s barely moves.",
    size=16, bold=True, color=NAVY)

# ---------------------------------------------------------------- 9 OOB
s = slide(); header(s, "Core concept in action", "OOB error: validation without holding out data", "9"); footer(s)
img(s, "fig_oob.png", 0.7, 1.6, w=7.5)
bullets(s, 8.6, 1.9, 4.1, 4.4, [
    ("Each tree votes", "only on its ~37% OOB rows."),
    ("OOB score", "tracks held-out test accuracy closely (0.904 vs 0.910)."),
    ("More trees", "→ curves converge and stabilise. Forests do not overfit by adding trees."),
    ("Caveat —", "Extra Trees needs bootstrap=True for OOB (default is False)."),
], size=19, gap=12)

# ---------------------------------------------------------------- 10 REAL DATA
s = slide(); header(s, "Same comparison, real data", "Stratified 5-fold CV: the gap is even bigger", "10"); footer(s)
img(s, "fig_cv_comparison.png", 0.55, 1.6, w=7.7)
table_shape(s, 8.7, 1.9, 4.1, [
    ["Dataset", "Tree → Best ensemble"],
    ["Wine (178×13)", "0.893 → 0.989"],
    ["Breast cancer", "0.910 → 0.965"],
    ["Digits (1797×64)", "0.855 → 0.981"],
], col_w=[2.0, 2.1], font=15)
bullets(s, 8.7, 4.1, 4.1, 2.6, [
    ("+9 to +13 points", "on every real dataset."),
    ("Bonus —", "forests also rank feature importance for free (next slide)."),
], size=18, gap=10)

# ---------------------------------------------------------------- 11 FEATURES + MAX_FEATURES
s = slide(); header(s, "Practical demo · bonus", "Two free gifts: importance + decorrelation", "11"); footer(s)
img(s, "fig_feature_importance.png", 0.6, 1.65, w=6.4)
bullets(s, 7.5, 1.9, 5.2, 4.6, [
    ("Feature importance —", "the Wine forest (100% test acc.) ranks color_intensity / proline / "
     "flavanoids highest — interpretable, no extra model needed."),
    ("max_features sweep —", "restricting features per split costs ~nothing (0.889 @√p vs 0.890 "
     "with all features) yet decorrelates the trees."),
    ("Lesson —", "pay almost nothing, buy robustness insurance."),
], size=19, gap=13)

# ---------------------------------------------------------------- 12 REAL WORLD
s = slide(); header(s, "Real-world & research", "Where bagging runs today", "12"); footer(s)
box(s, 0.6, 1.65, 6.0, 4.7, fill=LIGHT, line=TEAL)
txt(s, 0.9, 1.8, 5.4, 0.5, "🛰  Remote sensing / satellite imagery", size=21, bold=True, color=NAVY)
bullets(s, 0.9, 2.4, 5.5, 3.8, [
    ("Land-cover mapping —", "RF is a default classifier (no scaling, handles noisy spectral bands)."),
    ("Belgiu & Drăguţ (2016) —", "the standard review: RF matches/beats SVM & neural nets."),
    ("Operational use —", "deforestation alerts, crop & flood mapping in Google Earth Engine."),
], size=17, gap=10)
box(s, 6.85, 1.65, 6.0, 4.7, fill=LIGHT, line=BLUE)
txt(s, 7.15, 1.8, 5.4, 0.5, "🧬  Bioinformatics", size=21, bold=True, color=NAVY)
bullets(s, 7.15, 2.4, 5.5, 3.8, [
    ("Gene-expression classification —", "cancer subtypes with p ≫ n (thousands of genes, "
     "hundreds of patients)."),
    ("Biomarker selection —", "importance ranking finds candidate genes."),
    ("Extra Trees —", "popular in genomics: random splits scale, less feature bias."),
], size=17, gap=10)
txt(s, 0.7, 6.55, 12, 0.4,
    "Why it survives: tree ensembles still dominate tabular data (Grinsztajn et al., NeurIPS 2022) — parallel, "
    "no learning-rate tuning, OOB validation built in.", size=15, bold=True, color=NAVY)

# ---------------------------------------------------------------- 13 CONCLUSION
s = slide(NAVY)
txt(s, 0.9, 0.8, 11.5, 0.5, "CONCLUSION", size=16, bold=True, color=TEAL)
txt(s, 0.9, 1.3, 11.8, 1.0, "One unstable learner + bootstrap + averaging\n= a stable, strong model", size=36, bold=True, color=WHITE)
bullets(s, 0.9, 3.1, 11.5, 2.2, [
    ("Variance is the enemy, averaging is the cure —", "if the trees’ errors are independent."),
    ("Decorrelate first —", "random features per split make the averaging actually work."),
    ("OOB gives validation for free —", "and a 2001 idea still maps satellites and reads genomes today."),
], size=20, color=WHITE, gap=12)
txt(s, 0.9, 5.55, 11.8, 1.3,
    "References: Breiman (2001) · Geurts, Ernst & Wehenkel (2006) · Belgiu & Drăguţ (2016) · "
    "Grinsztajn et al. (2022)\nCode: 03_Bagging_RandomForest_ExtraTrees.ipynb  ·  bagging_random_forest_demo.py",
    size=15, color=RGBColor(0xC9, 0xD6, 0xE8))
txt(s, 0.9, 6.85, 11.8, 0.5, "Questions?", size=26, bold=True, color=TEAL)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("wrote", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
