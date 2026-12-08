"""Demo-query tests (Q1-Q7) plus pipeline-level integration tests.

Expectations were hand-derived from kb/facts.py / kb/rules.py:

- Ali (vegetarian, muscle_gain): recommended = vegetarian-safe AND
  protein >= 25 g -> exactly {quinoa_bowl (27 g), egg_white_omelette (26 g)}.
- Sara (low_calorie diet cap 550, weight_loss cap 550, nut allergy):
  recommended = every dish <= 550 kcal except the two nut dishes
  (pad_thai via peanut, oatmeal via walnuts) and dishes over the cap.
  Her safe_swap set for pad_thai equals that recommended set, because
  every recommended dish shares at least the root category 'dish' (R-20).
- Bilal (diabetic diet cap 650, maintenance): meal_candidate splits into
  protein-rich 'high' dishes and the remaining recommended 'ok' dishes.
- Portion advice (R-25, AS BUILT): fires on condition obesity OR goal
  weight_loss for dishes >= 700 kcal. Bilal's BMI is 31.2 but his stored
  condition is diabetes and his goal is maintenance, and R-25 does not
  read user_bmi — so bilal gets NO portion advice. That is the built
  behaviour and this suite pins it deliberately.

The Q4 test uses the REAL model (models/predict.py) on the REAL demo
image demo_data/pizza_01.jpg. It is meant to run under the project
.venv python, where torch is installed; if torch is missing the test
fails loudly (AssertionError via importorskip is NOT used on purpose —
see the module-level guard below).
"""
import pytest

from app import pipeline
from engine.backward import Solver, find_all
from engine.forward import forward_chain
from engine.integrate import integrate_predictions
from engine.terms import C, V
from engine.tracer import explain_final_verdict, render_proof
from kb.facts import build_factbase
from kb.rules import build_rulebase

SARA_RECOMMENDED = {
    "caesar_salad", "chicken_curry", "chicken_wings", "chocolate_cake",
    "dumplings", "egg_white_omelette", "french_fries", "fried_rice",
    "fruit_salad", "greek_salad", "grilled_chicken", "grilled_fish",
    "grilled_salmon", "hamburger", "hot_dog", "ice_cream", "pancakes",
    "pho", "quinoa_bowl", "ramen", "spring_rolls", "steak",
    "steamed_vegetables", "sushi", "tacos", "vegetable_soup",
}

BILAL_HIGH = {
    "chicken_curry", "chicken_wings", "club_sandwich", "egg_white_omelette",
    "grilled_chicken", "grilled_fish", "grilled_salmon", "hamburger",
    "lasagna", "pho", "quinoa_bowl", "spaghetti_bolognese", "steak",
}
BILAL_OK = {
    "caesar_salad", "chocolate_cake", "dumplings", "french_fries",
    "fried_rice", "fruit_salad", "greek_salad", "hot_dog", "ice_cream",
    "nachos", "oatmeal", "pad_thai", "pancakes", "ramen", "spring_rolls",
    "steamed_vegetables", "sushi", "tacos", "vegetable_soup",
}


@pytest.fixture(scope="module")
def kb():
    fb, rb = build_factbase(), build_rulebase()
    return fb, rb, Solver(fb, rb)


def _set(fb, rb, goal, var="Dish"):
    return {str(b[var]) for b in find_all(fb, rb, goal)}


# ----------------------------------------------------------------------
# Q1 — recommended for ali, exact set
# ----------------------------------------------------------------------
def test_q1_recommended_for_ali_exact_set(kb):
    fb, rb, _ = kb
    assert _set(fb, rb, C("recommended", V("Dish"), "ali")) == {
        "quinoa_bowl", "egg_white_omelette"}


# ----------------------------------------------------------------------
# Q2 — why-trace for a recommendation contains R-09
# ----------------------------------------------------------------------
def test_q2_why_trace_contains_r09(kb):
    _fb, _rb, solver = kb
    results = solver.query(C("recommended", "quinoa_bowl", "ali"))
    assert results
    text = render_proof(results[0][1])
    assert "RULE R-09" in text
    assert "protein_g(quinoa_bowl, 27)" in text  # the R-08/R-06 evidence


