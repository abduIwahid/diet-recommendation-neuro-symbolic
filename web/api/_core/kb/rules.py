"""The 25 rules of the KB, as data.

Numbering follows brain/DATA_MODEL.md's rule plan (updated in the same
session — see brain/changes/sessions/). Design notes:

- Exactly 25 numbered `Rule` objects, R-01 … R-25. Support predicates
  (violates_diet, violates_allergy, calorie_limit) are folded in as
  extra clauses of the rule they serve (R-02, R-03, R-05), exactly as
  the rule plan allows — the numbered list here is the source of truth.
- A rule with several clauses is ONE rule with alternative derivations:
  R-07 (goal_fit for the two calorie-driven goals), R-20 (base +
  recursive taxonomy clauses), R-24 (the health-caution family:
  sodium/hypertension + fat/heart_disease clauses).
- Required mechanisms, and where they live:
  * negation as failure — R-02, R-03, R-11, R-13, R-15, R-18 (6 uses);
  * recursion — R-04 (diet inheritance over diet_avoids itself) and
    R-20 (recursive category taxonomy walk);
  * conflict / exception priority — R-12 vs R-13 (avoid beats
    recommended; R-13 additionally requires NOT avoid);
  * comparisons — R-05 (<=), R-06 (>=), R-14 (>=), R-15 (<),
    R-23 (>=), R-24 (>=), R-25 (>=);
  * DL bridge — R-14, R-15, R-16 (and R-22 closes the demo loop);
  * disjunction — R-17 and R-25 use Or goals (goal-/condition-specific
    alternatives inside a single numbered rule).
- No domain facts appear here: every constant that is knowledge (550,
  650-style limits live in kb/facts.py as diet_limits_calories facts)
  stays in the fact base. The numeric constants below are *rule
  thresholds* (25 g protein, 0.60 confidence, 20 g sugar, 800 mg
  sodium, 30 g fat, 700 kcal) — they are part of the rules' meaning,
  stated in each rule's comment and in brain/DATA_MODEL.md.
"""
from __future__ import annotations

from engine.kb import Clause, Rule, RuleBase
from engine.terms import ANON, C, CMP, NOT, OR, V

Dish, Diet, U, I, Cls = V("Dish"), V("Diet"), V("User"), V("Ingredient"), V("Class")
Alt, Img, K, L, P, S, F, Conf = (V("Alt"), V("Img"), V("Kcal"), V("Limit"),
                                 V("Protein"), V("Amount"), V("Fat"), V("Conf"))
Root, Mid, Reason = V("Root"), V("Mid"), V("Reason")

