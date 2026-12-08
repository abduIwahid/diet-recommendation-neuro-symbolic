#!/usr/bin/env python3
"""Concise, visual rebuild of the KRR project report (v2).

Typography: Calibri throughout — H1 16pt, H2 13pt, body 11pt, captions 9pt.
All figures are generated from REAL project data (models/metrics.json and
the verified build numbers) with matplotlib into report/figs/.
Run with the tools venv: ~/workspace/.tools/pdfvenv/bin/python generate_report.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
FIGS = Path(__file__).resolve().parent / "figs"
FIGS.mkdir(exist_ok=True)
metrics = json.loads((ROOT / "models" / "metrics.json").read_text())
per_class = metrics["per_class_accuracy"]

NAVY = "#1F3A5F"
TEAL = "#0E7C7B"
ORANGE = "#D97706"
GRAY = "#6B7280"
LIGHT = "#EAF1F6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.edgecolor": "#9CA3AF", "axes.labelcolor": "#111827",
    "text.color": "#111827", "xtick.color": "#374151", "ytick.color": "#374151",
})

# ---------------------------------------------------------------- figures
def fig_architecture():
    fig, ax = plt.subplots(figsize=(10.2, 2.5), dpi=200)
    ax.set_xlim(0, 10.2); ax.set_ylim(0, 2.5); ax.axis("off")
    boxes = [
        ("Dish photo", "CLI / Streamlit\ninput"),
        ("CNN classifier", "ResNet-18\nlabel + confidence"),
        ("Symbolic fact", "predicted_dish/3\n+ provenance"),
        ("KB + 25 rules", "597 facts · diets,\nallergies, nutrition,\nuser profiles"),
        ("Inference engine", "unification ·\nbackward + forward\nchaining"),
        ("Verdict", "recommend / avoid /\ncaution\n+ proof trace"),
    ]
    w, gap, y, h = 1.52, 0.18, 0.55, 1.4
    for i, (title, sub) in enumerate(boxes):
        x = 0.05 + i * (w + gap)
        fc = NAVY if i in (2, 5) else LIGHT
        tc = "white" if i in (2, 5) else "#111827"
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=fc, ec=NAVY, lw=1.1))
        ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h - 0.92, sub, ha="center", va="center", fontsize=6.7, color=tc)
        if i < len(boxes) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.01, y + h / 2), (x + w + gap - 0.01, y + h / 2),
                                         arrowstyle="-|>", mutation_scale=13, color=NAVY, lw=1.4))
    ax.text(5.1, 0.22, "Neural half (left) and symbolic half (right) meet at exactly one fact type.",
            ha="center", fontsize=8.5, color=GRAY)
    fig.tight_layout(); fig.savefig(FIGS / "fig_architecture.png", bbox_inches="tight"); plt.close(fig)

def fig_perclass():
    items = sorted(per_class.items(), key=lambda kv: kv[1])
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.15), dpi=200)
    half = (len(items) + 1) // 2
    for ax, part in zip(axes, (items[:half], items[half:])):
        names = [k.replace("_", " ") for k, _ in part]
        vals = [v * 100 for _, v in part]
        colors = [TEAL if v >= 77 else (ORANGE if v < 65 else "#4B7CA8") for v in vals]
        ax.barh(names, vals, color=colors, height=0.66)
        ax.axvline(77, color=NAVY, ls="--", lw=1.1)
        for i, v in enumerate(vals):
            ax.text(v + 1.5, i, f"{v:.0f}%", va="center", fontsize=8)
        ax.set_xlim(0, 108); ax.set_xticks([0, 50, 100])
        ax.tick_params(labelsize=8.5)
        ax.spines[["top", "right"]].set_visible(False)
    fig.supxlabel("Test accuracy (%)", fontsize=9.5)
    fig.tight_layout(); fig.savefig(FIGS / "fig_perclass.png", bbox_inches="tight"); plt.close(fig)

def fig_results():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 2.6), dpi=200,
                                 gridspec_kw={"width_ratios": [1.25, 1]})
    splits = ["Train", "Validation", "Test"]
    counts = [metrics["n_train_images"], metrics["n_val_images"], metrics["n_test_images"]]
    bars = a1.bar(splits, counts, color=[GRAY, "#4B7CA8", TEAL], width=0.6)
    for b, c in zip(bars, counts):
        a1.text(b.get_x() + b.get_width() / 2, c + 220, f"{c:,}", ha="center", fontsize=9.5, fontweight="bold")
    a1.set_ylim(0, 8600); a1.set_title("Food-101 subset — images per split", fontsize=10.5)
    a1.spines[["top", "right"]].set_visible(False); a1.set_yticks([])
    acc = [metrics["val_accuracy_top1"] * 100, metrics["test_accuracy_top1"] * 100]
    bars = a2.bar(["Validation", "Test"], acc, color=["#4B7CA8", TEAL], width=0.55)
    for b, v in zip(bars, acc):
        a2.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}%", ha="center", fontsize=10, fontweight="bold")
    a2.set_ylim(0, 92); a2.set_title("Top-1 accuracy (25 classes)", fontsize=10.5)
    a2.spines[["top", "right"]].set_visible(False); a2.set_yticks([])
    fig.tight_layout(); fig.savefig(FIGS / "fig_results.png", bbox_inches="tight"); plt.close(fig)

def fig_trace():
    fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=200)
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
    # (x, y, w, text, bold?)
    nodes = [
        (0.2, 4.15, 3.1, "final_verdict(quinoa_bowl, ali, recommended)  [R-13]", True),
        (0.7, 3.15, 2.7, "recommended(quinoa_bowl, ali)  [R-09]", True),
        (1.2, 2.15, 2.9, "suitable_for(quinoa_bowl, vegetarian)  [R-02]\nNOT violates_diet — no proof found (NAF)", False),
        (1.2, 1.25, 2.9, "allergy_safe(quinoa_bowl, ali)  [R-03]\nNOT violates_allergy — no proof found (NAF)", False),
        (1.2, 0.35, 2.9, "goal_fit(quinoa_bowl, ali)  [R-08]", False),
        (4.6, 0.35, 2.6, "protein_rich(quinoa_bowl)  [R-06]\nprotein 27 g ≥ 25 g ✓", False),
        (4.6, 4.15, 3.4, "NOT avoid(quinoa_bowl, ali, _)  [NAF gate of R-13]", False),
        (4.6, 3.15, 3.0, "user_diet(ali, vegetarian) · user_goal(ali, muscle_gain)  [facts]", False),
    ]
    for x, y, w, text, bold in nodes:
        ax.add_patch(FancyBboxPatch((x, y), w, 0.72, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc=LIGHT if not bold else "#DCE9E8", ec=NAVY, lw=1.0))
        ax.text(x + 0.09, y + 0.36, text, ha="left", va="center", fontsize=7.4,
                fontweight="bold" if bold else "normal")
    edges = [((1.75, 4.15), (1.75, 3.87)), ((2.05, 3.15), (2.05, 2.87)),
             ((2.05, 2.15), (2.05, 1.97)), ((2.05, 1.25), (2.05, 1.07)),
             ((4.1, 0.71), (4.6, 0.71)), ((3.3, 4.5), (4.6, 4.5)), ((3.4, 3.5), (4.6, 3.5))]
    for (x1, y1), (x2, y2) in edges:
        ax.plot([x1, x2], [y1, y2], color=NAVY, lw=1.0)
    fig.tight_layout(); fig.savefig(FIGS / "fig_trace.png", bbox_inches="tight"); plt.close(fig)

RULE_GROUPS = [
    ("Verdict & conflict resolution", ["R-09", "R-11", "R-12", "R-13", "R-17", "R-18"]),
    ("Calories & goal fit", ["R-05", "R-06", "R-07", "R-08"]),
    ("Photo bridge (DL facts)", ["R-14", "R-15", "R-16", "R-22"]),
    ("Diet suitability & inheritance", ["R-01", "R-02", "R-04"]),
    ("Alternatives & taxonomy", ["R-19", "R-20", "R-21"]),
    ("Cautions & portion advice", ["R-23", "R-24", "R-25"]),
    ("Allergy safety", ["R-03", "R-10"]),
]

def fig_rules():
    labels = [g[0] for g in RULE_GROUPS][::-1]
    counts = [len(g[1]) for g in RULE_GROUPS][::-1]
    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=200)
    bars = ax.barh(labels, counts, color=TEAL, height=0.62)
    for b, c in zip(bars, counts):
        ax.text(c + 0.12, b.get_y() + b.get_height() / 2, str(c), va="center", fontsize=10, fontweight="bold")
    ax.set_xlim(0, 7); ax.set_xlabel("Number of rules (total = 25)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(FIGS / "fig_rules.png", bbox_inches="tight"); plt.close(fig)

def fig_testing():
    fig, ax = plt.subplots(figsize=(7.2, 2.5), dpi=200)
    cats = ["Query tests (Q1–Q7 + expected outputs)", "Symbolic backend (unify, engine, KB, rules)", "Full suite"]
    vals = [21, 34, 55]
    bars = ax.barh(cats[::-1], vals[::-1], color=[TEAL, "#4B7CA8", NAVY], height=0.58)
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 0.8, b.get_y() + b.get_height() / 2, f"{v}/{v} passed", va="center",
                fontsize=10, fontweight="bold")
    ax.set_xlim(0, 68); ax.set_xlabel("Tests")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(FIGS / "fig_testing.png", bbox_inches="tight"); plt.close(fig)

for fn in (fig_architecture, fig_perclass, fig_results, fig_trace, fig_rules, fig_testing):
    fn()
print("figures done")

# ---------------------------------------------------------------- document
doc = Document()
for s in doc.sections:
    s.top_margin = Inches(0.8); s.bottom_margin = Inches(0.8)
    s.left_margin = Inches(1); s.right_margin = Inches(1)

NAVY_RGB = RGBColor(0x1F, 0x3A, 0x5F)
style = doc.styles["Normal"]
style.font.name = "Calibri"; style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.15

for lvl, sz in ((1, 16), (2, 13), (3, 12)):
    hs = doc.styles[f"Heading {lvl}"]
    hs.font.name = "Calibri"; hs.font.size = Pt(sz); hs.font.bold = True
    hs.font.color.rgb = NAVY_RGB
    hs.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
    hs.paragraph_format.space_after = Pt(5)
    hs.paragraph_format.keep_with_next = True

def footer_pagenum():
    for s in doc.sections:
        par = s.footer.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = par.add_run()
        fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
        run._r.addnext(fld)
        run.font.size = Pt(9); run.font.name = "Calibri"

def p(text="", bold=False, italic=False, align=None, size=11, space_after=6):
    par = doc.add_paragraph()
    par.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.space_after = Pt(space_after)
    r = par.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    return par

def bullets(items):
    for it in items:
        par = doc.add_paragraph(style="List Bullet")
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.space_after = Pt(3)
        if isinstance(it, tuple):
            r = par.add_run(it[0] + " "); r.bold = True
            par.add_run(it[1])
        else:
            par.add_run(it)

def figure(path, caption, width=6.4):
    par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    r = cap.add_run(caption); r.italic = True; r.font.size = Pt(9)

def add_table(headers, rows, font=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(font)
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            cp = cells[j].paragraphs[0]
            cp.paragraph_format.space_after = Pt(0)
            cp.paragraph_format.line_spacing = 1.0
            cp.add_run(str(v)).font.size = Pt(font)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t

def h1(text, page_break=True):
    hd = doc.add_heading(text, level=1)
    if page_break:
        hd.paragraph_format.page_break_before = True
    return hd

# ============ TITLE PAGE ============
for _ in range(5): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Restaurant Menu & Diet Recommendation System", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=22)
p("A Neuro-Symbolic Approach", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=17)
for _ in range(2): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Course: AIC372 — Knowledge Representation and Reasoning", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("COMSATS University Islamabad, Attock Campus", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for _ in range(2): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Team", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for name in ("Abdul Wahid", "Faseeh", "Daniyal Badshah"):
    p(name, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for _ in range(2): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Submitted to: Dr. M. Sharif", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("December 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

# ============ ABSTRACT ============
h1("Abstract")
p("A dish that looks appealing in a photo may still break a diner's diet, trigger an allergy, or exceed a calorie limit — none of which a photograph alone can show. This project builds a neuro-symbolic system that answers both questions: what is this dish, and should this person eat it?")
bullets([
    ("Perception.", "A ResNet-18 classifier recognises 25 dishes from photos — 77.0% top-1 accuracy on 2,500 held-out test images."),
    ("Knowledge.", "A hand-built knowledge base of 597 facts covers 33 dishes, ingredients, nutrition, allergens, diets and user profiles."),
    ("Reasoning.", "25 logical rules, executed by a hand-built inference engine (unification, backward chaining with proof trees, forward chaining), derive recommend / avoid / caution verdicts."),
    ("Honesty by design.", "Every verdict carries a reasoning trace, and the system withholds judgement when the photo prediction is too uncertain."),
])
p("Keywords: neuro-symbolic AI; knowledge representation; inference engine; backward chaining; negation as failure; ResNet-18; Food-101; dietary recommendation.", italic=True, size=10)

# ============ TOC (manual, short) ============
h1("Contents", page_break=False)
toc = ["1. Introduction", "2. The Implemented Paper: NutriRec and Our Declared Extension",
       "3. System Architecture", "4. Deep Learning Model", "5. Knowledge Base Design",
       "6. The 25 Rules", "7. Inference Engine", "8. Integration and Interfaces",
       "9. Testing", "10. Results", "11. Limitations", "12. Conclusion",
       "References", "Appendix A: Team Contributions", "Appendix B: The 25 Rules in Full"]
for line in toc:
    par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(2)
    par.add_run(line).font.size = Pt(11)

# ============ 1. INTRODUCTION ============
h1("1. Introduction")
p("A menu shows names and photos — not whether a dish fits the person reading it. The same plate is a different decision for a vegetarian, a diner with a nut allergy, a person managing diabetes, and someone training for muscle gain. These are constraints, and constraints can be stated precisely, checked systematically, and explained.")
p("Neither half of AI solves this alone:")
bullets([
    ("A classifier alone", "can say what is in the photo, but not whether this person should eat it — a probability is not a justification."),
    ("An expert system alone", "can reason transparently about diets and allergies, but cannot see — it depends on a human naming the dish correctly."),
    ("Neuro-symbolic AI", "combines both: the network perceives (pixels → label), the symbolic layer reasons (label + knowledge → verdict with a proof)."),
])
p("Our system takes a dish photo, classifies it, asserts the prediction into a knowledge base as a fact with provenance, and reasons about it for a specific user. It returns a recommendation, an avoidance, a caution, a safe alternative — or an explicit “no verdict”, which is a deliberate safety feature for a system advising on food, allergies and medical conditions.")

# ============ 2. PAPER ============
h1("2. The Implemented Paper: NutriRec and Our Declared Extension")
doc.add_heading("2.1 The NutriRec paper", level=2)
p("Deng, X., & Tu, W. (2026). “Personalized Nutrition-Aware Dietary Recommendation With Multimodal Large Language Models.” IEEE Access, 14, 21791–21804. DOI: 10.1109/ACCESS.2026.3660702.")
p("NutriRec builds unified representations of meals from text, ingredients, nutrient profiles and images, then produces recommendations that are personalised (they depend on the user) and nutrition-aware (nutrition is a first-class input). We chose it because its problem is exactly ours, it treats the meal image as a genuine input, and its personalisation maps cleanly onto user profiles in a rule-based system.")
doc.add_heading("2.2 Our declared extension — stated openly", level=2)
p("NutriRec has no knowledge base, no logical rules, no inference engine and no reasoning traces — its reasoning happens inside a multimodal LLM. The AIC372 brief requires exactly those components. We therefore implement NutriRec's problem and replace its LLM reasoning core with our own:")
bullets([
    "A small CNN dish classifier (the perception NutriRec gets from its multimodal model).",
    "A hand-built knowledge base of dishes, ingredients, nutrition, diets and users.",
    "25 logical rules for suitability, allergy safety, goal fit, cautions and portion advice.",
    "A hand-built inference engine that records a proof tree for every verdict.",
])
p("The trade is explicit: an LLM gives fluent but unverifiable justification; our engine gives a proof in which every step names the rule and facts used — and it can refuse to answer on weak visual evidence. The cost is narrower coverage (only what we encoded by hand), stated in Section 11.")

# ============ 3. ARCHITECTURE ============
h1("3. System Architecture")
p("A five-stage pipeline with a deliberately narrow bridge: the classifier knows nothing about diets, the engine knows nothing about pixels. They meet at one fact type — predicted_dish(Image, Dish, Confidence) — asserted with provenance marking it as model output, not curated knowledge.")
figure(FIGS / "fig_architecture.png", "Figure 1: The pipeline — one narrow bridge between the neural and symbolic halves.")
add_table(
    ["Stage", "Component", "Output"],
    [["1. Input", "CLI (app/main.py) / Streamlit UI (app/web.py)", "Photo + user profile"],
     ["2. Perception", "models/predict.py (ResNet-18)", "(label, confidence)"],
     ["3. Bridging", "engine/integrate.py", "predicted_dish/3 fact + provenance"],
     ["4. Reasoning", "engine/ (backward + forward chaining)", "Verdict + proof tree + alternatives"],
     ["5. Presentation", "CLI / Streamlit UI", "Readable answer with explanation"]])
p("Because the bridge is narrow, each half is testable on its own: the symbolic layer with hand-asserted prediction facts, the classifier on labelled images. Section 9 uses exactly this separation.")

# ============ 4. DL MODEL ============
h1("4. Deep Learning Model")
doc.add_heading("4.1 Setup", level=2)
bullets([
    ("Data.", "Food-101 subset, 25 dish classes: 7,500 train / 1,250 validation / 2,500 test images."),
    ("Model.", "ResNet-18 (IMAGENET1K_V1 weights), backbone frozen as a feature extractor; only a small head is trained — Dropout(0.2) + Linear(512 → 25)."),
    ("Training.", "Adam, lr 0.001, weight decay 0.0001, batch 32, 60 epochs on cached frozen features, seed 42 — about 14 minutes on CPU. Freezing is an honest CPU-budget trade-off; its costs (no feature adaptation, no augmentation, no fine-tuning) are listed in Section 11."),
])
doc.add_heading("4.2 Verified results", level=2)
p("Test accuracy is 77.0% top-1 (validation 72.4%); an independent re-measurement on a fresh 100-image sample scored 80/100, consistent with it.")
figure(FIGS / "fig_results.png", "Figure 2: Dataset split sizes (left) and top-1 accuracy (right).", width=5.2)
figure(FIGS / "fig_perclass.png", "Figure 3: Per-class test accuracy for all 25 classes (models/metrics.json). Dashed line = overall test accuracy, 77.0%.", width=5.1)
p("Distinctive dishes score highest (french_fries 93%, pizza 92%); visually overlapping ones lowest (tacos 52%, chicken_curry 55%) — where the R-14 threshold earns its place.")

# ============ 5. KB ============
h1("5. Knowledge Base Design")
bullets([
    ("Scale.", "597 hand-built facts under a registry of 45 predicates (kb/vocabulary.py). Every predicate is declared with arity, meaning and layer before use — enforced by tests."),
    ("Dishes.", "33 dishes: the 25 classifier classes plus 8 menu-only dishes that exist as alternatives. Each has cuisine/category, ingredients, and a full per-serving nutrition panel (calories, protein, carbs, fat, sugar, sodium, fibre, spiciness)."),
    ("Taxonomies.", "Ingredients map to classes (meat, seafood, dairy, egg, nut, gluten grain…) via ingredient_class/2, so allergen conclusions are always grounded in a listed ingredient. Dish categories form a recursive taxonomy via category_parent/2."),
    ("Diets as data.", "Vegan, vegetarian, gluten-free, diabetic and low-calorie diets are facts — diet_avoids/2 and diet_limits_calories/2 — so adding a diet means adding facts, never code."),
    ("Users.", "Three demo profiles exercise different rule paths: Ali (vegetarian, muscle gain), Sara (nut allergy, weight loss, hypertension), Bilal (diabetes, BMI 31.2, maintenance)."),
    ("Key design point.", "recommended/2 is never stored as a fact. It exists only as the conclusion of rule R-09 — otherwise the KB would be a lookup table and the engine decoration."),
])

# ============ 6. RULES ============
h1("6. The 25 Rules")
p("The rule base (kb/rules.py) holds exactly 25 numbered rules, R-01–R-25, grouped by job. Support predicates are folded into the rules they serve, so the numbered list is the single source of truth. The full one-line list is in Appendix B.")
figure(FIGS / "fig_rules.png", "Figure 4: The 25 rules grouped by function.")
bullets([
    ("Negation as failure (6 rules).", "R-02, R-03, R-11, R-13, R-15, R-18 — genuine closed-world judgements: a dish is suitable because no violation can be proved."),
    ("Recursion (2 rules).", "R-04 (vegan inherits vegetarian restrictions) and R-20 (recursive category walk)."),
    ("Numeric comparisons (7 rules).", "R-05, R-06, R-14, R-15, R-23, R-24, R-25 — calorie caps, the 25 g protein threshold, the 0.60 confidence threshold, caution thresholds."),
    ("Conflict resolution.", "Safety wins: R-12 lets any avoid conclusion decide the verdict; R-13 lets a recommendation stand only if no avoid exists. When both fire, the trace records an explicit CONFLICT note (see Q3 in Section 10)."),
])

# ============ 7. ENGINE ============
h1("7. Inference Engine")
p("Hand-built in pure Python (standard library only, ~800 lines across engine/: terms, unify, kb, backward, forward, tracer, integrate). No logic-programming library is used — building the reasoner is the point of the exercise.")
bullets([
    ("Unification.", "Robinson's algorithm with the occurs check, so a variable can never unify with a term containing itself — the shortcut that produces silent nonsense in small engines."),
    ("Backward chaining.", "SLD resolution: goals unify with rule heads, subgoals solve left-to-right, and facts, rule conclusions, comparisons, negation-as-failure and disjunction are handled uniformly. The tracer records each step, so the proof tree is the derivation itself, not a reconstruction."),
    ("Forward chaining.", "The same rules run forward to a fixpoint: 1,145 facts derived in 2 rounds from the 597 stored facts — a consistency check that makes unintended conclusions visible at once."),
    ("Termination.", "Depth cap + visited-goal guard + a finite fact base guarantee queries terminate, including the recursive rules over finite taxonomies."),
])

# ============ 8. INTEGRATION ============
h1("8. Integration and Interfaces")
bullets([
    ("One function wide.", "models/predict.py exposes only (label, confidence). engine/integrate.py asserts it as predicted_dish/3 with provenance, so a model assertion can be retracted without touching curated knowledge."),
    ("Ordinary rules take over.", "R-14 accepts or rejects the match (threshold 0.60), R-15 derives uncertainty, R-16 derives the verdict for the photo at derivation depth 4, R-22 can promote a recommended photographed dish to the user's daily pick. No dietary rule has a special case for photos — once identified, a photographed dish is a dish."),
    ("Two interfaces, one pipeline.", "CLI (app/main.py, with --demo running Q1–Q7) and Streamlit UI (app/web.py: the three demo profiles, a custom-profile form, photo upload) both call the shared app/pipeline.py, so they cannot drift apart."),
])

# ============ 9. TESTING ============
h1("9. Testing", page_break=False)
figure(FIGS / "fig_testing.png", "Figure 5: Test results — 55 of 55 passing.")
bullets([
    ("Coverage.", "34 symbolic-backend tests (unification, engine, KB, rules) + 21 query tests; 15+ queries in test_queries.py carry expected outputs, locking the demonstrated behaviour in as regression tests."),
    ("Failure behaviour tested, not just success.", "8 hostile CLI inputs each produced a friendly error, not a crash. Non-food images scored 0.159 and 0.266 — below the 0.60 threshold — so the system returned “uncertain” and issued no false verdict. A missing image file produced a clean error."),
    ("Honest note.", "The full suite takes ~2 minutes (forward-chaining closure tests), so it is run before the demonstration, not live during it."),
])

# ============ 10. RESULTS ============
h1("10. Results")
p("The seven demonstration queries (Q1–Q7), in brief — together they cover recommendation, explanation, conflict, honest failure and graceful failure.")
bullets([
    ("Q1 — Recommended for Ali?", "egg_white_omelette and quinoa_bowl: vegetarian-suitable, allergy-safe, and protein-rich enough for his muscle-gain goal (R-08 via R-06)."),
    ("Q2 — Why quinoa_bowl?", "The proof tree in Figure 6: suitability and allergy safety hold by negation as failure; goal fit holds because 27 g protein ≥ 25 g."),
    ("Q3 — Pad Thai for Sara: AVOID.", "Peanut + Sara's nut allergy (R-10); the recommendation path also succeeds, so the trace prints a CONFLICT note and safety wins (R-12). A sodium caution fires too (1,100 mg ≥ 800 mg, R-24); R-19 offers safe swaps."),
    ("Q4 — Verdicts from photos.", "Pizza for Bilal at 0.995 confidence: accepted (R-14), but at 850 kcal no recommendation follows for his diabetic profile — perception was confident, reasoning declined. Sushi for Sara at 0.431: below threshold, so R-15 returns “uncertain”, no verdict — silence traded against false assurance about allergens."),
    ("Q5 — Forward chaining.", "1,145 facts derived in 2 rounds: the stored base is the smaller part of what the system knows."),
    ("Q7 — Graceful failure.", "“A vegan dessert under 300 kcal” has no answer, and the system says why: chocolate_cake (450 kcal, not vegan) and ice_cream (280 kcal, but dairy + egg) each fail on a named condition. Explicit facts turn a dead end into information."),
])
figure(FIGS / "fig_trace.png", "Figure 6: The Q2 proof tree — why quinoa_bowl is recommended for Ali.", width=6.4)

# ============ 11. LIMITATIONS ============
h1("11. Limitations")
p("Stated plainly — several were found by testing our own system adversarially.")
items = [
    ("Some profile facts are rule-dead.", "user_bmi, user_age and user_dislikes are collected but no rule reads them (R-25 does not use BMI), so they currently change nothing."),
    ("Only verdicts carry proof traces.", "Cautions, portion advice and meal candidates cannot yet be interrogated with the same rigour as a verdict."),
    ("Safe-swap lists can be broad.", "R-19 + the recursive category walk (R-20) can return up to 26 dishes — a catalogue, not a suggestion. Ranking them is future work."),
    ("“No proof found” is bounded.", "Negation as failure runs under the depth cap, and query errors are masked as “No proof found” by design — friendly, but it can hide a malformed query behind a genuine negative."),
    ("Classifier ceiling.", "Frozen backbone, no augmentation, no fine-tuning (Section 4) cap accuracy at the current 77.0%."),
    ("Closed world = KB completeness.", "An ingredient missing from the KB is treated as absent, so allergy-safety conclusions are only as reliable as the ingredient lists."),
    ("The 0.60 threshold is a policy choice.", "Not learned or calibrated; a different value trades false verdicts against silence differently."),
    ("Not medical advice.", "Nutrition values are per-serving estimates assembled for a course project. This is an educational artefact, not a substitute for professional guidance."),
]
for i, (t, x) in enumerate(items, 1):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.space_after = Pt(4)
    r = par.add_run(f"{i}. {t} "); r.bold = True
    par.add_run(x)

# ============ 12. CONCLUSION ============
h1("12. Conclusion")
p("The system does what it set out to do: it looks at a dish, knows who is asking, and gives an answer it can defend — a ResNet-18 classifier (77.0% on 2,500 test images) feeding a hand-built knowledge base (597 facts), 25 rules and a hand-built engine.")
bullets([
    ("The interface is where neuro-symbolic systems succeed or fail.", "One fact type with provenance, plus an explicit confidence threshold, kept the two halves honest with each other."),
    ("Explanation is not an add-on.", "The proof tree is the derivation itself — it reassures the user and debugs the system, at no extra cost."),
    ("Refusal is a capability.", "Twice in the demo the correct behaviour was to withhold a verdict. A recommender that cannot decline to answer is not safe to ask about allergies."),
])
p("Against NutriRec, our declared extension trades coverage for complete inspectability: every fact can be read, every rule debated, every conclusion traced. Future work follows from Section 11: use the rule-dead profile facts, extend traces to cautions, rank safe swaps, calibrate the threshold, fine-tune the classifier.")

# ============ REFERENCES ============
h1("References", page_break=False)
refs = [
    "Bossard, L., Guillaumin, M., & Van Gool, L. (2014). Food-101 — Mining Discriminative Components with Random Forests. ECCV 2014.",
    "Deng, X., & Tu, W. (2026). Personalized Nutrition-Aware Dietary Recommendation With Multimodal Large Language Models. IEEE Access, 14, 21791–21804. https://doi.org/10.1109/ACCESS.2026.3660702",
    "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep Residual Learning for Image Recognition. CVPR 2016, 770–778.",
    "PyTorch and torchvision documentation. https://pytorch.org/",
    "Streamlit documentation. https://docs.streamlit.io/",
    "Course brief, AIC372 Knowledge Representation and Reasoning, COMSATS University Islamabad, Attock Campus.",
]
for ref in refs:
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Inches(0.3)
    par.paragraph_format.first_line_indent = Inches(-0.3)
    par.paragraph_format.space_after = Pt(2)
    par.add_run(ref).font.size = Pt(9.5)

# ============ APPENDIX A ============
h1("Appendix A: Team Contributions")
add_table(["Team member", "Contribution"],
    [["Abdul Wahid", "Deep learning model, DL–symbolic integration, paper methodology."],
     ["Faseeh", "Knowledge base design and construction; the 25 rules."],
     ["Daniyal Badshah", "Inference engine, query interface, reasoning traces, report and slides."]], font=9)
p("The split follows the system's three layers — perception, knowledge, reasoning; each member owned one layer end to end. All members helped with testing and the demo.")

# ============ APPENDIX B ============
h1("Appendix B: The 25 Rules in Full")
rules = [
    ("R-01", "forbidden_for_diet", "An ingredient is forbidden for a diet when its class is avoided by that diet."),
    ("R-02", "suitable_for", "A dish is suitable for a diet unless it violates the diet (negation as failure)."),
    ("R-03", "allergy_safe", "A dish is allergy-safe unless an allergen-class ingredient is present (NAF)."),
    ("R-04", "diet_inheritance_vegan", "Vegan inherits all vegetarian restrictions, recursively."),
    ("R-05", "within_calorie_goal", "Calories at or below the user's limit (diet cap or 550 kcal weight-loss cap)."),
    ("R-06", "protein_rich", "A dish is protein-rich at 25 g of protein or more."),
    ("R-07", "goal_fit (calorie goals)", "Weight-loss / maintenance goals fit when the dish is within the calorie goal."),
    ("R-08", "goal_fit (muscle gain)", "A muscle-gain goal fits when the dish is protein-rich."),
    ("R-09", "recommended", "Recommended = diet-suitable + allergy-safe + goal-fit."),
    ("R-10", "avoid_allergy", "Hard block: a dish containing the user's allergen class must be avoided."),
    ("R-11", "avoid_diet_violation", "A dish not suitable for the user's diet must be avoided."),
    ("R-12", "final_verdict_avoid", "Any avoid conclusion decides the final verdict (exception priority)."),
    ("R-13", "final_verdict_recommended", "A recommendation stands only if no avoid conclusion exists."),
    ("R-14", "dish_matches_image", "DL bridge: a prediction with confidence ≥ 0.60 is accepted as the dish."),
    ("R-15", "uncertain_prediction", "A prediction below 0.60 is uncertain; no verdict may fire from it."),
    ("R-16", "verdict_for_image", "The verdict for a photo is the final verdict of the matched dish (depth 4)."),
    ("R-17", "meal_candidate_high", "Top-ranked recommendations, defined in a goal-specific way (disjunction)."),
    ("R-18", "meal_candidate_ok", "Recommended but not top-ranked = an ordinary candidate."),
    ("R-19", "safe_swap", "For an avoided dish, a recommended alternative in a shared category."),
    ("R-20", "category_member", "Recursive walk over dish categories and their parents."),
    ("R-21", "shares_ingredient", "Two different dishes sharing an ingredient are related."),
    ("R-22", "daily_pick", "The dish in the user's own photo, when recommended, is the daily pick."),
    ("R-23", "caution_high_sugar_diabetes", "Diabetic users are warned at 20 g of sugar or more."),
    ("R-24", "caution family", "Hypertension: sodium ≥ 800 mg warning. Heart disease: fat ≥ 30 g warning."),
    ("R-25", "portion_advice", "Obesity or a weight-loss goal + a dish of 700 kcal or more → half-portion advice."),
]
add_table(["Rule", "Name", "Meaning"], rules, font=7.8)
p("Source of truth: kb/rules.py.", italic=True, size=9)

footer_pagenum()
out = ROOT / "report" / "KRR_Diet_Recommendation_Project_Report.docx"
doc.save(str(out))
print(f"Saved {out}")
