"""Web UI for Diet Check — the Restaurant Menu & Diet Recommendation
System (Streamlit, multipage).

Run with the project virtualenv (Streamlit + torch live there):

    .venv/bin/streamlit run app/web.py

This file is only the entry point (its path is the Streamlit Cloud
main file, unchanged). It registers the four pages with st.navigation
and hands over to the page the user picked:

    Home          app/pages/home.py          landing page: hero, the
                                             building blocks, how-it-
                                             works strip, demo profiles
    Check a Dish  app/pages/check_dish.py    photo flow: drag-and-drop
                                             upload or demo photo
    Menu Browser  app/pages/menu_browser.py  pick a dish from the menu
    How It Works  app/pages/how_it_works.py  pipeline, model, engine,
                                             the 25 rules, limitations

Everything shared (styles, header, footer, the profile sidebar and
the results renderer) lives in app/chrome.py and is used by every
page, so the design system (full-screen food SVG background in
app/assets/bg.svg, content flowing on the background with no fixed
boxes, fresh green palette, Plus Jakarta Sans) is identical
site-wide. Navigation is rendered as pills in the
header (st.navigation position="hidden"), not in the sidebar; the
sidebar carries the profile picker on the two checker pages.

English only, no emojis.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# The app/engine/kb packages live at the project root. When this file
# is run as a script (e.g. by Streamlit Cloud, which puts this file's
# own folder on sys.path), the root is not importable — add it,
# resolved from this file's location so the working directory does
# not matter.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import chrome

st.set_page_config(
    page_title="Diet Check — Restaurant Menu & Diet Recommendation",
    layout="centered")
chrome.inject_styles()

PAGES = {
    "home": st.Page("pages/home.py", title="Home", default=True),
    "check": st.Page("pages/check_dish.py", title="Check a Dish",
                     url_path="check-a-dish"),
    "menu": st.Page("pages/menu_browser.py", title="Menu Browser",
                    url_path="menu-browser"),
    "how": st.Page("pages/how_it_works.py", title="How It Works",
                   url_path="how-it-works"),
}
chrome.set_pages(PAGES)

navigation = st.navigation(list(PAGES.values()), position="hidden")
navigation.run()