# ----------------------------------------------------------------------
# Q3 — sara / pad_thai: avoid(allergy) + conflict explanation
# ----------------------------------------------------------------------
def test_q3_sara_pad_thai_avoid_and_conflict(kb):
    fb, rb, solver = kb
    assert solver.provable(C("avoid", "pad_thai", "sara", "allergy"))
    assert solver.provable(C("final_verdict", "pad_thai", "sara", "avoid"))
    explanation = explain_final_verdict(fb, rb, "pad_thai", "sara")
    assert "RULE R-10" in explanation or "avoid(pad_thai, sara, allergy)" in explanation
    assert "CONFLICT" in explanation
    assert "final_verdict = avoid" in explanation


def test_q3_pipeline_profile_package():
    pkg = pipeline.analyse_dish("sara", "pad_thai")
    assert pkg["verdict"] == "avoid"
    assert "CONFLICT" in pkg["explanation"]
    assert "grilled_chicken" in pkg["alternatives"]


# ----------------------------------------------------------------------
# Q4 — real image verdict via the real model (run under .venv python)
# ----------------------------------------------------------------------
def test_q4_real_predict_pizza_for_bilal():
    try:
        import torch  # noqa: F401
    except ImportError as exc:  # must NOT silently pass
        raise AssertionError(
            "torch is unavailable: run this suite with the project venv "
            "(.venv/bin/python -m pytest tests/) so the Q4 image test "
            "exercises the real model") from exc
    from pathlib import Path
    image = Path(__file__).resolve().parent.parent / "demo_data" / "pizza_01.jpg"
    assert image.exists()
    pkg = pipeline.analyse_image(image, "bilal")
    assert pkg["predictions"][0][0] == "pizza"          # real model output
    assert pkg["predictions"][0][1] > 0.90
    assert pkg["dish"] == "pizza"
    assert pkg["matched"] is True
    assert pkg["uncertain"] is False
    # pizza is 850 kcal, over bilal's 650 diabetic cap -> not recommended;
    # it violates no diet class and no allergy -> not avoid either.
    assert pkg["verdict"] is None
    assert "No proof found" in pkg["explanation"]


def test_q4_pipeline_chocolate_cake_for_bilal_caution_and_recommended():
    pkg = pipeline.analyse_dish("bilal", "chocolate_cake")
    assert pkg["verdict"] == "recommended"
    assert pkg["cautions"] == ["high_sugar_diabetes"]


# ----------------------------------------------------------------------
# Q5 — forward chaining derives a rich model
# ----------------------------------------------------------------------
def test_q5_forward_chain_derived_count_over_1000(kb):
    fb, rb, _ = kb
    result = forward_chain(fb, rb)
    assert len(result.derived) > 1000
    assert len(result.firings) == len(result.derived)


# ----------------------------------------------------------------------
# Q6 — safe_swap for sara / pad_thai returns recommended alternatives
# ----------------------------------------------------------------------
def test_q6_safe_swap_sara_pad_thai_exact_set(kb):
    fb, rb, _ = kb
    alts = _set(fb, rb, C("safe_swap", "pad_thai", V("Alt"), "sara"), "Alt")
    assert alts == SARA_RECOMMENDED
    assert "grilled_chicken" in alts
    assert "pad_thai" not in alts


# ----------------------------------------------------------------------
# Q7 — vegan dessert under 300 kcal fails gracefully
# ----------------------------------------------------------------------
def test_q7_vegan_dessert_under_300_fails_gracefully(kb):
    _fb, _rb, solver = kb
    assert pipeline.vegan_desserts_under(300) == []
    # the two dessert dishes fail for distinct, checkable reasons:
    assert not solver.provable(C("suitable_for", "ice_cream", "vegan"))  # dairy/egg, 280 kcal
    assert not solver.provable(C("suitable_for", "chocolate_cake", "vegan"))


# ----------------------------------------------------------------------
# Health cautions (R-23 / R-24) through the pipeline
# ----------------------------------------------------------------------
def test_diabetes_caution_bilal_chocolate_cake(kb):
    _fb, _rb, solver = kb
    assert solver.provable(C("caution", "chocolate_cake", "bilal",
                             "high_sugar_diabetes"))
    pkg = pipeline.analyse_dish("bilal", "chocolate_cake")
    assert "high_sugar_diabetes" in pkg["cautions"]


def test_hypertension_sodium_caution_sara_high_sodium_dish(kb):
    _fb, _rb, solver = kb
    assert solver.provable(C("caution", "ramen", "sara",
                             "high_sodium_hypertension"))  # 1800 mg sodium
    pkg = pipeline.analyse_dish("sara", "ramen")
    assert pkg["cautions"] == ["high_sodium_hypertension"]
    assert not solver.provable(C("caution", "steamed_vegetables", "sara",
                                 "high_sodium_hypertension"))


