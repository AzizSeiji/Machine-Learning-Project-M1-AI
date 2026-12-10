"""Rebuild Topic 3 slides inside the user-provided 'Borcelle' template.

Strategy (template-faithful):
- Load the template .pptx, duplicate its best layouts (deep-copied slide XML),
  rewrite every text box in the template's own fonts/styles, insert our
  verified figures as white cards where the template had photos,
- delete the template's original 10 slides, keep only our 12-slide deck.
Output: slides/T3_Bagging_RandomForests_ExtraTrees_Template.pptx
"""
import copy, os, re
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(BASE, "slides", "Black Purple and White Futuristic Deep Learning Presentation.pptx")
FIG = os.path.join(BASE, "figures")
OUT = os.path.join(BASE, "slides", "T3_Bagging_RandomForests_ExtraTrees_Template.pptx")
GROUP = "Abdelaziz Mouaici · Zekhref Aimene"
GROUP2 = "Hadj Djilani Abderahman · Mohammed Hacene Youcef"

prs = Presentation(TPL)
_next_id = [9000]

# ---------------------------------------------------------------- low-level helpers
def duplicate_slide(src_idx):
    src = prs.slides[src_idx]
    dest = prs.slides.add_slide(src.slide_layout)
    # clear any shapes the layout added
    for sh in list(dest.shapes):
        sh._element.getparent().remove(sh._element)
    # relationship remap for images/media
    relmap = {}
    for rId, rel in list(src.part.rels.items()):
        if rel.is_external:
            continue
        if rel.reltype.endswith("slideLayout"):
            continue
        try:
            relmap[rId] = dest.part.relate_to(rel.target_part, rel.reltype)
        except Exception:
            relmap[rId] = rId
    # copy slide background
    src_cSld = src._element.find(qn("p:cSld"))
    dest_cSld = dest._element.find(qn("p:cSld"))
    bg = src_cSld.find(qn("p:bg")) if src_cSld is not None else None
    if bg is not None:
        dest_cSld.insert(0, copy.deepcopy(bg))
    # copy shape tree (skip nvGrpSpPr / grpSpPr headers)
    dest_tree = dest.shapes._spTree
    for child in list(src.shapes._spTree)[2:]:
        new_child = copy.deepcopy(child)
        for el in new_child.iter():
            # shape ids stay as in the template slide (unique within the slide)
            for k, v in list(el.attrib.items()):
                if v in relmap:
                    el.set(k, relmap[v])
        dest_tree.append(new_child)
    return dest


def get_shape(slide, shape_id):
    for sh in slide.shapes:
        if sh.shape_id == shape_id:
            return sh
    raise KeyError(f"shape id {shape_id} not found")


def remove_shapes(slide, shape_ids):
    for sh in list(slide.shapes):
        if sh.shape_id in shape_ids:
            sh._element.getparent().remove(sh._element)


def set_text(shape, lines, size_pt=None):
    """Replace text, cloning the first paragraph/run formatting of the original."""
    tf = shape.text_frame
    tf.word_wrap = True
    orig_p = tf.paragraphs[0]._p
    orig_r = orig_p.find(qn("a:r"))
    for p in list(tf._txBody.findall(qn("a:p"))):
        tf._txBody.remove(p)
    for _el in list(tf._txBody.iter()):
        if _el.tag.endswith("}normAutofit") or _el.tag.endswith("}spAutoFit") or _el.tag.endswith("}noAutofit"):
            _el.getparent().remove(_el)
    for line in lines:
        p_new = copy.deepcopy(orig_p)
        for r in list(p_new.findall(qn("a:r"))):
            p_new.remove(r)
        for br in list(p_new.findall(qn("a:br"))):
            p_new.remove(br)
        if orig_r is not None:
            r_new = copy.deepcopy(orig_r)
            t = r_new.find(qn("a:t"))
            if t is not None:
                t.text = line
            for _el in r_new.iter():
                if _el.get("spc") is not None:
                    del _el.attrib["spc"]
            if size_pt is not None:
                rPr = r_new.find(qn("a:rPr"))
                if rPr is not None:
                    rPr.set("sz", str(int(size_pt * 100)))
            p_new.append(r_new)
        tf._txBody.append(p_new)


def move(shape, x=None, y=None, w=None, h=None):
    if x is not None: shape.left = Inches(x)
    if y is not None: shape.top = Inches(y)
    if w is not None: shape.width = Inches(w)
    if h is not None: shape.height = Inches(h)