RULES: list[Rule] = [
    Rule("R-01", "forbidden_for_diet",
         (Clause(C("forbidden_for_diet", I, Diet),
                 (C("ingredient_class", I, Cls), C("diet_avoids", Diet, Cls))),),
         "An ingredient is forbidden for a diet when its class is avoided by that diet."),
    Rule("R-02", "suitable_for",
         (Clause(C("violates_diet", Dish, Diet),
                 (C("contains", Dish, I), C("forbidden_for_diet", I, Diet))),
          Clause(C("suitable_for", Dish, Diet),
                 (C("dish", Dish, ANON(), ANON()), NOT(C("violates_diet", Dish, Diet))))),
         "Support: violates_diet. Main: a dish is suitable for a diet unless a "
         "forbidden-class ingredient is present (NAF #1, closed world)."),
    Rule("R-03", "allergy_safe",
         (Clause(C("violates_allergy", Dish, U),
                 (C("contains", Dish, I), C("ingredient_class", I, Cls),
                  C("user_allergy", U, Cls))),
          Clause(C("allergy_safe", Dish, U),
                 (C("dish", Dish, ANON(), ANON()), NOT(C("violates_allergy", Dish, U))))),
         "Support: violates_allergy. Main: a dish is allergy-safe for a user "
         "unless an allergen-class ingredient is present (NAF #2)."),
    Rule("R-04", "diet_inheritance_vegan",
         (Clause(C("diet_avoids", "vegan", Cls),
                 (C("diet_avoids", "vegetarian", Cls),)),),
         "Inheritance (recursive over diet_avoids): vegan inherits every "
         "vegetarian restriction; vegan's own dairy/egg facts add the rest."),
    Rule("R-05", "within_calorie_goal",
         (Clause(C("calorie_limit", U, L),
                 (C("user_diet", U, Diet), C("diet_limits_calories", Diet, L))),
          Clause(C("calorie_limit", U, 550),
                 (C("user_goal", U, "weight_loss"),)),
          Clause(C("within_calorie_goal", Dish, U),
                 (C("calorie_limit", U, L), C("calories", Dish, K), CMP("lte", K, L)))),
         "Support: calorie_limit from the user's diet cap, or the 550 kcal "
         "weight-loss cap. Main: dish calories at or under the user's limit. "
         "A dish with no recorded calories is NOT goal-fit (NAF on missing data)."),
    Rule("R-06", "protein_rich",
         (Clause(C("protein_rich", Dish),
                 (C("protein_g", Dish, P), CMP("gte", P, 25))),),
         "A dish is protein-rich at 25 g protein per serving or more."),
    Rule("R-07", "goal_fit_calorie_goals",
         (Clause(C("goal_fit", Dish, U),
                 (C("user_goal", U, "weight_loss"), C("within_calorie_goal", Dish, U))),
          Clause(C("goal_fit", Dish, U),
                 (C("user_goal", U, "maintenance"), C("within_calorie_goal", Dish, U)))),
         "Calorie-driven goals: weight_loss and maintenance both fit when the "
         "dish is within the user's calorie limit."),
    Rule("R-08", "goal_fit_muscle_gain",
         (Clause(C("goal_fit", Dish, U),
                 (C("user_goal", U, "muscle_gain"), C("protein_rich", Dish))),),
         "Muscle-gain goal fits protein-rich dishes."),
    Rule("R-09", "recommended",
         (Clause(C("recommended", Dish, U),
                 (C("user_diet", U, Diet), C("suitable_for", Dish, Diet),
                  C("allergy_safe", Dish, U), C("goal_fit", Dish, U))),),
         "A dish is recommended when it is diet-suitable, allergy-safe and "
         "goal-fit (derivation depth 3+)."),
    Rule("R-10", "avoid_allergy",
         (Clause(C("avoid", Dish, U, "allergy"),
                 (C("contains", Dish, I), C("ingredient_class", I, Cls),
                  C("user_allergy", U, Cls))),),
         "Exception base: a dish containing an allergen class of the user "
         "must be avoided (hard medical constraint)."),
    Rule("R-11", "avoid_diet_violation",
         (Clause(C("avoid", Dish, U, "diet_violation"),
                 (C("user_diet", U, Diet), C("dish", Dish, ANON(), ANON()),
                  NOT(C("suitable_for", Dish, Diet)))),),
         "A dish that is not suitable for the user's diet must be avoided "
         "(NAF #3, via R-02)."),
    Rule("R-12", "final_verdict_avoid",
         (Clause(C("final_verdict", Dish, U, "avoid"),
                 (C("avoid", Dish, U, ANON()),)),),
         "Conflict rule: any avoid conclusion decides the final verdict — "
         "exceptions beat recommendations."),
    Rule("R-13", "final_verdict_recommended",
         (Clause(C("final_verdict", Dish, U, "recommended"),
                 (C("recommended", Dish, U), NOT(C("avoid", Dish, U, ANON())))),),
         "A recommendation stands only when no avoid conclusion exists "
         "(NAF + the R-12 priority, stated explicitly)."),
    Rule("R-14", "dish_matches_image",
         (Clause(C("dish_matches_image", Img, Dish),
                 (C("predicted_dish", Img, Dish, Conf), CMP("gte", Conf, 0.60))),),
         "DL bridge: a prediction at confidence >= 0.60 is accepted as the dish."),
    Rule("R-15", "uncertain_prediction",
         (Clause(C("uncertain_prediction", Img),
                 (C("predicted_dish", Img, ANON(), Conf), CMP("lt", Conf, 0.60),
                  NOT(C("dish_matches_image", Img, ANON())))),),
         "DL honesty: a prediction under 0.60 with no confident match for the "
         "image is uncertain and cannot alone fire recommendation rules."),
    Rule("R-16", "verdict_for_image",
         (Clause(C("verdict_for_image", Img, U, V("Verdict")),
                 (C("dish_matches_image", Img, Dish),
                  C("final_verdict", Dish, U, V("Verdict")))),),
         "Integration star (depth 4): the verdict for a photographed dish "
         "is the final verdict for the matched dish."),
    Rule("R-17", "meal_candidate_high",
         (Clause(C("meal_candidate", Dish, U, "high"),
                 (C("final_verdict", Dish, U, "recommended"),
                  OR((C("user_goal", U, "muscle_gain"), C("protein_rich", Dish)),
                     (C("user_goal", U, "weight_loss"), C("within_calorie_goal", Dish, U)),
                     (C("user_goal", U, "maintenance"), C("protein_rich", Dish))))),),
         "Top-ranked recommendations: goal-specific strength — protein-rich "
         "for muscle_gain/maintenance, within-calorie for weight_loss."),
    Rule("R-18", "meal_candidate_ok",
         (Clause(C("meal_candidate", Dish, U, "ok"),
                 (C("final_verdict", Dish, U, "recommended"),
                  NOT(C("meal_candidate", Dish, U, "high")))),),
         "Recommended but not top-ranked (NAF over R-17)."),
    Rule("R-19", "safe_swap",
         (Clause(C("safe_swap", Dish, Alt, U),
                 (C("avoid", Dish, U, ANON()), C("category_member", Dish, Root),
                  C("category_member", Alt, Root),
                  C("final_verdict", Alt, U, "recommended"),
                  CMP("neq", Alt, Dish))),),
         "Recovery: for an avoided dish, suggest a recommended alternative "
         "sharing a category (via the R-20 taxonomy walk)."),
    Rule("R-20", "category_member",
         (Clause(C("category_member", Dish, V("Cat")),
                 (C("dish", Dish, ANON(), V("Cat")),)),
          Clause(C("category_member", Dish, V("Parent")),
                 (C("category_member", Dish, Mid), C("category_parent", Mid, V("Parent"))))),
         "Recursion: a dish belongs to its leaf category and, recursively, "
         "to every ancestor category (grilled -> main -> dish)."),
    Rule("R-21", "shares_ingredient",
         (Clause(C("shares_ingredient", V("D1"), V("D2"), I),
                 (C("contains", V("D1"), I), C("contains", V("D2"), I),
                  CMP("neq", V("D1"), V("D2")))),),
         "Similarity join: two different dishes sharing an ingredient "
         "('more like this')."),
    Rule("R-22", "daily_pick",
         (Clause(C("daily_pick", U, Dish),
                 (C("image_shown_by", Img, U),
                  C("verdict_for_image", Img, U, "recommended"),
                  C("dish_matches_image", Img, Dish))),),
         "Demo closer: the dish in the user's own photo, when its verdict "
         "is recommended, is the daily pick."),
    Rule("R-23", "caution_high_sugar_diabetes",
         (Clause(C("caution", Dish, U, "high_sugar_diabetes"),
                 (C("user_condition", U, "diabetes"), C("sugar_g", Dish, S),
                  CMP("gte", S, 20))),),
         "Caution (softer than avoid): a diabetic user is warned about "
         "dishes with 20 g sugar per serving or more."),
    Rule("R-24", "caution_condition_family",
         (Clause(C("caution", Dish, U, "high_sodium_hypertension"),
                 (C("user_condition", U, "hypertension"), C("sodium_mg", Dish, S),
                  CMP("gte", S, 800))),
          Clause(C("caution", Dish, U, "high_fat_heart_disease"),
                 (C("user_condition", U, "heart_disease"), C("fat_g", Dish, F),
                  CMP("gte", F, 30)))),
         "Caution family: hypertension -> sodium >= 800 mg warning; "
         "heart_disease -> fat >= 30 g warning."),
    Rule("R-25", "portion_advice",
         (Clause(C("portion_advice", Dish, U, "half_portion"),
                 (OR((C("user_condition", U, "obesity"),),
                     (C("user_goal", U, "weight_loss"),)),
                  C("calories", Dish, K), CMP("gte", K, 700))),),
         "Portion advice: users with obesity or a weight-loss goal are "
         "advised a half portion of dishes at 700 kcal or more."),
]


def build_rulebase() -> RuleBase:
    """Return the RuleBase holding exactly the 25 rules above."""
    return RuleBase(RULES)
