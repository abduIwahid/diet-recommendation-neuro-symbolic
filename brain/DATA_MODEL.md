# DATA MODEL — knowledge base design, vocabulary, dataset

The KB is the 20-marks component: it must read as *knowledge engineering*,
not as a config file. This file is written for the **leading candidate
direction (A: restaurant/diet)** as the worked example; if the approved paper
points elsewhere, the same design pattern re-maps (predicates change, the
structure — domain facts / DL facts / derived facts, provenance, vocabulary
discipline — does not).

## Fact layers
| Layer | Contents | Source tag |
|---|---|---|
| Domain facts | dishes, ingredients, nutrition, diets, users, taxonomy | `kb` (hand-built, sourced) |
| DL facts | predictions converted by `engine/integrate.py` | `dl_model` (+ confidence) |
| Derived facts | conclusions produced by chaining, with the firing rule | `derived(R-xx)` |

## Taxonomy (inheritance structure)
```
ingredient_class:  food_item ⊃ {meat, dairy, egg, gluten_grain, nut, seafood,
                   vegetable, fruit, legume, spice, oil, sweetener}
diet hierarchy:    vegan ⊂ vegetarian ⊂ (no restriction)
                   diet ⊃ {vegan, vegetarian, halal, gluten_free, diabetic,
                         low_calorie, high_protein, nut_free}
dish categories:   dish ⊃ {breakfast, main, snack, dessert, drink}
                   main ⊃ {grilled, fried, curry, pasta, salad, soup}
```
Inheritance flows through rules, e.g. anything forbidden for `vegetarian`
is inherited by `vegan` plus vegan's own extra restrictions (rule R-04).

## Predicate vocabulary (worked example — direction A)
Every predicate used anywhere must appear here first (name, arity, meaning).

| Predicate | Args | Meaning |
|---|---|---|
| `dish/3` | Name, Cuisine, Category | a dish on the menu |
| `contains/2` | Dish, Ingredient | dish is made with ingredient |
| `ingredient_class/2` | Ingredient, Class | taxonomy membership |
| `calories/2` | Dish, Kcal | energy per serving |
| `protein_g/2` | Dish, Grams | protein per serving |
| `spicy_level/2` | Dish, 0–3 | heat level |
| `diet_avoids/2` | Diet, IngredientClass | diet forbids a whole class |
| `diet_limits_calories/2` | Diet, MaxKcal | diet caps calories/serving |
| `user_diet/2` | User, Diet | user's chosen diet |
| `user_allergy/2` | User, IngredientClass | hard medical constraint |
| `user_goal/2` | User, Goal | weight_loss / muscle_gain / maintenance |
| `user_condition/2` | User, Condition | diabetes / hypertension / obesity / heart_disease / none |
| `user_bmi/2` | User, Bmi | body-mass index |
| `user_age/2` | User, Years | age in years |
| `user_dislikes/2` | User, Ingredient | soft preference |
| `carbs_g/2`, `fat_g/2`, `sugar_g/2`, `sodium_mg/2`, `fibre_g/2` | Dish, Amount | full nutrition panel per serving (with `calories/2`, `protein_g/2`) |
| `category_parent/2` | Child, Parent | dish-category taxonomy edge (walked recursively by R-20) |
| `predicted_dish/3` | ImageId, Dish, Confidence | **DL fact** (provenance: model) |
| `image_shown_by/2` | ImageId, User | who presented this image |
| `forbidden_for_diet/2` | Ingredient, Diet | derived (R-01) |
| `violates_diet/2` | Dish, Diet | derived support predicate for R-02 |
| `violates_allergy/2` | Dish, User | derived support predicate for R-03 |
| `calorie_limit/2` | User, MaxKcal | derived support predicate for R-05 |
| `suitable_for/2` | Dish, Diet | derived: no avoided class present (NAF) |
| `allergy_safe/2` | Dish, User | derived: no allergen class present (NAF) |
| `within_calorie_goal/2` | Dish, User | derived via diet/goal limits |
| `protein_rich/1` | Dish | derived: protein_g ≥ 25 (R-06) |
| `goal_fit/2` | Dish, User | derived (R-07, R-08) |
| `recommended/2` | Dish, User | derived: suitable + safe + goal-fit |
| `avoid/3` | Dish, User, Reason | derived: exception conclusions |
| `final_verdict/3` | Dish, User, avoid\|recommended | derived: conflict-resolved verdict (R-12, R-13) |
| `dish_matches_image/2` | ImageId, Dish | derived: confident DL match (R-14) |
| `uncertain_prediction/1` | ImageId | derived: DL confidence < 0.60 (R-15) |
| `verdict_for_image/3` | ImageId, User, Verdict | derived: integration verdict (R-16) |
| `meal_candidate/3` | Dish, User, ScoreBand | derived: ranked recommendation |
| `safe_swap/3` | Dish, Alt, User | derived: recommended alternative (R-19) |
| `category_member/2` | Dish, Category | derived: recursive taxonomy membership (R-20) |
| `shares_ingredient/3` | Dish1, Dish2, Ingredient | derived: similarity join (R-21) |
| `daily_pick/2` | User, Dish | derived: dish from the user's image (R-22) |
| `caution/3` | Dish, User, Reason | derived: health-condition warning (R-23, R-24) |
| `portion_advice/3` | Dish, User, half_portion | derived (R-25) |

