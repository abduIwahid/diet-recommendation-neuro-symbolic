"""How It Works: the neuro-symbolic pipeline, the model, the engine,
the 25 rules grouped by job, and the honest limitations.

All numbers on this page are the project's measured, verified results
(the same figures as the project report and README): 77.0% top-1 test
accuracy on 2,500 images, 597 knowledge-base facts, 25 rules, 1,145
facts derived by forward chaining at fixpoint, 55 of 55 tests passing.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import chrome

chrome.header()

st.header("How Diet Check works")
st.write("Diet Check is a neuro-symbolic system. A neural network does "
         "the seeing; a symbolic knowledge base and a hand-written "
         "inference engine do the reasoning. The network's prediction "
         "is never the final answer: it becomes one more fact that the "
         "rules can accept, qualify or overrule, and every conclusion "
         "carries the proof of how it was reached.")

FIG = PROJECT_ROOT / "report" / "figs" / "fig_architecture.png"
if FIG.exists():
    st.image(str(FIG), caption="System architecture: photo to CNN to "
             "symbolic facts to verdict, with the reasoning trace kept "
             "at every step.", width="stretch")

st.header("The pipeline, step by step")
steps = [
    ("1 · Photo in", "A dish photo arrives from the dropzone, the demo "
     "photos, or a dish is picked directly from the menu."),
    ("2 · CNN prediction", "ResNet-18 returns its top-3 dish labels "
     "with confidence scores."),
    ("3 · Prediction becomes a fact", "The top prediction is asserted "
     "as a symbolic fact (predicted_dish, with its confidence as "
     "provenance) next to the stored facts and your profile facts."),
    ("4 · Rules reason", "The engine answers queries by backward "
     "chaining over the 25 rules; allergy and diet avoids are derived "
     "alongside recommendations."),
    ("5 · Conflicts resolved", "If a dish is both recommended and in "
     "the avoid class, the conflict rules decide: avoid wins (R-12), "
     "and the trace prints a CONFLICT line saying so."),
    ("6 · Verdict out", "You get the verdict, cautions, portion "
     "advice, safer alternatives, a recommended meal combination, and "
     "the full reasoning trace as the explanation."),
]
for title, text in steps:
    st.markdown(f"**{title}**")
    st.write(text)

st.header("The model")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Test accuracy (top-1)", "77.0%")
m2.metric("Test images", "2,500")
m3.metric("Dish classes", "25")
m4.metric("Validation accuracy", "72.4%")
st.write("ResNet-18 trained on a 25-class subset of Food-101. An "
         "independent re-check of the finished model on 100 fresh "
         "images scored 80 of 100. Honest scaling note: to fit a CPU "
         "budget the ImageNet backbone stayed frozen and only the "
         "classifier head was trained, on cached frozen features, with "
         "no augmentation and no deeper fine-tuning. If the model's "
         "confidence in a photo falls below 0.60, rule R-15 marks the "
         "prediction uncertain and no verdict is derived from it.")

st.header("The engine")
st.write("The inference engine is hand-written Python, no logic "
         "library: unification with an occurs check, backward chaining "
         "that builds proof trees (those trees are the reasoning "
         "traces shown with every verdict), and forward chaining that "
         "derives 1,145 facts at fixpoint from the 597 stored ones. "
         "The rule set uses negation as failure, recursion, numeric "
         "comparisons and disjunction, and states its conflict "
         "priority explicitly: an avoid derivation beats a "
         "recommendation.")

st.header("The 25 rules, grouped by job")
groups = [
    ("Diet and allergy safety (R-01 to R-04, R-10, R-11)", [
        ("R-01 forbidden_for_diet", "A dish is forbidden when it "
         "contains an ingredient the user's diet excludes."),
        ("R-02 suitable_for", "A dish is suitable when it is not "
         "forbidden and it is allergy-safe (negation as failure)."),
        ("R-03 allergy_safe", "No ingredient of the dish belongs to "
         "the user's allergy class."),
        ("R-04 diet inheritance", "Vegan inherits the vegetarian "
         "avoids, recursively, instead of restating them."),
        ("R-10 avoid_allergy", "A dish containing the user's allergen "
         "class goes to the avoid class."),
        ("R-11 avoid_diet_violation", "A forbidden dish that is not "
         "suitable goes to the avoid class."),
    ]),
    ("Goal fit (R-05 to R-08)", [
        ("R-05 within_calorie_goal", "The dish's calories fit the "
         "calorie limit of the user's goal."),
        ("R-06 protein_rich", "Protein per serving at or above the "
         "rich threshold."),
        ("R-07 goal_fit, calorie goals", "Suitability for weight loss "
         "and maintenance goals."),
        ("R-08 goal_fit, muscle gain", "Suitable and protein-rich."),
    ]),
    ("Verdicts and conflict resolution (R-09, R-12, R-13)", [
        ("R-09 recommended", "Suitable and goal-fitting dishes are "
         "recommended."),
        ("R-12 final verdict: avoid", "When an avoid derivation "
         "exists, the final verdict is avoid. Avoid wins the "
         "conflict."),
        ("R-13 final verdict: recommended", "Recommended, and not in "
         "the avoid class, gives a recommended verdict."),
    ]),
    ("The deep-learning bridge (R-14 to R-16, R-22)", [
        ("R-14 dish_matches_image", "A photo prediction at or above "
         "the 0.60 confidence threshold matches the dish."),
        ("R-15 uncertain_prediction", "Confidence below 0.60 marks "
         "the prediction uncertain; no verdict is derived."),
        ("R-16 verdict_for_image", "The verdict of the dish matched "
         "to a photo."),
        ("R-22 daily_pick", "The dish in the user's own photo, when "
         "its verdict is recommended, is the daily pick."),
    ]),
    ("Meals and alternatives (R-17 to R-21)", [
        ("R-17 meal_candidate_high", "Top-ranked dishes for a "
         "recommended meal combination."),
        ("R-18 meal_candidate_ok", "Recommended, but not top-ranked."),
        ("R-19 safe_swap", "Safer alternatives that share the dish's "
         "category, found by the taxonomy walk."),
        ("R-20 category_member", "A dish belongs to its leaf category "
         "and, recursively, to every ancestor category."),
        ("R-21 shares_ingredient", "Two different dishes sharing an "
         "ingredient (a 'more like this' join)."),
    ]),
    ("Health cautions and portions (R-23 to R-25)", [
        ("R-23 caution, high sugar", "Diabetes plus sugar at 20 g "
         "per serving or more raises a caution (softer than avoid)."),
        ("R-24 caution family", "Hypertension plus sodium at 800 mg "
         "or more; heart disease plus fat at 30 g or more."),
        ("R-25 portion_advice", "Obesity or a weight-loss goal plus "
         "a dish at 700 kcal or more advises a half portion."),
    ]),
]
for group_title, rules in groups:
    with st.expander(group_title):
        for name, text in rules:
            st.markdown(f"**{name}**")
            st.write(text)

st.header("Testing")
st.write("55 of 55 pytest tests pass: 34 symbolic-backend tests "
         "(unification, engine, rules) and 21 query tests over the "
         "demo scenarios, including the conflict case where an allergy "
         "avoid overrules a recommendation and the low-confidence case "
         "that returns an honest 'uncertain'.")

st.header("Honest limitations")
for item in [
    "The portion rule R-25 does not consume BMI; BMI, age and "
    "dislikes facts are stored but currently rule-dead.",
    "Caution and portion answers carry no proof trace yet; verdicts "
    "and recommendations do.",
    "Safe-swap alternative lists are broad: they walk the root of "
    "the dish category taxonomy.",
    "The knowledge base is closed-world: an ingredient that is not "
    "listed is treated as absent.",
    "The 0.60 confidence threshold is a policy choice, not a learned "
    "value.",
    "Nutrition values are per-serving estimates assembled for a "
    "course project. This system is not medical or dietary advice.",
]:
    st.write(f"- {item}")

chrome.footer()
