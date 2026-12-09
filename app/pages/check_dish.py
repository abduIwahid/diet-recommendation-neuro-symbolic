"""Check a Dish: the photo flow.

Upload a dish photo through the drag-and-drop dropzone (or pick one of
the bundled demo photos), choose a profile in the sidebar, and the
pipeline classifies the photo and reasons about it. This is the exact
photo flow of the original single-page app, moved to its own page.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import chrome, pipeline

chrome.header()

st.header("Check a dish from a photo")
st.caption("A photo is classified by the deep-learning model; the "
           "prediction becomes a symbolic fact and the knowledge base "
           "reasons about whether the dish suits your profile.")

user, user_facts = chrome.profile_sidebar()

with st.container(border=True):
    source = st.radio("Photo source",
                      ["Upload a photo", "Pick a demo photo"],
                      horizontal=True)
    image_path = None
    uploaded_bytes = None
    if source == "Upload a photo":
        chrome.dropzone_header()
        uploaded = st.file_uploader(
            "Dish photo", type=["jpg", "jpeg", "png", "webp"],
            label_visibility="collapsed")
        if uploaded is not None:
            uploaded_bytes = uploaded.getvalue()
            suffix = Path(uploaded.name).suffix or ".jpg"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.write(uploaded_bytes)
            tmp.close()
            image_path = Path(tmp.name)
    else:
        names = sorted(p.name for p in chrome.DEMO_DATA.glob("*.jpg"))
        picked = st.selectbox("Demo photo", names)
        image_path = chrome.DEMO_DATA / picked

    if image_path is not None and st.button("Classify and reason"):
        try:
            pkg = pipeline.analyse_image(image_path, user,
                                         user_facts=user_facts)
        except ImportError as exc:
            st.error(str(exc))
            st.stop()
        except FileNotFoundError as exc:
            st.error(str(exc))
            st.stop()
        chrome.show_package(pkg, image=uploaded_bytes or str(image_path))

chrome.footer()
