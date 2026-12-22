"""Predicate registry — the single source of truth for the KB vocabulary.

Every predicate used anywhere in kb/ or engine/ must appear here first
(brain/DATA_MODEL.md). The test suite checks code against this registry
(TESTING.md S-07): no predicate may be used that is not registered, and
every registered predicate must be documented with arity + meaning.

Layers: `fact` predicates are stored in kb/facts.py (or asserted by
engine/integrate.py for DL facts); `derived` predicates exist only as
rule conclusions — they are entailments, never stored facts.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PredicateSpec:
    name: str
    arity: int
    meaning: str
    layer: str  # "fact" | "derived"


_SPECS = [
    # ---- stored domain facts (kb/facts.py) ----
    PredicateSpec("dish", 3, "dish(Name, Cuisine, Category): a dish on the menu", "fact"),
    PredicateSpec("contains", 2, "contains(Dish, Ingredient): dish is made with ingredient", "fact"),
    PredicateSpec("ingredient_class", 2, "ingredient_class(Ingredient, Class): taxonomy membership", "fact"),
    PredicateSpec("calories", 2, "calories(Dish, Kcal): energy per serving", "fact"),
    PredicateSpec("protein_g", 2, "protein_g(Dish, Grams): protein per serving", "fact"),
    PredicateSpec("carbs_g", 2, "carbs_g(Dish, Grams): carbohydrates per serving", "fact"),
    PredicateSpec("fat_g", 2, "fat_g(Dish, Grams): fat per serving", "fact"),
    PredicateSpec("sugar_g", 2, "sugar_g(Dish, Grams): sugar per serving", "fact"),
    PredicateSpec("sodium_mg", 2, "sodium_mg(Dish, Mg): sodium per serving", "fact"),
    PredicateSpec("fibre_g", 2, "fibre_g(Dish, Grams): fibre per serving", "fact"),
    PredicateSpec("spicy_level", 2, "spicy_level(Dish, 0-3): heat level", "fact"),
    PredicateSpec("category_parent", 2, "category_parent(Child, Parent): dish-category taxonomy edge", "fact"),
    PredicateSpec("diet_avoids", 2, "diet_avoids(Diet, IngredientClass): diet forbids a whole class", "fact"),
    PredicateSpec("diet_limits_calories", 2, "diet_limits_calories(Diet, MaxKcal): diet caps calories per serving", "fact"),
    # ---- user profile facts (kb/facts.py) ----
    PredicateSpec("user_diet", 2, "user_diet(User, Diet): the user's chosen diet", "fact"),
    PredicateSpec("user_allergy", 2, "user_allergy(User, IngredientClass): hard medical constraint", "fact"),
    PredicateSpec("user_goal", 2, "user_goal(User, Goal): weight_loss / muscle_gain / maintenance", "fact"),
    PredicateSpec("user_condition", 2, "user_condition(User, Condition): diabetes / hypertension / obesity / heart_disease / none", "fact"),
    PredicateSpec("user_bmi", 2, "user_bmi(User, Bmi): body-mass index", "fact"),
    PredicateSpec("user_age", 2, "user_age(User, Years): age in years", "fact"),
    PredicateSpec("user_dislikes", 2, "user_dislikes(User, Ingredient): soft preference (not used by hard rules)", "fact"),
    # ---- DL facts (engine/integrate.py, provenance: dl_model) ----
    PredicateSpec("predicted_dish", 3, "predicted_dish(ImageId, Dish, Confidence): DL model output as a fact", "fact"),
    PredicateSpec("image_shown_by", 2, "image_shown_by(ImageId, User): who presented this image", "fact"),
    # ---- derived predicates (rule conclusions only — never stored) ----
    PredicateSpec("forbidden_for_diet", 2, "forbidden_for_diet(Ingredient, Diet): ingredient's class is avoided by the diet (R-01)", "derived"),
    PredicateSpec("violates_diet", 2, "violates_diet(Dish, Diet): dish contains a diet-forbidden ingredient (support for R-02)", "derived"),
    PredicateSpec("suitable_for", 2, "suitable_for(Dish, Diet): no avoided class present (NAF, R-02)", "derived"),
    PredicateSpec("violates_allergy", 2, "violates_allergy(Dish, User): dish contains an allergen class of the user (support for R-03)", "derived"),
    PredicateSpec("allergy_safe", 2, "allergy_safe(Dish, User): no allergen class present (NAF, R-03)", "derived"),
    PredicateSpec("calorie_limit", 2, "calorie_limit(User, MaxKcal): per-serving cap from diet or goal (support for R-05)", "derived"),
    PredicateSpec("within_calorie_goal", 2, "within_calorie_goal(Dish, User): calories at or under the user's cap (R-05)", "derived"),
    PredicateSpec("protein_rich", 1, "protein_rich(Dish): protein_g >= 25 (R-06)", "derived"),
    PredicateSpec("goal_fit", 2, "goal_fit(Dish, User): dish fits the user's goal (R-07, R-08)", "derived"),
    PredicateSpec("recommended", 2, "recommended(Dish, User): suitable + allergy-safe + goal-fit (R-09)", "derived"),
    PredicateSpec("avoid", 3, "avoid(Dish, User, Reason): exception conclusions (R-10, R-11)", "derived"),
    PredicateSpec("final_verdict", 3, "final_verdict(Dish, User, avoid|recommended): conflict-resolved verdict (R-12, R-13)", "derived"),
    PredicateSpec("dish_matches_image", 2, "dish_matches_image(ImageId, Dish): confident DL match, conf >= 0.60 (R-14)", "derived"),
    PredicateSpec("uncertain_prediction", 1, "uncertain_prediction(ImageId): best DL confidence below 0.60 (R-15)", "derived"),
    PredicateSpec("verdict_for_image", 3, "verdict_for_image(ImageId, User, Verdict): image + user verdict (R-16)", "derived"),
    PredicateSpec("meal_candidate", 3, "meal_candidate(Dish, User, high|ok): ranked recommendation (R-17, R-18)", "derived"),
    PredicateSpec("safe_swap", 3, "safe_swap(Dish, Alt, User): recommended alternative in a shared category (R-19)", "derived"),
    PredicateSpec("category_member", 2, "category_member(Dish, Category): recursive taxonomy membership (R-20)", "derived"),
    PredicateSpec("shares_ingredient", 3, "shares_ingredient(Dish1, Dish2, Ingredient): similarity join (R-21)", "derived"),
    PredicateSpec("daily_pick", 2, "daily_pick(User, Dish): the dish from the user's image, if recommended (R-22)", "derived"),
    PredicateSpec("caution", 3, "caution(Dish, User, Reason): health-condition warning, softer than avoid (R-23, R-24)", "derived"),
    PredicateSpec("portion_advice", 3, "portion_advice(Dish, User, half_portion): portion guidance for high-calorie dishes (R-25)", "derived"),
]

PREDICATES: dict[str, PredicateSpec] = {spec.name: spec for spec in _SPECS}


def is_registered(functor: str, arity: int) -> bool:
    spec = PREDICATES.get(functor)
    return spec is not None and spec.arity == arity
