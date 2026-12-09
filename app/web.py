"""Web UI for the Restaurant Menu & Diet Recommendation System (Streamlit).

Run with the project virtualenv (Streamlit + torch live there):

    .venv/bin/streamlit run app/web.py

One page: pick a demo profile (ali / sara / bilal) or build a custom
profile, then either upload / pick a dish photo or choose a dish from
the menu. The results panel shows the prediction, the conflict-resolved
verdict, the full reasoning trace, cautions, portion advice,
alternatives and a recommended meal combination for the profile.

Custom profiles are asserted into a FRESH factbase at runtime via
app.pipeline's `user_facts` parameter — kb/facts.py is never edited.
English only, no emojis.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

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

DIETS = ["vegetarian", "vegan", "gluten_free", "nut_free", "low_calorie",
         "diabetic"]
GOALS = ["weight_loss", "muscle_gain", "maintenance"]
CONDITION_LIST = ["none", "diabetes", "hypertension", "obesity", "heart_disease"]
ALLERGY_CLASSES = ["none", "nut", "dairy", "egg", "gluten_grain", "seafood"]


def _menu_dishes() -> list[str]:
    fb = build_factbase()
    return sorted({f.term.args[0] for f in fb if f.term.functor == "dish"})


def _custom_profile() -> tuple[str, list]:
    """Render the custom-profile form; return (user_id, user_facts)."""
    diet = st.selectbox("Diet", DIETS)
    goal = st.selectbox("Goal", GOALS)
    conditions = st.multiselect("Health conditions", CONDITIONS_LIST, default=["none"])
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
    st.set_page_config(page_title="Restaurant Menu & Diet Recommendation",
                       layout="centered")
    st.title("Restaurant Menu & Diet Recommendation System")
    st.write("A photo is classified by the deep-learning model; the "
             "prediction becomes a symbolic fact and the knowledge base "
             "reasons about whether the dish suits your profile.")

    st.header("1. Your profile")
    profile_kind = st.radio("Profile", ["Demo user", "Custom profile"])
    user_facts = None
    if profile_kind == "Demo user":
        user = st.selectbox("Demo user", list(pipeline.DEMO_USERS), help=(
            "ali: vegetarian, muscle gain | sara: nut allergy, weight "
            "loss, hypertension | bilal: diabetes, maintenance"))
    else:
        user, user_facts = _custom_profile()

    st.header("2. Dish input")
    mode = st.radio("Input mode", ["Photo", "Pick a dish from the menu"])
    if mode == "Pick a dish from the menu":
        dish = st.selectbox("Dish", _menu_dishes())
        if st.button("Reason about this dish"):
            pkg = pipeline.analyse_dish(user, dish, user_facts=user_facts)
            _show_package(pkg)
        return

    source = st.radio("Photo source", ["Pick a demo photo", "Upload a photo"])
    image_path = None
    uploaded_bytes = None
    if source == "Pick a demo photo":
        names = sorted(p.name for p in DEMO_DATA.glob("*.jpg"))
        picked = st.selectbox("Demo photo", names)
        image_path = DEMO_DATA / picked
    else:
        uploaded = st.file_uploader("Dish photo", type=["jpg", "jpeg", "png"])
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
