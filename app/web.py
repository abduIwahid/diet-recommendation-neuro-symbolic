"""Web UI for Diet Check — the Restaurant Menu & Diet Recommendation
System (Streamlit).

Run with the project virtualenv (Streamlit + torch live there):

    .venv/bin/streamlit run app/web.py

One page: pick a demo profile (ali / sara / bilal) or build a custom
profile in the sidebar, then either upload / pick a dish photo or
choose a dish from the menu. The results panel shows the prediction,
the conflict-resolved verdict, the full reasoning trace, cautions,
portion advice, alternatives and a recommended meal combination for
the profile.

Presentation: full-screen illustrated food background
(app/assets/bg.svg, embedded as a data URI so it works identically
locally and on Streamlit Cloud) under a uniform scrim, frosted
content cards, fresh green/teal palette, Plus Jakarta Sans.

Custom profiles are asserted into a FRESH factbase at runtime via
app.pipeline's `user_facts` parameter — kb/facts.py is never edited.
English only, no emojis.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

import streamlit as st

# The app/engine/kb packages live at the project root. When this file is
# run as a script (e.g. by Streamlit Cloud, which puts this file's own
# folder on sys.path), the root is not importable — add it, resolved
# from this file's location so the working directory does not matter.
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

_LOGO_SVG = (
    "<svg width='30' height='30' viewBox='0 0 24 24' fill='none'>"
    "<path d='M12 21c-4 0-7-3-7-8 0-5 4-9 12-10-1 8-1 18-5 18z' "
    "fill='#ffffff'/><path d='M5 19c2-5 5-8 10-11' stroke='#0d9d6c' "
    "stroke-width='1.6' stroke-linecap='round'/></svg>"
)


def _background_css() -> str:
    """Full-screen background: the illustrated SVG scene (with its own
    baked-in white scrim) as a data URI, so no static-file serving is
    needed on Streamlit Cloud."""
    try:
        svg = BG_SVG.read_text(encoding="utf-8")
        uri = "data:image/svg+xml;charset=utf-8," + quote(svg, safe="")
        return (f"background-image: url(\"{uri}\");"
                "background-size: cover;"
                "background-position: center;"
                "background-attachment: fixed;")
    except OSError:
        return "background-color: #e9f6ee;"


def _inject_styles() -> None:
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

/* frosted content card */
.block-container {{
    max-width: 880px;
    background: rgba(255, 255, 255, 0.88);
    -webkit-backdrop-filter: blur(16px) saturate(1.25);
    backdrop-filter: blur(16px) saturate(1.25);
    border: 1px solid rgba(11, 110, 79, 0.14);
    border-radius: 26px;
    box-shadow: 0 24px 60px rgba(11, 61, 44, 0.16);
    padding: 2.1rem 2.4rem 2.5rem;
    margin-top: 1.6rem;
    margin-bottom: 2rem;
}}

/* sidebar */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #eafaf0 0%, #ddf2e6 100%);
    border-right: 1px solid rgba(11, 110, 79, 0.14);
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

/* verdict + info alerts */
[data-testid="stAlert"] {{
    border-radius: 14px;
    border-left: 6px solid rgba(11, 61, 44, 0.35);
    font-weight: 600;
    box-shadow: 0 6px 16px rgba(11, 61, 44, 0.08);
}}

/* inputs */
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {{
    border-radius: 10px;
    border-color: rgba(11, 110, 79, 0.3);
    background: rgba(255, 255, 255, 0.92);
}}
[data-testid="stFileUploaderDropzone"] {{
    border: 2px dashed rgba(13, 157, 108, 0.45);
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.65);
}}

/* expander + code (reasoning trace) */
[data-testid="stExpander"] {{
    border: 1px solid rgba(11, 110, 79, 0.2);
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.6);
}}
[data-testid="stExpander"] summary {{ font-weight: 600; color: #0b4d33; }}
.stCode, pre {{ border-radius: 12px; }}

/* bordered section containers */
[data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 18px;
    border-color: rgba(11, 110, 79, 0.18);
    background: rgba(255, 255, 255, 0.55);
}}

@media (max-width: 640px) {{
    .block-container {{ padding: 1.25rem 1.05rem 1.6rem; margin-top: 0.7rem; border-radius: 20px; }}
    .dc-name {{ font-size: 1.55rem; }}
    .dc-logo {{ width: 44px; height: 44px; flex-basis: 44px; border-radius: 13px; }}
}}
</style>
""",
        unsafe_allow_html=True,
    )


