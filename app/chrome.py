"""Shared chrome for the Diet Check web UI: styles, header, footer,
profile sidebar and the results renderer, used by every page.

The entry point is app/web.py (Streamlit multipage via st.navigation);
the pages live in app/pages/. This module holds everything the pages
share so the design system (full-screen food SVG background, content
flowing directly on the background with no fixed boxes, green
palette, Plus Jakarta Sans) stays identical everywhere.

Behaviour note: the profile form, the pipeline calls and the results
rendering below are the exact code that used to live in the single-page
app/web.py — presentation structure changed, behaviour did not. Custom
profiles are asserted into a FRESH factbase at runtime via
app.pipeline's `user_facts` parameter — kb/facts.py is never edited.
English only, no emojis.
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import quote

import streamlit as st

# The app/engine/kb packages live at the project root. When a page file
# is run as a script (Streamlit puts the page's own folder on sys.path),
# the root is not importable — add it, resolved from this file's
# location so the working directory does not matter.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import pipeline
from engine.terms import C
from kb.facts import build_factbase

DEMO_DATA = PROJECT_ROOT / "demo_data"
BG_SVG = Path(__file__).resolve().parent / "assets" / "bg.svg"

DIETS = ["vegetarian", "vegan", "gluten_free", "nut_free", "low_calorie",
         "diabetic"]
GOALS = ["weight_loss", "muscle_gain", "maintenance"]
CONDITION_LIST = ["none", "diabetes", "hypertension", "obesity", "heart_disease"]
ALLERGY_CLASSES = ["none", "nut", "dairy", "egg", "gluten_grain", "seafood"]

LOGO_SVG = (
    "<svg width='30' height='30' viewBox='0 0 24 24' fill='none'>"
    "<path d='M12 21c-4 0-7-3-7-8 0-5 4-9 12-10-1 8-1 18-5 18z' "
    "fill='#ffffff'/><path d='M5 19c2-5 5-8 10-11' stroke='#0d9d6c' "
    "stroke-width='1.6' stroke-linecap='round'/></svg>"
)

_UPLOAD_SVG = (
    "<svg width='40' height='40' viewBox='0 0 24 24' fill='none'>"
    "<circle cx='12' cy='12' r='11' fill='#e5f5ec'/>"
    "<path d='M12 16.5v-9m0 0L8 11m4-3.5L16 11' stroke='#0d9d6c' "
    "stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/>"
    "<path d='M7 19.5h10' stroke='#0d9d6c' stroke-width='1.8' "
    "stroke-linecap='round'/></svg>"
)

# Page registry, populated by app/web.py before pg.run() so the header
# can render working navigation links on every page.
PAGES: dict = {}


def set_pages(pages: dict) -> None:
    PAGES.clear()
    PAGES.update(pages)


def _background_css() -> str:
    """Full-screen background: the illustrated SVG scene (with its own
    baked-in soft radial lightening behind the content column) as a
    data URI, so no static-file serving is needed on Streamlit
    Cloud."""
    try:
        svg = BG_SVG.read_text(encoding="utf-8")
        uri = "data:image/svg+xml;charset=utf-8," + quote(svg, safe="")
        return (f"background-image: url(\"{uri}\");"
                "background-size: cover;"
                "background-position: center;"
                "background-attachment: fixed;")
    except OSError:
        return "background-color: #e9f6ee;"


def inject_styles() -> None:
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, .stApp, .stApp * {{
    font-family: 'Plus Jakarta Sans', ui-sans-serif, system-ui, sans-serif;
}}
/* Streamlit's own Material icon spans must keep their icon font,
   otherwise the ligature names render as literal text. */
span[data-testid="stIconMaterial"] {{
    font-family: 'Material Symbols Rounded' !important;
}}
.stApp {{
    {_background_css()}
    color: #14342a;
}}
[data-testid="stAppViewContainer"] {{ background: transparent; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}

/* content flows directly on the background: no card, no box.
   Legibility comes from the deep-green ink and the soft radial
   lightening baked into the background SVG itself. */
.block-container {{
    max-width: 880px;
    background: transparent;
    padding: 1.3rem 1.2rem 2.5rem;
    margin-top: 0.5rem;
    margin-bottom: 2rem;
}}

/* sidebar: a barely-there mint wash that blends into the scene */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, rgba(234, 250, 240, 0.66) 0%, rgba(221, 242, 230, 0.45) 100%);
}}
[data-testid="stSidebar"] h2 {{
    color: #0b3d2c;
    font-size: 1.15rem;
    border-left: 5px solid #0d9d6c;
    padding-left: 0.55rem;
}}

/* brand header */
.dc-brand {{ display: flex; align-items: center; gap: 0.9rem; margin-bottom: 0.35rem; }}
.dc-logo {{
    width: 54px; height: 54px; flex: 0 0 54px;
    background: linear-gradient(135deg, #12b981, #0b8a5e);
    border-radius: 16px;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 8px 20px rgba(11, 138, 94, 0.35);
}}
.dc-name {{ font-size: 2rem; font-weight: 800; color: #0b3d2c; line-height: 1.1; letter-spacing: -0.01em; }}
.dc-tag {{ font-size: 0.98rem; color: #40655a; font-weight: 500; margin-top: 0.15rem; }}
.dc-chips {{ margin: 0.8rem 0 0.4rem; display: flex; flex-wrap: wrap; gap: 0.45rem; }}
.dc-chip {{
    font-size: 0.78rem; font-weight: 600; color: #0b6e4f;
    background: #e5f5ec; border: 1px solid rgba(11, 110, 79, 0.22);
    border-radius: 999px; padding: 0.28rem 0.7rem;
}}

/* header navigation pills */
.dc-nav {{ margin: 0.55rem 0 0.2rem; }}
[data-testid="stPageLink"] {{
    background: #e5f5ec;
    border: 1px solid rgba(11, 110, 79, 0.22);
    border-radius: 999px;
    padding: 0.34rem 0.5rem;
    font-weight: 600;
    color: #0b6e4f;
    text-align: center;
    transition: background 0.15s ease;
}}
[data-testid="stPageLink"]:hover {{ background: #d3edde; color: #0b3d2c; }}
[data-testid="stPageLink"] p {{ font-size: 0.88rem; }}
.dc-rule {{ border-top: 1px solid rgba(11, 110, 79, 0.16); margin: 0.7rem 0 1.1rem; }}

/* footer */
.dc-footer {{
    border-top: 1px solid rgba(11, 110, 79, 0.16);
    margin-top: 2.4rem;
    padding-top: 1.1rem;
    text-align: center;
    color: #40655a;
}}
.dc-foot-main {{ font-weight: 700; color: #0b3d2c; font-size: 0.92rem; }}
.dc-foot-team {{ font-size: 0.88rem; margin-top: 0.2rem; }}
.dc-foot-small {{ font-size: 0.78rem; margin-top: 0.35rem; color: #5d7d71; }}

/* landing hero */
.dc-hero {{ text-align: center; padding: 1.2rem 0 0.4rem; }}
.dc-hero-title {{
    font-size: 2.7rem; font-weight: 800; color: #0b3d2c;
    line-height: 1.12; letter-spacing: -0.015em; margin: 0.4rem 0 0.7rem;
}}
.dc-hero-sub {{
    font-size: 1.08rem; color: #40655a; font-weight: 500;
    max-width: 620px; margin: 0 auto; line-height: 1.55;
}}
.dc-hero .dc-chips {{ justify-content: center; }}

/* step strip */
.dc-step-num {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 30px; height: 30px; border-radius: 999px;
    background: #0d9d6c; color: #ffffff; font-weight: 800; font-size: 0.95rem;
    margin-bottom: 0.45rem;
}}

/* section headings */
.stApp h2 {{
    color: #0b3d2c;
    font-size: 1.3rem;
    font-weight: 700;
    border-left: 5px solid #0d9d6c;
    padding-left: 0.6rem;
    margin-top: 0.6rem;
}}
.stApp h3 {{ color: #0b4d33; font-size: 1.08rem; font-weight: 700; }}

/* buttons */
.stButton > button {{
    background: #0d9d6c;
    color: #ffffff;
    border: none;
    border-radius: 999px;
    padding: 0.55rem 1.5rem;
    font-weight: 700;
    width: 100%;
    box-shadow: 0 8px 18px rgba(13, 157, 108, 0.28);
    transition: background 0.15s ease, transform 0.15s ease;
}}
.stButton > button:hover {{ background: #0b8a5e; color: #ffffff; transform: translateY(-1px); }}
.stButton > button:active {{ background: #097350; color: #ffffff; }}

/* verdict + info alerts: soft tinted status bands that blend with
   the background (colour coding kept, hard card chrome removed) */
[data-testid="stAlert"] {{
    border-radius: 14px;
    border: 1px solid rgba(11, 61, 44, 0.08);
    font-weight: 600;
    box-shadow: none;
}}

/* inputs */
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {{
    border-radius: 10px;
    border-color: rgba(11, 110, 79, 0.3);
    background: rgba(255, 255, 255, 0.92);
}}

/* drag-and-drop photo dropzone: large, obvious, on-brand */
.dc-drop-head {{ text-align: center; margin: 0.2rem 0 0.6rem; }}
.dc-drop-title {{ font-size: 1.12rem; font-weight: 800; color: #0b3d2c; margin-top: 0.35rem; }}
.dc-drop-sub {{ font-size: 0.9rem; color: #40655a; font-weight: 500; }}
[data-testid="stFileUploaderDropzone"] {{
    border: 2px dashed rgba(13, 157, 108, 0.55);
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.30);
    min-height: 190px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.6rem 1rem;
}}
[data-testid="stFileUploaderDropzone"]:hover {{
    background: rgba(229, 245, 236, 0.55);
    border-color: rgba(13, 157, 108, 0.85);
}}

/* expander + code (reasoning trace): an open section led by a
   divider line, not a box */
[data-testid="stExpander"] {{
    border: none;
    border-top: 1px solid rgba(11, 110, 79, 0.16);
    border-radius: 0;
    background: transparent;
    box-shadow: none;
}}
/* Streamlit 1.68 draws the expander outline on the child <details>
   element, not on the stExpander wrapper: strip it there too. */
[data-testid="stExpander"] details {{
    border: none;
    border-radius: 0;
    background: transparent;
}}
[data-testid="stExpander"] summary {{ font-weight: 600; color: #0b4d33; }}
.stCode, pre {{ border-radius: 12px; }}

/* section containers: the pages use plain st.container() with no
   border argument, so sections are open groupings held together by
   spacing and headings on the background, never boxes sitting on
   it. (In Streamlit 1.68 a bordered container is a stVerticalBlock
   carrying the border itself; there is no wrapper testid to
   restyle, which is why the border is removed at the source.) */

@media (max-width: 640px) {{
    .block-container {{ padding: 1rem 0.9rem 1.6rem; margin-top: 0.3rem; }}
    .dc-name {{ font-size: 1.55rem; }}
    .dc-logo {{ width: 44px; height: 44px; flex-basis: 44px; border-radius: 13px; }}
    .dc-hero-title {{ font-size: 1.9rem; }}
    .dc-hero-sub {{ font-size: 0.98rem; }}
    [data-testid="stFileUploaderDropzone"] {{ min-height: 150px; }}
}}
</style>
""",
        unsafe_allow_html=True,
    )