The machine-readable registry is `kb/vocabulary.py`; the test suite checks
every predicate used in facts/rules against it (S-07).

## Facts plan (direction A — target ≥ 45 domain facts)
**As built (2026-12-08):** 597 stored facts — 33 dishes (the 25 DL model
classes + 8 menu-only alternatives), 177 `contains`, 86 `ingredient_class`,
231 nutrition facts (7 predicates × 33 dishes), 10 `category_parent`,
8 diet facts, 21 user-profile facts (3 fully-profiled demo users: ali,
sara, bilal). `kb/facts.py` is the source of truth; counts are asserted
by the test suite.
| Group | Count | Examples |
|---|---|---|
| dishes (`dish/3`) | 12 | grilled_chicken, veg_biryani, beef_burger, … |
| contains (per dish 3–5) | ~45 | contains(grilled_chicken, chicken) … |
| ingredient_class | ~20 | ingredient_class(peanut, nut) … |
| nutrition (`calories/2`, `protein_g/2`) | 24 | two per dish |
| diet rules data (`diet_avoids/2`, limits) | ~12 | diet_avoids(vegan, meat) … |
| users (diet, allergy, goal, dislikes) | ~12 | 3 demo users × ~4 facts |
Counts overlap the brief's spirit (the old brief's "40 facts" is gone; the
new brief demands a "comprehensive" KB — this plan is comfortably that).
Knowledge sources to cite in the report: public nutrition tables
(USDA FoodData Central), diet definitions from public health guidance —
record exact URLs in the report's references, never invent values silently:
each nutrition fact gets a `% source:` comment in `kb/facts.py`.

## Rules plan — AS BUILT (25 rules, `kb/rules.py` is the source of truth)
Updated 2026-12-08 to the implemented numbering: exactly 25 numbered rules.
Support predicates are folded in as extra clauses of the rule they serve
(R-02 ← violates_diet, R-03 ← violates_allergy, R-05 ← calorie_limit);
multi-clause rules are one numbered rule with alternative derivations
(R-07, R-20, R-24). R-23–R-25 are the health-condition extension.

