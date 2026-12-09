# Session 07 — Frontend upgrade ("Diet Check") + live demo link

Wadi's orders (9 Dec 2026): upgrade the frontend, put a full SVG image
or video on the background, update GitHub + README. He deploys the app
himself on Streamlit Cloud under **diet-check.streamlit.app** (pushes
to main auto-redeploy).

## What changed (presentation only — pipeline behaviour untouched)
- `app/web.py`: branded header ("Diet Check" + leaf logo mark +
  factual chips: 25 classes / 597 facts / 25 rules), profile selection
  moved to a styled sidebar, dish input in a bordered card, horizontal
  radios, pill buttons, restyled verdict alerts (Streamlit
  success/error/warning, colour-coded), Plus Jakarta Sans throughout.
- `app/assets/bg.svg` (new): full-screen illustrated food scene
  (citrus, avocado, tomato, carrot, leaves) on a soft mint gradient,
  with a uniform white scrim baked in (opacity 0.42) so text stays
  legible; embedded into the page as a data URI — no static-file
  serving needed on Streamlit Cloud. Content sits in a frosted card
  (white 88% + backdrop blur).
- `.streamlit/config.toml` (new): matching green theme tokens.
- Bug found + fixed during QA: a blanket `font-family` CSS rule
  overrode Streamlit's Material icon font (ligature names rendered as
  literal text on the expander + sidebar toggle). Fixed with a
  targeted `span[data-testid="stIconMaterial"]` rule restoring
  'Material Symbols Rounded'.

## Verification (local, headless Streamlit + Playwright screenshots)
- Desktop 1280px and phone 390px inspected: background visible but
  calm, all text legible, no overflow/clipping; icons render as glyphs.
- Menu mode end-to-end: caesar_salad for ali → Verdict AVOID card,
  alternatives, reasoning-trace expander, meal combination — all good.
- Photo mode end-to-end: caesar_salad_01.jpg classified live by the
  CNN (below 0.60 → honest UNCERTAIN verdict card) — pipeline intact.
- Backend proof: `.venv/bin/python -m app.main --demo` exit 0, Q1–Q7.

## GitHub
- Commit `8c5e1908` pushed via gh-binary-push (app/web.py,
  app/assets/bg.svg, .streamlit/config.toml, docs/ui-preview.png,
  README.md) — per-file API read-back sizes/SHAs verified.
- README: new "Live demo" section with https://diet-check.streamlit.app
  + embedded `docs/ui-preview.png` (desktop screenshot of the new UI).
- Repo homepage set to https://diet-check.streamlit.app via gh-meta
  (PATCH 200, read-back verified; description + topics preserved).

## Live URL state
Plain text fetch of diet-check.streamlit.app timed out (Streamlit
boot/sleep behaviour); the coordinator-side check earlier returned
HTTP 303 (Streamlit's redirect). Whether Wadi's own deploy has
finished building was not independently confirmed in this session —
he was mid-deploy when the push landed; the push to main triggers
the redeploy with the new UI.