def header() -> None:
    """Brand bar + navigation pills. Rendered at the top of every page."""
    st.markdown(
        f"""
<div class="dc-brand">
  <div class="dc-logo">{LOGO_SVG}</div>
  <div>
    <div class="dc-name">Diet Check</div>
    <div class="dc-tag">Restaurant Menu &amp; Diet Recommendation System</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    if PAGES:
        labels = [("home", "Home"), ("check", "Check a Dish"),
                  ("menu", "Menu Browser"), ("how", "How It Works")]
        present = [(k, lbl) for k, lbl in labels if k in PAGES]
        cols = st.columns(len(present))
        for col, (key, label) in zip(cols, present):
            with col:
                st.page_link(PAGES[key], label=label)
    st.markdown('<div class="dc-rule"></div>', unsafe_allow_html=True)


def footer() -> None:
    """Project footer. Rendered at the bottom of every page."""
    st.markdown(
        """
<div class="dc-footer">
  <div class="dc-foot-main">Restaurant Menu &amp; Diet Recommendation
  System · AIC372 KRR, COMSATS University Islamabad, Attock Campus</div>
  <div class="dc-foot-team">Team: Abdul Wahid · Faseeh · Daniyal Badshah</div>
  <div class="dc-foot-small">Model: ResNet-18 · Knowledge base: 597 facts ·
  25 rules · Nutrition values are per-serving estimates for a course
  project; this system is not medical or dietary advice.</div>
</div>
""",
        unsafe_allow_html=True,
    )


def chips() -> None:
    st.markdown(
        """
<div class="dc-chips">
  <span class="dc-chip">CNN dish recognition · 25 classes</span>
  <span class="dc-chip">Knowledge base · 597 facts</span>
  <span class="dc-chip">25 rules · full reasoning trace</span>
</div>
""",
        unsafe_allow_html=True,
    )


def dropzone_header() -> None:
    st.markdown(
        f"""
<div class="dc-drop-head">
  <div>{_UPLOAD_SVG}</div>
  <div class="dc-drop-title">Drag and drop a dish photo here</div>
  <div class="dc-drop-sub">or click Browse files below · JPG, JPEG, PNG
  or WebP</div>
</div>
""",
        unsafe_allow_html=True,
    )


def menu_dishes() -> list[str]:
    fb = build_factbase()
    return sorted({f.term.args[0] for f in fb if f.term.functor == "dish"})


def _custom_profile() -> tuple[str, list]:
    """Render the custom-profile form; return (user_id, user_facts)."""
    diet = st.selectbox("Diet", DIETS, key="cust_diet")
    goal = st.selectbox("Goal", GOALS, key="cust_goal")
    conditions = st.multiselect("Health conditions", CONDITION_LIST,
                                default=["none"], key="cust_conditions")
    allergy = st.selectbox("Allergy (ingredient class)", ALLERGY_CLASSES,
                           key="cust_allergy")
    bmi = st.number_input("BMI", min_value=10.0, max_value=60.0, value=24.0,
                          step=0.1, key="cust_bmi")
    facts = [C("user_diet", "custom_user", diet),
             C("user_goal", "custom_user", goal),
             C("user_bmi", "custom_user", float(bmi))]
    chosen = [c for c in conditions if c != "none"] or ["none"]
    for condition in chosen:
        facts.append(C("user_condition", "custom_user", condition))
    if allergy != "none":
        facts.append(C("user_allergy", "custom_user", allergy))
    return "custom_user", facts


def profile_sidebar() -> tuple[str, list | None]:
    """Render the profile picker in the sidebar (shared by both checker
    pages, with shared widget keys so the choice survives navigation).
    Returns (user_id, user_facts or None for a demo user)."""
    with st.sidebar:
        st.header("Your profile")
        profile_kind = st.radio("Profile", ["Demo user", "Custom profile"],
                                horizontal=True, key="profile_kind")
        user_facts = None
        if profile_kind == "Demo user":
            user = st.selectbox("Demo user", list(pipeline.DEMO_USERS),
                                key="demo_user", help=(
                "ali: vegetarian, muscle gain | sara: nut allergy, weight "
                "loss, hypertension | bilal: diabetes, maintenance"))
        else:
            user, user_facts = _custom_profile()
        st.caption("The profile is asserted as facts and matched against "
                   "the dish by the rule engine.")
    return user, user_facts


def show_package(pkg: dict, image=None) -> None:
    if image is not None:
        st.image(image, caption="Submitted photo", width="stretch")
    if pkg.get("predictions"):
        st.subheader("Prediction (top-3)")
        for label, conf in pkg["predictions"]:
            st.write(f"- {label}: {conf:.3f}")
    if pkg.get("dish"):
        conf = pkg.get("confidence")
        suffix = f" at confidence {conf:.3f}" if conf is not None else ""
        st.subheader(f"Dish: {pkg['dish']}{suffix}")
    verdict = pkg.get("verdict")
    if verdict == "recommended":
        st.success("Verdict: RECOMMENDED for this user")
    elif verdict == "avoid":
        st.error("Verdict: AVOID for this user")
    elif pkg.get("uncertain"):
        st.warning("Verdict: UNCERTAIN. The model's confidence is below "
                   "the 0.60 threshold (R-15), so no verdict is derived.")
    else:
        st.warning("Verdict: no verdict derivable. The dish is neither "
                   "recommended nor in the avoid class for this user.")
    if pkg.get("cautions"):
        st.subheader("Cautions")
        for caution in pkg["cautions"]:
            st.write(f"- {caution}")
    if pkg.get("portion_advice"):
        st.subheader("Portion advice")
        for advice in pkg["portion_advice"]:
            st.write(f"- {advice}")
    if pkg.get("alternatives"):
        st.subheader(f"Alternatives ({pkg['alternatives_kind']})")
        st.write(", ".join(pkg["alternatives"]))
    with st.expander("Why: full reasoning trace"):
        st.code(pkg["explanation"])
    st.subheader("Recommended meal combination for this profile")
    mc = pkg.get("meal_candidates") or {"high": [], "ok": []}
    st.write("Top-ranked (high): " + (", ".join(mc["high"]) or "none"))
    st.write("Also recommended (ok): " + (", ".join(mc["ok"]) or "none"))
