"""Landing page (Home) for Diet Check.

Hero on the illustrated food background, a call to action into the
photo checker, the three building blocks, a four-step how-it-works
strip and the demo profiles teaser. No checker widgets live here; the
checking itself happens on the Check a Dish and Menu Browser pages.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Project root is two levels up from app/pages/; add it so the shared
# chrome module and the engine/kb packages import when this page file
# is executed by Streamlit.
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import chrome

chrome.header()

# ---------------------------------------------------------------- hero
st.markdown(
    """
<div class="dc-hero">
  <div class="dc-hero-title">Know if a dish suits you.<br/>And exactly why.</div>
  <p class="dc-hero-sub">Diet Check recognises a dish from its photo with
  a convolutional neural network, turns the prediction into symbolic
  facts, and reasons over a hand-built knowledge base with 25 logical
  rules. Every verdict comes with cautions, portion advice, alternatives
  and the full reasoning trace behind it.</p>
</div>
""",
    unsafe_allow_html=True,
)
chrome.chips()

cta_left, cta_mid, cta_right = st.columns([1, 1.4, 1])
with cta_mid:
    if st.button("Check a dish from a photo", type="primary"):
        st.switch_page(chrome.PAGES["check"])
st.markdown(
    '<p style="text-align:center; color:#40655a; font-size:0.92rem;">'
    "No photo handy? Browse the menu instead, or read how the system "
    "reasons on the How It Works page.</p>",
    unsafe_allow_html=True,
)

# ------------------------------------------------------- building blocks
st.header("What is inside")
b1, b2, b3 = st.columns(3)
with b1:
    with st.container(border=True):
        st.subheader("Dish recognition")
        st.write("A ResNet-18 CNN classifies dish photos into 25 classes "
                 "and reports a confidence score with every prediction. "
                 "Below 0.60 confidence the system honestly says it is "
                 "uncertain instead of guessing.")
with b2:
    with st.container(border=True):
        st.subheader("Knowledge base")
        st.write("597 hand-built facts in a 45-predicate vocabulary: "
                 "dishes, ingredients, nutrition per serving, diets, "
                 "allergy classes, health conditions and user profiles.")
with b3:
    with st.container(border=True):
        st.subheader("Rule engine")
        st.write("25 logical rules over a hand-written inference engine "
                 "(unification, backward chaining with proof trees). "
                 "Allergy and diet avoids outrank recommendations, and "
                 "every conclusion shows its proof.")

# ------------------------------------------------------------ how it works
st.header("How it works")
s1, s2, s3, s4 = st.columns(4)
steps = [
    ("1", "Photo", "Snap a dish photo, drop one in, or pick a dish "
     "from the menu."),
    ("2", "CNN", "The model predicts the dish and its confidence "
     "score."),
    ("3", "Facts", "The prediction becomes a symbolic fact and joins "
     "your profile facts in the knowledge base."),
    ("4", "Verdict", "The rules derive recommended or avoid, with "
     "reasons, cautions and safer alternatives."),
]
for col, (num, title, text) in zip((s1, s2, s3, s4), steps):
    with col:
        with st.container(border=True):
            st.markdown(f'<div class="dc-step-num">{num}</div>',
                        unsafe_allow_html=True)
            st.subheader(title)
            st.write(text)

# ---------------------------------------------------------- demo profiles
st.header("Try a demo profile")
st.write("Three ready-made profiles show how the same dish gets "
         "different verdicts for different people. You can also build "
         "your own custom profile on the checker pages.")
p1, p2, p3 = st.columns(3)
profiles = [
    ("Ali", "Vegetarian · goal: muscle gain",
     "Watch a high-protein vegetarian dish get recommended, and a meat "
     "dish get avoided on diet grounds."),
    ("Sara", "Nut allergy · hypertension · goal: weight loss",
     "Watch an allergy avoid outrank a recommendation, plus sodium "
     "cautions and half-portion advice."),
    ("Bilal", "Diabetes · goal: maintenance",
     "Watch a pizza recognised at 0.995 confidence still get no "
     "recommendation, with a high-sugar caution instead."),
]
for col, (name, summary, text) in zip((p1, p2, p3), profiles):
    with col:
        with st.container(border=True):
            st.subheader(name)
            st.markdown(f"**{summary}**")
            st.write(text)

chrome.footer()
