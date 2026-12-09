"""Menu Browser: pick a dish from the menu and reason about it.

The exact menu flow of the original single-page app, on its own page:
choose a profile in the sidebar, pick any dish stored in the knowledge
base, and get the verdict, cautions, portion advice, alternatives and
the full reasoning trace.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import chrome, pipeline

chrome.header()

st.header("Browse the menu")
st.caption("Every dish in the knowledge base, checked against your "
           "profile by the rule engine. No photo needed.")

user, user_facts = chrome.profile_sidebar()

with st.container(border=True):
    dish = st.selectbox("Dish", chrome.menu_dishes())
    if st.button("Reason about this dish"):
        pkg = pipeline.analyse_dish(user, dish, user_facts=user_facts)
        chrome.show_package(pkg)

chrome.footer()
