# Session 04 — 2026-12-08 — QA + Reviewer pass, Coordinator fixes, build closed

- QA Tester (independent): 55/55 pytest re-run green; CLI --demo exit 0, Q1-Q7
  hand-spot-checked against KB facts (quinoa_bowl protein 27, pad_thai sodium
  1100, cake 450 / ice_cream 280 kcal — all exact). Adversarial: 8 hostile CLI
  goals -> friendly errors; non-food images -> 0.159/0.266 confidence ->
  uncertain, no verdict; missing image -> clean error; custom profiles safe.
  Independent accuracy re-measurement: 80/100 on a fresh sample vs claimed
  0.7700 — claim verified honest.
- Reviewer (hostile): code complete + honest; submission incomplete (paper
  artefacts, report, slides). Must-fixes applied by Coordinator same day:
  (1) API_SPEC Q2/Q3 examples corrected to as-built dishes (quinoa_bowl /
  pad_thai); (2) proposal threshold sentence corrected (predictions ARE
  asserted; R-14 withholds the match) and halal removed from implemented
  diets; (3) root README paper/ + report/ lines corrected; (4) ask_goal
  dedupes duplicate proofs (52 -> 26 YES lines for recommended(Dish, sara),
  verified); (5) paper/reference.md created from the recorded citation with
  an honest still-to-file checklist (no invented IF); (6) data/README
  redistribution wording softened (12 demo_data images disclosed).
- Documented, not fixed (limitations): R-25 ignores BMI (user_bmi/user_age/
  user_dislikes are rule-dead); caution/portion/meal_candidate answers carry
  no proof trace; safe_swap lists are broad (root-category walk, 26 dishes);
  NAF under the depth cap is a stated policy; ask_goal masks exceptions as
  "No proof found" per ARCHITECTURE (nothing logged).
- Coordinator regression after fixes: --demo exit 0, all 7 queries answer.