def add_fig(slide, filename, x, y, w, h, pad=0.18):
    """White rounded card + picture fitted (contain) inside the box."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try: card.adjustments[0] = 0.045
    except Exception: pass
    card.fill.solid(); card.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    card.line.fill.background()
    card.shadow.inherit = False
    path = os.path.join(FIG, filename)
    iw, ih = Image.open(path).size
    avail_w, avail_h = w - 2 * pad, h - 2 * pad
    scale = min(avail_w / iw, avail_h / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                             Inches(pw), Inches(ph))
    return card


def fig_slide(src_idx, title, subtitle, body, fig, caption, borcelle, title_pt=82):
    """Stripped template layout: gradient bg + big title + subtitle/body + hero figure."""
    s = duplicate_slide(src_idx)
    remove_shapes(s, {3, 6, 9, 11, 14, 21, 22})          # panels, photo, pill texts
    t = get_shape(s, 17); move(t, 1.12, 0.85, 17.8, 1.7); set_text(t, [title], size_pt=title_pt)
    b = get_shape(s, 18); set_text(b, [borcelle])
    sub = get_shape(s, 19); move(sub, 1.12, 2.62, 17.8, 0.55); set_text(sub, [subtitle])
    bod = get_shape(s, 20); move(bod, 1.12, 3.22, 17.8, 0.8); set_text(bod, [body])
    add_fig(s, fig, 0.85, 4.25, 18.3, 5.35)
    cap = s.shapes.add_textbox(Inches(1.5), Inches(9.85), Inches(17), Inches(0.55))
    cap.text_frame.word_wrap = True
    p = cap.text_frame.paragraphs[0]; p.alignment = 2
    r = p.add_run(); r.text = caption
    r.font.name = "Garet"; r.font.size = Pt(16); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    return s



def set_text_clean(shape, text, size_pt):
    """Fresh single-paragraph text (for small footer/fact boxes)."""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    para = tf.paragraphs[0]
    para.line_spacing = 1.0
    run = para.add_run(); run.text = text
    run.font.name = "Garet"; run.font.size = Pt(size_pt)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    return shape

# ---------------------------------------------------------------- build the 12 slides
new_slides = []

# 1 TITLE (template slide 1)
s = duplicate_slide(0)
set_text(get_shape(s, 19), ["M1 IA · Topic 3"])
set_text(get_shape(s, 21), ["Ensemble Techniques — Bagging"])
set_text(get_shape(s, 20), ["Bagging", "Ensembles"], size_pt=118)
set_text(get_shape(s, 23), ["University Djilali Bounaama"])
set_text(get_shape(s, 22), [GROUP], size_pt=10)
set_text(get_shape(s, 24), [GROUP2], size_pt=10)
move(get_shape(s, 22), 5.1, 9.48, 3.9, 0.28)
move(get_shape(s, 24), 9.1, 9.48, 5.4, 0.28)
new_slides.append(s)

# 2 AGENDA / QUOTE (template slide 2)
s = duplicate_slide(1)
set_text(get_shape(s, 3), ["Topic 3"])
set_text(get_shape(s, 4),
         ["“Three questions: how does bagging work? Does it really stabilise a tree? "
          "And where is it used in the real world?”"], size_pt=38)
new_slides.append(s)

# 3 THE PROBLEM (template slide 3, photo kept)
s = duplicate_slide(2)
set_text(get_shape(s, 17), ["The Problem"])
set_text(get_shape(s, 18), ["Core Concepts"])
set_text(get_shape(s, 19), ["One Tree, Huge Variance"])
set_text(get_shape(s, 20),
         ["A deep decision tree fits the signal and the noise. Change a few training rows and "
          "the whole tree — and its jagged boundary — changes. Low bias, high variance."])
set_text(get_shape(s, 21), ["The Fix"])
set_text(get_shape(s, 22), ["Bootstrap many datasets | Train many trees | Average the votes"])
new_slides.append(s)

# 4 BOOTSTRAP (template slide 4, top-right photo -> bootstrap figure card)
s = duplicate_slide(3)
set_text(get_shape(s, 20), ["Bootstrap", "Sampling"])
set_text(get_shape(s, 21), ["Each Tree Sees a Different Dataset"])
set_text(get_shape(s, 22),
         ["Draw n rows with replacement. Only ≈63.2% are unique — the other ≈36.8% stay out-of-bag (OOB) for that tree."])
set_text(get_shape(s, 23), ["Out-of-Bag Rows"])
set_text(get_shape(s, 24), ["Unique per tree ≈ 63.2%", "Left out (OOB) ≈ 36.8%",
                            "Our check: 63.7% unique · 36.3% OOB"])
set_text(get_shape(s, 25), ["1 − e⁻¹ ≈ 36.8% OUT-OF-BAG"])
set_text(get_shape(s, 19), ["Core Concepts"])
add_fig(s, "fig_bootstrap.png", 12.45, 2.35, 6.2, 2.3)
remove_shapes(s, {14})
move(get_shape(s, 25), 7.61, 6.30, 3.2, 1.16)
set_text_clean(get_shape(s, 25), "1 \u2212 e\u207b\u00b9 \u2248 36.8% OUT-OF-BAG", 13)
new_slides.append(s)

# 5 THREE FLAVOURS (template slide 5, photo kept)
s = duplicate_slide(4)
set_text(get_shape(s, 18), ["Three Flavours"])
set_text(get_shape(s, 19), ["From Bagging to Extra Trees"])
set_text(get_shape(s, 20),
         ["Bagging resamples rows. Random Forest also resamples features at every split. "
          "Extra Trees also randomises the split thresholds."])
set_text(get_shape(s, 21), ["Key Difference"])
set_text(get_shape(s, 22), ["Bagging: bootstrap rows only",
                            "Random Forest: + random features",
                            "Extra Trees: + random thresholds"])
set_text(get_shape(s, 24), ["Fact"])
set_text(get_shape(s, 23), ["DECORRELATION MAKES THE AVERAGE WORK"])
set_text(get_shape(s, 17), ["Core Concepts"])
new_slides.append(s)

# 6 DECISION BOUNDARIES (stripped template slide 3 + hero figure)
new_slides.append(fig_slide(
    2, "Decision Boundaries", "One Noisy Tree vs 300-Tree Ensembles",
    "Noisy moons — 30% overlap plus 5% flipped labels. The single tree memorises noise in hundreds "
    "of tiny rectangles; Bagging, Random Forest and Extra Trees average it away into one smooth boundary.",
    "fig_decision_boundaries.png",
    "Test accuracy — Decision Tree 0.800 · Bagging 0.857 · Extra Trees 0.855 · Random Forest 0.870",
    "Live Demo"))

# 7 VARIANCE MEASURED (stripped template slide 3 + hero figure)
new_slides.append(fig_slide(
    2, "Variance, Measured", "Same Test Points, 10 Different Training Sets",
    "Fix one test set, retrain on 10 training sets, and measure how much each model's prediction "
    "for the same points swings. This is variance reduction — measured directly.",
    "fig_variance.png",
    "Prediction variance — Decision Tree 0.086  vs  Random Forest 0.015  (5.6× lower)",
    "Live Demo"))

# 8 OOB ERROR (template slide 5, tall photo -> OOB figure card)
s = duplicate_slide(4)
set_text(get_shape(s, 18), ["OOB Error"])
set_text(get_shape(s, 19), ["Validation for Free"])
set_text(get_shape(s, 20),
         ["Each tree votes only on its out-of-bag rows — data it never saw. The OOB score tracks "
          "held-out test accuracy with no data held back."])
set_text(get_shape(s, 21), ["OOB vs Test"])
set_text(get_shape(s, 22), ["Random Forest — OOB 0.904 · Test 0.910",
                            "Extra Trees — OOB 0.905 · Test 0.913"])
set_text(get_shape(s, 24), ["Fact"])
set_text(get_shape(s, 23), ["MORE TREES → CONVERGES, NEVER OVERFITS"])
set_text(get_shape(s, 17), ["Core Concepts"])
remove_shapes(s, {6})
add_fig(s, "fig_oob.png", 1.3, 2.0, 6.2, 4.6)
new_slides.append(s)

# 9 REAL DATASETS (template slide 7, wide photo -> CV figure card)
s = duplicate_slide(6)
set_text(get_shape(s, 2), ["Real-World", "Results"], size_pt=100)
set_text(get_shape(s, 19), ["Same Story on Real Data"])
set_text(get_shape(s, 20),
         ["Stratified 5-fold CV: the ensembles gain +9 to +13 points over a single tree on Wine, "
          "Breast Cancer and Digits — and forests also rank feature importance for free."])
set_text(get_shape(s, 21), ["Best Ensemble"])
set_text(get_shape(s, 22), ["Wine 0.989 · Breast cancer 0.965", "Digits 0.981 (tree: 0.855)"])
set_text(get_shape(s, 18), ["Practical Demo"])
remove_shapes(s, {10})
add_fig(s, "fig_cv_comparison.png", 10.35, 3.3, 8.45, 4.3)
new_slides.append(s)

# 10 APPLICATIONS (template slide 8, photos kept)
s = duplicate_slide(7)
set_text(get_shape(s, 20), ["Real-World", "Applications"], size_pt=108)
set_text(get_shape(s, 21), ["Remote Sensing & Bioinformatics"])
set_text(get_shape(s, 22),
         ["Satellite land-cover mapping and gene-expression classification run on bagging today — "
          "robust to noisy labels, and no feature scaling needed."])
set_text(get_shape(s, 23), ["Applications"])
set_text(get_shape(s, 24), ["Land-cover & deforestation maps",
                            "Crop and flood mapping",
                            "Cancer-subtype classification",
                            "Biomarker / gene ranking"])
set_text(get_shape(s, 25), ["RESEARCH"])
set_text(get_shape(s, 26),
         ["BELGIU & DRĂGUŢ (2016): RF FOR LAND-COVER MAPPING",
          "",
          "GRINSZTAJN ET AL. (2022): TREES TOP TABULAR DATA"])
set_text(get_shape(s, 19), ["Real-World"])
new_slides.append(s)

# 11 LIMITS & TAKEAWAYS (template slide 9, photo kept)
s = duplicate_slide(8)
set_text(get_shape(s, 20), ["Limits & Takeaways"], size_pt=85)
set_text(get_shape(s, 21), ["Technical Limitations"])
set_text(get_shape(s, 23),
         ["Bagging cannot fix a biased learner, and correlated trees limit the gain. Its strengths: "
          "parallel training, almost no tuning, and built-in OOB validation."])
set_text(get_shape(s, 24), ["Key Takeaways"])
set_text(get_shape(s, 25), ["Averaging kills variance",
                            "Decorrelate with random features",
                            "OOB validates for free"])
set_text(get_shape(s, 26), ["FACTS"])
set_text(get_shape(s, 27),
         ["AT 400 TREES: OOB 0.904 ≈ TEST 0.910",
          "",
          "MAX_FEATURES = √p COSTS ≈ NOTHING (0.889 VS 0.890)"])
set_text(get_shape(s, 22), ["Conclusion"])
new_slides.append(s)

# 12 QUESTIONS / CLOSING (template slide 10, photo kept)
s = duplicate_slide(9)
set_text(get_shape(s, 3), ["Questions?"], size_pt=118)
set_text(get_shape(s, 20), ["Thank You"])
set_text(get_shape(s, 21),
         ["One unstable learner + bootstrap + averaging = a stable, strong model. "
          "Code and slides: github.com/AzizSeiji/Machine-Learning-Project-M1-AI"])
set_text(get_shape(s, 25), ["THE CODE & SLIDES"])
set_text(get_shape(s, 23), ["github.com/AzizSeiji/Machine-Learning-Project-M1-AI"], size_pt=10.5)
move(get_shape(s, 23), 4.75, 9.48, 6.0, 0.28)
set_text(get_shape(s, 22), [GROUP], size_pt=10)
set_text(get_shape(s, 24), [GROUP2], size_pt=10)
move(get_shape(s, 22), 5.1, 9.48, 3.9, 0.28)
move(get_shape(s, 24), 9.1, 9.48, 5.4, 0.28)
set_text(get_shape(s, 19), ["Topic 3"])
new_slides.append(s)

# ---------------------------------------------------------------- delete originals, save
sldIdLst = prs.slides._sldIdLst
for element in list(sldIdLst)[:10]:
    sldIdLst.remove(element)
prs.core_properties.title = "Topic 3 — Bagging (Random Forests & Extra Trees) · M1 IA"
prs.core_properties.author = "Abdelaziz Mouaici, Zekhref Aimene, Hadj Djilani Abderahman, Mohammed Hacene Youcef"
prs.save(OUT)
print("wrote", OUT)
print("slides:", len(prs.slides._sldIdLst))