def _brand_header() -> None:
    st.markdown(
        f"""
<div class="dc-brand">
  <div class="dc-logo">{_LOGO_SVG}</div>
  <div>
    <div class="dc-name">Diet Check</div>
    <div class="dc-tag">Restaurant Menu &amp; Diet Recommendation System</div>
  </div>
</div>
<div class="dc-chips">
  <span class="dc-chip">CNN dish recognition · 25 classes</span>
  <span class="dc-chip">Knowledge base · 597 facts</span>
  <span class="dc-chip">25 rules · full reasoning trace</span>
</div>
""",
        unsafe_allow_html=True,
    )
    st.caption("A photo is classified by the deep-learning model; the "
               "prediction becomes a symbolic fact and the knowledge base "
               "reasons about whether the dish suits your profile.")


def _menu_dishes() -> list[str]:
    fb = build_factbase()
    return sorted({f.term.args[0] for f in fb if f.term.functor == "dish"})


def _custom_profile() -> tuple[str, list]:
    """Render the custom-profile form; return (user_id, user_facts)."""
    diet = st.selectbox("Diet", DIETS)
    goal = st.selectbox("Goal", GOALS)
    conditions = st.multiselect("Health conditions", CONDITION_LIST, default=["none"])
    allergy = st.selectbox("Allergy (ingredient class)", ALLERGY_CLASSES)
    bmi = st.number_input("BMI", min_value=10.0, max_value=60.0, value=24.0,
                          step=0.1)
    facts = [C("user_diet", "custom_user", diet),
             C("user_goal", "custom_user", goal),
             C("user_bmi", "custom_user", float(bmi))]
    chosen = [c for c in conditions if c != "none"] or ["none"]
    for condition in chosen:
        facts.append(C("user_condition", "custom_user", condition))
    if allergy != "none":
        facts.append(C("user_allergy", "custom_user", allergy))
    return "custom_user", facts


def _show_package(pkg: dict, image=None) -> None:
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
        st.warning("Verdict: UNCERTAIN — the model's confidence is below "
                   "the 0.60 threshold (R-15), so no verdict is derived.")
    else:
        st.warning("Verdict: no verdict derivable — the dish is neither "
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
    with st.expander("Why — full reasoning trace"):
        st.code(pkg["explanation"])
    st.subheader("Recommended meal combination for this profile")
    mc = pkg.get("meal_candidates") or {"high": [], "ok": []}
    st.write("Top-ranked (high): " + (", ".join(mc["high"]) or "none"))
    st.write("Also recommended (ok): " + (", ".join(mc["ok"]) or "none"))


def main() -> None:
    st.set_page_config(
        page_title="Diet Check — Restaurant Menu & Diet Recommendation",
        layout="centered")
    _inject_styles()
    _brand_header()

    with st.sidebar:
        st.header("Your profile")
        profile_kind = st.radio("Profile", ["Demo user", "Custom profile"],
                                horizontal=True)
        user_facts = None
        if profile_kind == "Demo user":
            user = st.selectbox("Demo user", list(pipeline.DEMO_USERS), help=(
                "ali: vegetarian, muscle gain | sara: nut allergy, weight "
                "loss, hypertension | bilal: diabetes, maintenance"))
        else:
            user, user_facts = _custom_profile()
        st.caption("The profile is asserted as facts and matched against "
                   "the dish by the rule engine.")

    st.header("Dish input")
    with st.container(border=True):
        mode = st.radio("Input mode", ["Photo", "Pick a dish from the menu"],
                        horizontal=True)
        if mode == "Pick a dish from the menu":
            dish = st.selectbox("Dish", _menu_dishes())
            if st.button("Reason about this dish"):
                pkg = pipeline.analyse_dish(user, dish, user_facts=user_facts)
                _show_package(pkg)
            return

        source = st.radio("Photo source",
                          ["Pick a demo photo", "Upload a photo"],
                          horizontal=True)
        image_path = None
        uploaded_bytes = None
        if source == "Pick a demo photo":
            names = sorted(p.name for p in DEMO_DATA.glob("*.jpg"))
            picked = st.selectbox("Demo photo", names)
            image_path = DEMO_DATA / picked
        else:
            uploaded = st.file_uploader("Dish photo",
                                        type=["jpg", "jpeg", "png"])
            if uploaded is not None:
                uploaded_bytes = uploaded.getvalue()
                suffix = Path(uploaded.name).suffix or ".jpg"
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                tmp.write(uploaded_bytes)
                tmp.close()
                image_path = Path(tmp.name)

        if image_path is not None and st.button("Classify and reason"):
            try:
                pkg = pipeline.analyse_image(image_path, user,
                                             user_facts=user_facts)
            except ImportError as exc:
                st.error(str(exc))
                return
            except FileNotFoundError as exc:
                st.error(str(exc))
                return
            _show_package(pkg, image=uploaded_bytes or str(image_path))


if __name__ == "__main__":
    main()
