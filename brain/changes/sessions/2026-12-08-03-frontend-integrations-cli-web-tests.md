# Session 03 — Frontend + Integrations: pipeline, CLI, web UI, query tests (2026-12-08)

**Agent role:** Frontend + Integrations Engineer (JARVIS team).
**Scope:** wire the built symbolic backend + DL model into a working
end-to-end demo. No changes to `kb/`, `engine/` or `models/` code.

## Built
- `app/pipeline.py` — one clean function layer:
  `analyse_image(image_path, user)` (lazy torch import via
  `models.predict`), `analyse_predictions(predictions, user, image_id)`
  (the integration core, also used by tests), `analyse_dish(user, dish)`
  (profile-only, no image), `verdict_package`, `meal_candidates`,
  `vegan_desserts_under`. Every call builds a FRESH factbase + rulebase.
  Custom profiles are asserted at runtime via the `user_facts` parameter
  (web UI) — `kb/facts.py` is never edited. Result dict: dish, top-3
  predictions, confidence, matched/uncertain, verdict
  (avoid / recommended / None = no verdict derivable), rendered proof +
  CONFLICT explanation (`tracer.explain_final_verdict`), cautions
  (R-23/R-24), portion advice (R-25), alternatives (safe_swap R-19 when
  avoid, else same-category recommendations via R-20), meal_candidate
  ranking (R-17/R-18).
- `app/main.py` — the CLI exactly per `brain/API_SPEC.md`: menu 1) ask a
  goal (own parser; Capitalised = variable; unknown predicate / wrong
  arity / malformed goal -> friendly error, never a traceback), 2) demo
  queries Q1-Q7, 3) classify an image (clear .venv instruction when
  torch is missing), 4) forward chain (summary + firings-by-rule +
  sample; full 1,145-fact list only on request), 5) KB stats, 0) exit.
  `--demo` prints the full scripted Q1-Q7 run non-interactively.
  Q4 uses real artefacts only: pizza_01.jpg for bilal and sushi_01.jpg
  for sara as images; the sara/pad_thai conflict is driven through the
  profile-only path because demo_data/ has no pad_thai image.
- `app/web.py` — Streamlit UI (installed into .venv: streamlit 1.68.0).
  One page: demo-profile picker (ali/sara/bilal) + custom-profile form
  (diet, goal, conditions, allergy class, BMI); photo upload or demo
  photo picker, or pick-a-dish mode; results panel with photo, top-3,
  verdict badge, trace in a monospace expander, cautions, portion
  advice, alternatives, recommended meal combination. English only.
- `tests/test_queries.py` — 21 new tests (Q1-Q7, cautions, portion
  advice as-built, category recursion, shares_ingredient, daily_pick,
  uncertain 0.45, meal_candidate high/ok split, custom runtime profile,
  real-model Q4 on demo_data/pizza_01.jpg with a loud failure if torch
  is missing).

## Verified (real outputs, 2026-12-08)
- Full suite under .venv python: **55 passed** (34 existing + 21 new),
  96 s.
- CLI `--demo` (.venv python) runs start to finish, exit 0. Highlights:
  Q1 = {egg_white_omelette, quinoa_bowl}; Q3 pad_thai/sara = avoid with
  CONFLICT line (R-12); Q4 pizza_01 -> pizza 0.995, bilal verdict = no
  verdict derivable (850 kcal over his 650 cap, but no avoid class);
  sushi_01 -> sushi 0.431 = uncertain (R-15), no verdict; Q5 = 1,145
  derived facts in 2 rounds; Q7 = No proof found (graceful).
- CLI under plain python3: menu, goal parsing and friendly errors work;
  Q4 prints the instruction to re-run with .venv/bin/python.
- Menu option 3 on chocolate_cake_01.jpg for bilal: chocolate_cake
  0.994 -> verdict recommended + caution high_sugar_diabetes, trace
  shows `[dl_model, conf=0.99]` provenance.
- Web UI: server started headless, GET / and /healthz both HTTP 200;
  Streamlit AppTest ran the script with zero exceptions and a real
  button click ("Classify and reason") executed the full pipeline
  (default demo photo caesar_salad_01.jpg -> top prediction pizza 0.246,
  UNCERTAIN verdict panel rendered). Click-testing beyond AppTest
  (a real browser session) was not performed.

## Findings about upstream modules (reported, not rewritten)
1. **API_SPEC Q2 example is inconsistent with the KB:** it asks "Why is
   grilled_chicken recommended for Ali?" — grilled_chicken contains
   chicken (meat) and ali is vegetarian, so it is NOT recommended for
   ali (it is in fact avoid/diet_violation). The demo and tests use
   quinoa_bowl for Q2, whose R-09 proof is real.
2. **R-25 portion advice ignores BMI (as built):** bilal's BMI is 31.2
   (obesity range) but his stored condition is diabetes and his goal is
   maintenance, so he receives no portion_advice; the rule keys on
   condition obesity / goal weight_loss only. Pinned as-built in tests;
   changing the rule is the KB owner's call.
3. **Model accuracy on demo_data is mixed (honest numbers):** pizza
   0.995, chocolate_cake 0.994, pho 0.969, ramen 0.906, pancakes 0.873,
   steak 0.730 are correct and confident; sushi_01 tops at sushi 0.431
   (correct label, below the 0.60 threshold -> uncertain); hamburger_01
   0.512 (correct, uncertain); caesar_salad_01, grilled_salmon_01,
   ice_cream_01 and tacos_01 are misclassified at low confidence and
   therefore (correctly) yield uncertain/no verdict rather than a wrong
   verdict. The 0.60 threshold is doing its job.
4. Duplicate proofs: queries like recommended(Dish, sara) return some
   dishes twice (two calorie_limit clauses agree at 550). The pipeline
   de-duplicates; the engine behaviour itself is sound.
