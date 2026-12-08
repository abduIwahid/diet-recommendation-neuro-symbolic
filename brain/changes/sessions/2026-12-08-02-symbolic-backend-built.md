# Session 02 — 2026-12-08 — Symbolic backend built (KB + hand-built engine)

**Agent:** Backend Engineer (JARVIS team). Scope: scaffold + `kb/` +
`engine/` + `tests/`. `models/` untouched (ML agent), `app/` stub only
(UI agent), nothing pushed to GitHub.

## What now exists
- Scaffold: `requirements.txt` (pytest only; torch stays in `.venv`),
  README status + test instructions, root `conftest.py`, packages
  `kb/`, `engine/`, `app/` (stub `main.py`), `tests/`.
- `kb/vocabulary.py` — 45-predicate registry (name, arity, meaning, layer).
- `kb/facts.py` — 597 stored facts: 33 dishes (25 DL model classes + 8
  menu-only alternatives), each with dish/3, 3–6 contains/2, and a full
  nutrition panel (calories, protein, carbs, fat, sugar, sodium, fibre)
  + spicy_level, every dish block carrying a `% source:` comment (USDA
  FoodData Central / standard public nutrition tables); 86
  ingredient_class facts; 10 category_parent edges; diet_avoids +
  diet_limits_calories; 3 fully-profiled demo users (ali, sara, bilal).
- `kb/rules.py` — exactly 25 numbered rules R-01…R-25 as data
  (see brain/DATA_MODEL.md, updated this session to the as-built plan).
- `engine/` — terms.py (Var/Compound/Not/Builtin/Or goals), unify.py
  (Robinson + occurs check), kb.py (indexed FactBase with provenance,
  RuleBase, standardising apart), backward.py (SLD solver, depth cap 25,
  proof-tree capture, NAF, builtins, Or), forward.py (fixpoint +
  firing log), tracer.py (API_SPEC trace format, CONFLICT lines),
  integrate.py (DL predictions → predicted_dish/3 facts, 0.60 policy).

## Verification (real numbers)
- pytest: **34 passed** (9 unify unit tests + 25 engine/scenario tests),
  ~57 s wall (forward-chaining tests dominate).
- Forward chaining on the real KB: **1,145 derived facts / 1,145 firings,
  fixpoint confirmed at round 2**. Forward and backward engines agree on
  recommended(sara) exactly (cross-checked in tests).
- Hand-computed expectations hold exactly: recommended(ali) =
  {quinoa_bowl, egg_white_omelette}; sara+pad_thai → avoid(allergy) via
  R-10, final_verdict=avoid via R-12, CONFLICT line rendered.

## Design decisions beyond the brain docs (flagged for review)
1. **Support predicates folded as clauses** (violates_diet in R-02,
   violates_allergy in R-03, calorie_limit in R-05); multi-clause rules
   R-07 (both calorie goals), R-20 (base+recursive), R-24 (caution
   family). DATA_MODEL.md rule table updated to match.
2. **Or goals** added to the engine (R-17 goal-specific strength,
   R-25 obesity-or-weight-loss) — one numbered rule instead of three.
3. **calorie_limit for weight_loss = 550** as a rule clause, matching
   the diet_limits_calories(low_calorie, 550) fact, so sara's two limit
   sources agree.
4. **pad_thai = 520 kcal** (published range): within sara's limit and
   diet-suitable, so peanut allergy is the *only* blocker — the
   designed conflict is genuine, not masked by a calorie failure.
5. **Rice bases not modelled as ingredients** (no plain-grain class in
   the taxonomy; inventing one would corrupt gluten_free semantics) —
   documented in kb/facts.py header. Quinoa classed legume, oats
   classed gluten_grain (simplified allergen tables), also documented.
6. **Forward chaining evaluates rule bodies by proof search** over the
   base facts (stratified KB), so forward and backward answers coincide
   by construction; every firing is still logged individually.
7. pytest had to be installed into the system python
   (`pip install --user --break-system-packages pytest`); on this VM the
   user site is disabled for root, so run tests with
   `PYTHONPATH=~/.local/lib/python3.12/site-packages python3 -m pytest`
   or any environment where pytest is properly installed. No venv was
   created (`.venv` is reserved for the ML agent's torch).

## Open for other agents
- `models/predict.py` must return labels from the 25 model-dish atoms.
- `app/main.py` CLI (Q1–Q7) builds on Solver / forward_chain /
  explain_final_verdict — all present and tested.