| ID | Rule (head ← body sketch) | Notes |
|---|---|---|
| R-01 | `forbidden_for_diet(I,Diet)` ← ingredient_class(I,C), diet_avoids(Diet,C) | base |
| R-02 | `suitable_for(Dish,Diet)` ← dish, NOT violates_diet (support clause derives violates_diet via R-01) | **NAF #1** |
| R-03 | `allergy_safe(Dish,U)` ← dish, NOT violates_allergy (support clause) | **NAF #2** |
| R-04 | `diet_avoids(vegan,C)` ← diet_avoids(vegetarian,C) (vegan's own dairy/egg are facts) | inheritance, recursive |
| R-05 | `within_calorie_goal(Dish,U)` ← calorie_limit(U,L), calories ≤ L (support clauses: limit from diet cap, or 550 for weight_loss) | comparison |
| R-06 | `protein_rich(Dish)` ← protein_g ≥ 25 | threshold |
| R-07 | `goal_fit(Dish,U)` ← goal ∈ {weight_loss, maintenance} ∧ within_calorie_goal (2 clauses) | chain |
| R-08 | `goal_fit(Dish,U)` ← goal=muscle_gain ∧ protein_rich | chain |
| R-09 | `recommended(Dish,U)` ← suitable_for ∧ allergy_safe ∧ goal_fit | **depth 3+** |
| R-10 | `avoid(Dish,U,allergy)` ← contains allergen class of U | exception base |
| R-11 | `avoid(Dish,U,diet_violation)` ← user_diet ∧ NOT suitable_for | **NAF #3** |
| R-12 | `final_verdict(Dish,U,avoid)` ← avoid(...) — beats recommended | **conflict rule** |
| R-13 | `final_verdict(Dish,U,recommended)` ← recommended ∧ NOT avoid | NAF + priority |
| R-14 | `dish_matches_image(Img,Dish)` ← predicted_dish(Img,Dish,C), C ≥ 0.60 | DL bridge |
| R-15 | `uncertain_prediction(Img)` ← predicted C < 0.60 ∧ NOT dish_matches_image(Img,_) | DL honesty |
| R-16 | `verdict_for_image(Img,U,V)` ← dish_matches_image ∧ final_verdict | **depth 4, integration star** |
| R-17 | `meal_candidate(Dish,U,high)` ← final_verdict=recommended ∧ (goal-specific strength, Or goal) | ranking |
| R-18 | `meal_candidate(Dish,U,ok)` ← final_verdict=recommended ∧ NOT high | NAF |
| R-19 | `safe_swap(Dish,Alt,U)` ← avoid(Dish,U) ∧ shared category_member ∧ final_verdict(Alt,U,recommended) | helpful recovery |
| R-20 | `category_member(Dish,Cat)` ← leaf category; ← category_member(Dish,Mid) ∧ category_parent(Mid,Cat) (2 clauses) | **recursion** |
| R-21 | `shares_ingredient(D1,D2,I)` ← contains both, D1 ≠ D2 — similarity for "more like this" | join |
| R-22 | `daily_pick(U,Dish)` ← image_shown_by ∧ verdict_for_image=recommended ∧ dish_matches_image | demo closer |
| R-23 | `caution(Dish,U,high_sugar_diabetes)` ← condition=diabetes ∧ sugar_g ≥ 20 | health caution |
| R-24 | `caution(Dish,U,…)` family (2 clauses): hypertension ∧ sodium_mg ≥ 800; heart_disease ∧ fat_g ≥ 30 | health caution |
| R-25 | `portion_advice(Dish,U,half_portion)` ← (condition=obesity OR goal=weight_loss) ∧ calories ≥ 700 | Or goal |

Entailments (answers NOT stored as facts): `recommended/2`, `avoid/3`,
`final_verdict/3`, `verdict_for_image/3`, `safe_swap/3`, `category_member/2`
— all exist only as derivations; the demo points at the empty fact base to
prove it.

Defaults + exceptions (brief §4 "conflicting or exceptional knowledge"):
- **Default 1:** a dish is suitable for a diet *unless* a forbidden-class
  ingredient is present (R-02, NAF) — closed-world: the KB lists all
  ingredients; absence from `contains/2` means absence from the dish.
- **Default 2:** a confident DL prediction is accepted as the dish
  *unless* a hard constraint (allergy) fires `avoid` (R-12 over R-14/R-09).
- **Default 3:** a dish with no recorded calories is treated as *not*
  goal-fit (NAF on missing data) rather than crashing — stated policy.

## Dataset plan (DL side, direction A)
- Food-101 (101 classes) is too broad for the KB; use a **subset of ~12
  classes matching the 12 KB dishes** — the DL label space and the KB
  vocabulary are the same set by design (this alignment IS the integration).
- Splits: dataset's own train/test, carved val 15%; record counts in the
  final report. Licence: Food-101 is publicly distributed for research —
  verify terms on the official page at download time and cite.
- Other directions' datasets: PAPER_SELECTION.md (pneumonia X-ray / UCI
  tabular / PlantVillage) — same alignment principle applies.