# ----------------------------------------------------------------------
# Portion advice (R-25) — as-built behaviour
# ----------------------------------------------------------------------
def test_portion_advice_as_built(kb):
    _fb, _rb, solver = kb
    # sara: weight_loss goal + pizza at 850 kcal -> half_portion
    assert solver.provable(C("portion_advice", "pizza", "sara", "half_portion"))
    # bilal: BMI 31.2 (obesity range) BUT condition=diabetes, goal=maintenance,
    # and R-25 keys on condition/goal, not BMI -> no portion advice as built.
    assert not solver.provable(C("portion_advice", "pizza", "bilal", "half_portion"))
    pkg = pipeline.analyse_dish("sara", "pizza")
    assert pkg["portion_advice"] == ["half_portion"]


# ----------------------------------------------------------------------
# Recursion / joins
# ----------------------------------------------------------------------
def test_category_member_recursion_reaches_root_dish(kb):
    fb, rb, solver = kb
    roots = _set(fb, rb, C("category_member", "grilled_chicken", V("Root")), "Root")
    assert roots == {"grilled", "main", "dish"}
    assert solver.provable(C("category_member", "grilled_chicken", "dish"))


def test_shares_ingredient_pair(kb):
    fb, rb, _ = kb
    partners = _set(fb, rb, C("shares_ingredient", "pizza", V("D2"), "cheese"), "D2")
    assert partners == {"hamburger", "lasagna", "nachos", "tacos"}


# ----------------------------------------------------------------------
# Daily pick (R-22) + uncertain predictions (R-15)
# ----------------------------------------------------------------------
def test_daily_pick_from_confident_image(kb):
    fb, rb, _ = kb
    integrate_predictions(fb, [("grilled_chicken", 0.88)], "img_daily", user="sara")
    solver = Solver(fb, rb)
    assert solver.provable(C("daily_pick", "sara", "grilled_chicken"))


def test_uncertain_fake_prediction_yields_no_verdict():
    pkg = pipeline.analyse_predictions([("sushi", 0.45)], "bilal",
                                       image_id="img_fake")
    assert pkg["uncertain"] is True
    assert pkg["matched"] is False
    assert pkg["dish"] is None
    assert pkg["verdict"] is None


def test_confident_fake_prediction_flows_to_verdict():
    pkg = pipeline.analyse_predictions([("pad_thai", 0.92), ("ramen", 0.31)],
                                       "sara", image_id="img_conf")
    assert pkg["dish"] == "pad_thai"
    assert pkg["verdict"] == "avoid"  # allergy exception beats the photo match


# ----------------------------------------------------------------------
# Meal candidate ranking (R-17 high vs R-18 ok)
# ----------------------------------------------------------------------
def test_meal_candidate_high_vs_ok_split_bilal(kb):
    fb, rb, _ = kb
    assert _set(fb, rb, C("meal_candidate", V("Dish"), "bilal", "high")) == BILAL_HIGH
    assert _set(fb, rb, C("meal_candidate", V("Dish"), "bilal", "ok")) == BILAL_OK
    assert not (BILAL_HIGH & BILAL_OK)


def test_meal_candidate_ali_all_high_none_ok():
    pkg = pipeline.analyse_dish("ali", "quinoa_bowl")
    assert pkg["meal_candidates"]["high"] == ["egg_white_omelette", "quinoa_bowl"]
    assert pkg["meal_candidates"]["ok"] == []


def test_sara_recommended_exact_set(kb):
    fb, rb, _ = kb
    assert _set(fb, rb, C("recommended", V("Dish"), "sara")) == SARA_RECOMMENDED


# ----------------------------------------------------------------------
# Custom profile asserted at runtime (web UI path; kb/facts.py untouched)
# ----------------------------------------------------------------------
def test_custom_profile_runtime_facts():
    facts = [C("user_diet", "custom_user", "vegetarian"),
             C("user_goal", "custom_user", "muscle_gain"),
             C("user_condition", "custom_user", "none")]
    pkg = pipeline.analyse_dish("custom_user", "quinoa_bowl", user_facts=facts)
    assert pkg["verdict"] == "recommended"
    pkg2 = pipeline.analyse_dish("custom_user", "steak", user_facts=facts)
    assert pkg2["verdict"] == "avoid"  # beef violates the vegetarian diet (R-11)
