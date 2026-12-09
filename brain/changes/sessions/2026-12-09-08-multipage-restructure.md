# Session 08 — Multipage restructure: landing page, header, footer, drag-and-drop

Wadi's orders (9 Dec 2026): "aik landing page bhi ho, or baki multiple
pages alag, header footer bhi" — and, added the same hour: "pics ke
lia drag and drop bhi".

## What changed (structure only — pipeline behaviour untouched)
- `app/web.py` is now a thin entry point: `st.set_page_config`, style
  injection, `st.navigation(..., position="hidden")` over four pages,
  `pg.run()`. Its path is unchanged, so the Streamlit Cloud main-file
  setting (app/web.py) and the diet-check.streamlit.app deploy are
  unaffected; pushes to main auto-redeploy.
- `app/chrome.py` (new): everything shared — the full CSS design
  system from session 07 (food SVG background as data URI, frosted
  card, green palette, Plus Jakarta Sans, Material-icon font guard),
  `header()` (leaf logo tile + "Diet Check" wordmark + navigation
  pills via st.page_link), `footer()` (project line, team names,
  model/KB/rules small print + not-medical-advice note), the profile
  sidebar and the results renderer — the latter two moved verbatim
  from the old web.py (widget keys added so the profile choice
  survives page switches). Two verdict strings lost their em dashes
  (punctuation only; verdict logic identical), per the standing
  no-em-dash rule.
- `app/pages/home.py` (new, default page): landing — hero headline
  ("Know if a dish suits you. And exactly why."), value proposition,
  fact chips, CTA button (st.switch_page) into Check a Dish, three
  building-block cards (CNN / KB / rule engine), a 4-step How-it-works
  strip (Photo → CNN → Facts → Verdict), demo-profile teaser cards
  (Ali / Sara / Bilal). No checker widgets on this page.
- `app/pages/check_dish.py` (new): the photo flow, with the upload
  made a proper drag-and-drop dropzone: upload icon + "Drag and drop
  a dish photo here" heading, large dashed-green dropzone (190px,
  hover state), accepts jpg/jpeg/png/webp (webp is new), demo-photo
  picker kept as the second source.
- `app/pages/menu_browser.py` (new): the menu flow, verbatim.
- `app/pages/how_it_works.py` (new): the workflow — architecture
  figure (report/figs/fig_architecture.png), 6-step pipeline, model
  metrics (77.0% top-1 on 2,500 test images, val 72.4%, 80/100
  independent re-check, frozen-backbone note), engine facts
  (unification + occurs check, proof trees, 1,145 derived facts at
  fixpoint), all 25 rules grouped in 6 expanders (verified against
  kb/rules.py), testing (55/55), honest limitations from the README.
- README layout section updated for the new structure;
  `docs/ui-preview.png` refreshed to the new landing page.

## Verification (local, headless Streamlit + Playwright)
- All four pages screenshotted at 1280px; landing + Check a Dish at
  390px. Inspected: header + footer on every page, background
  consistent, no overflow/clipping; nav pills stack cleanly on
  mobile; sidebar profile only on the two checker pages.
- Click-through proven in the browser: landing CTA → Check a Dish
  (dropzone visible and styled); demo-photo classify ran end-to-end;
  header nav → Menu Browser, caesar_salad for ali → "Verdict: AVOID
  for this user" with alternatives + reasoning trace (identical to
  the pre-restructure result); header nav → How It Works rendered
  fully including footer.
- `.venv/bin/python -m app.main --demo` exit 0, Q1–Q7 unchanged —
  backend untouched.
- Note for future sessions: Streamlit 1.68 selectboxes are React
  Aria comboboxes (`input[aria-label=...]` + `[role="option"]`), not
  baseweb; and full_page screenshots only capture the first viewport
  (the app scrolls internally) — scroll-into-view shots are needed
  for below-the-fold checks.
