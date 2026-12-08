"""Engine + scenario tests over the real KB (TESTING.md E/S series).

Expectations were hand-computed from kb/facts.py before writing these
tests. Key hand-computed sets:

- Ali (vegetarian, muscle_gain): a dish is recommended iff it has no
  meat/seafood ingredient AND protein_g >= 25. Scanning all 33 dishes,
  exactly two qualify: quinoa_bowl (27 g, plant ingredients) and
  egg_white_omelette (26 g). Every other protein-rich dish contains
  meat or seafood.
- Sara (nut allergy, weight_loss, low_calorie diet): calorie_limit is
  550 (diet cap and the weight-loss rule agree); pad_thai (520 kcal —
  within her limit and diet-suitable, so the peanut allergy is the ONLY
  thing blocking its recommendation: the designed conflict) and
  oatmeal (walnuts) fail on allergy.
- Bilal (diabetes, maintenance, diabetic diet cap 650): sugar >= 20 g
  dishes are pancakes (25), chocolate_cake (40), ice_cream (28),
  fruit_salad (32) — all must raise caution(high_sugar_diabetes).
"""
import pytest

from engine.backward import Solver, find_all
from engine.forward import forward_chain
from engine.integrate import integrate_predictions, is_uncertain, matched_dish
from engine.terms import C, V
from engine.tracer import explain_final_verdict, render_proof
from kb.facts import build_factbase, fact_counts
from kb.rules import RULES, build_rulebase
from kb.vocabulary import PREDICATES, is_registered


@pytest.fixture(scope="module")
def fb():
    return build_factbase()


@pytest.fixture(scope="module")
def rb():
    return build_rulebase()


@pytest.fixture(scope="module")
def solver(fb, rb):
    return Solver(fb, rb)


def dishes_for(solver, goal):
    return {str(b["Dish"]) for b in find_all(solver.fb, solver.rb, goal)}


# ----------------------------------------------------------------------
# KB integrity / vocabulary discipline (S-06, S-07)
# ----------------------------------------------------------------------
def test_kb_counts(fb):
    counts = fact_counts(fb)
    assert counts["dish"] == 33            # 25 model dishes + 8 menu-only
    assert counts["contains"] >= 150
    for pred in ("calories", "protein_g", "carbs_g", "fat_g",
                 "sugar_g", "sodium_mg", "fibre_g"):
        assert counts[pred] == 33, pred
    assert counts["category_parent"] == 10
    assert counts["diet_avoids"] == 6      # vegan meat/seafood NOT stored
    assert len(fb) == 597  # exact hand-counted total of the groups above


def test_all_25_model_dishes_present(fb):
    names = {f.term.args[0] for f in fb.candidates(C("dish", V("D"), V("C"), V("K")))}
    expected = {"pizza", "hamburger", "hot_dog", "french_fries", "nachos",
                "tacos", "club_sandwich", "caesar_salad", "greek_salad",
                "grilled_salmon", "steak", "chicken_curry", "chicken_wings",
                "fried_rice", "pad_thai", "pho", "ramen", "sushi",
                "spaghetti_bolognese", "lasagna", "dumplings", "spring_rolls",
                "pancakes", "chocolate_cake", "ice_cream",
                # menu-only alternatives
                "grilled_chicken", "vegetable_soup", "fruit_salad",
                "quinoa_bowl", "grilled_fish", "oatmeal",
                "egg_white_omelette", "steamed_vegetables"}
    assert names == expected


def test_derived_predicates_are_not_stored(fb):
    # S-06: entailments must be derived, never asserted as facts.
    for functor in ("recommended", "avoid", "final_verdict",
                    "verdict_for_image", "safe_swap", "category_member"):
        assert functor not in fb.functors()


def test_vocabulary_consistency(fb, rb):
    # S-07: every predicate used in facts or rules is registered.
    for fact in fb:
        assert is_registered(fact.term.functor, fact.term.arity), fact.term
    used = set()

    def collect(term):
        from engine.terms import Builtin, Compound, Not, Or
        if isinstance(term, Compound):
            used.add((term.functor, term.arity))
            for a in term.args:
                collect(a)
        elif isinstance(term, Not):
            collect(term.goal)
        elif isinstance(term, Builtin):
            for a in term.args:
                collect(a)
        elif isinstance(term, Or):
            for branch in term.branches:
                for g in branch:
                    collect(g)

    for rule in rb.rules:
        for clause in rule.clauses:
            collect(clause.head)
            for g in clause.body:
                collect(g)
    for functor, arity in used:
        assert is_registered(functor, arity), (functor, arity)


def test_exactly_25_numbered_rules(rb):
    assert len(rb.rules) == 25
    assert [r.id for r in rb.rules] == [f"R-{i:02d}" for i in range(1, 26)]
    assert len(RULES) == 25
    assert len(PREDICATES) >= 40


# ----------------------------------------------------------------------
# Backward chaining: recommendation sets (S-01)
# ----------------------------------------------------------------------
def test_recommended_for_ali_exact_set(solver):
    got = dishes_for(solver, C("recommended", V("Dish"), "ali"))
    assert got == {"quinoa_bowl", "egg_white_omelette"}


def test_recommended_for_sara(solver):
    got = dishes_for(solver, C("recommended", V("Dish"), "sara"))
    assert "hamburger" in got          # 550 kcal = exactly at her limit
    assert "grilled_chicken" in got
    assert "steamed_vegetables" in got
    assert "pad_thai" not in got       # peanut allergy (520 kcal would pass)
    assert "oatmeal" not in got        # walnuts (allergy)
    assert "pizza" not in got          # 850 kcal over her 550 limit


def test_proof_tree_for_ali_recommendation(solver):
    # E-05: the R-09 proof tree has rule depth (R-09 -> R-07/R-08 -> ...)
    results = solver.query(C("recommended", "quinoa_bowl", "ali"))
    assert results
    _bindings, node = results[0]
    assert node.rule_id == "R-09"
    text = render_proof(node)
    assert "RULE R-09" in text
    assert "protein_g(quinoa_bowl, 27)" in text


# ----------------------------------------------------------------------
# NAF + diet inheritance (E-07)
# ----------------------------------------------------------------------
def test_vegan_inherits_vegetarian_avoids(solver, fb):
    # diet_avoids(vegan, meat) is NOT a stored fact but IS derivable (R-04)
    assert not fb.contains_ground(C("diet_avoids", "vegan", "meat"))
    assert solver.provable(C("diet_avoids", "vegan", "meat"))
    assert solver.provable(C("diet_avoids", "vegan", "seafood"))
    assert solver.provable(C("diet_avoids", "vegan", "dairy"))  # own fact


def test_naf_suitability(solver):
    assert solver.provable(C("suitable_for", "fried_rice", "vegetarian"))
    assert not solver.provable(C("suitable_for", "fried_rice", "vegan"))  # egg
    assert solver.provable(C("suitable_for", "spring_rolls", "vegan"))
    assert not solver.provable(C("suitable_for", "greek_salad", "vegan"))  # feta
    assert not solver.provable(C("suitable_for", "grilled_chicken", "vegetarian"))


def test_naf_trace_wording(solver):
    results = solver.query(C("suitable_for", "spring_rolls", "vegan"))
    text = render_proof(results[0][1])
    assert "NOT PROVABLE: violates_diet(spring_rolls, vegan) (closed world)" in text


# ----------------------------------------------------------------------
# The conflict case (S-03): sara + pad_thai
# ----------------------------------------------------------------------
def test_conflict_sara_pad_thai(solver):
    assert solver.provable(C("avoid", "pad_thai", "sara", "allergy"))
    assert solver.provable(C("final_verdict", "pad_thai", "sara", "avoid"))
    assert not solver.provable(C("final_verdict", "pad_thai", "sara", "recommended"))
    assert not solver.provable(C("recommended", "pad_thai", "sara"))


def test_conflict_trace_shows_r10_and_conflict_line(fb, rb, solver):
    results = solver.query(C("avoid", "pad_thai", "sara", "allergy"))
    text = render_proof(results[0][1])
    assert "RULE R-10" in text
    assert "contains(pad_thai, peanut)" in text
    assert "ingredient_class(peanut, nut)" in text
    assert "user_allergy(sara, nut)" in text
    explanation = explain_final_verdict(fb, rb, "pad_thai", "sara")
    assert "final_verdict = avoid" in explanation
    assert "CONFLICT" in explanation


def test_safe_swap_for_sara(fb, rb):
    alts = {str(b["Alt"]) for b in find_all(fb, rb, C("safe_swap", "pad_thai", V("Alt"), "sara"))}
    assert "grilled_chicken" in alts
    assert "pad_thai" not in alts


# ----------------------------------------------------------------------
# Recursion (R-20) + standardising apart (E-04)
# ----------------------------------------------------------------------
def test_category_member_recursion(solver):
    assert solver.provable(C("category_member", "grilled_chicken", "grilled"))
    assert solver.provable(C("category_member", "grilled_chicken", "main"))
    assert solver.provable(C("category_member", "grilled_chicken", "dish"))
    assert not solver.provable(C("category_member", "grilled_chicken", "dessert"))
    roots = {str(b["Root"]) for b in find_all(solver.fb, solver.rb,
                                              C("category_member", "pad_thai", V("Root")))}
    assert roots == {"pasta", "main", "dish"}


def test_shares_ingredient_join(solver):
    partners = {str(b["D2"]) for b in find_all(
        solver.fb, solver.rb, C("shares_ingredient", "pizza", V("D2"), "cheese"))}
    assert "lasagna" in partners and "nachos" in partners
    assert "pizza" not in partners  # neq excludes self


# ----------------------------------------------------------------------
# Health-condition rules (R-23, R-24, R-25) + ranking (R-17, R-18)
# ----------------------------------------------------------------------
def test_caution_rules(solver):
    for dish in ("pancakes", "chocolate_cake", "ice_cream", "fruit_salad"):
        assert solver.provable(C("caution", dish, "bilal", "high_sugar_diabetes")), dish
    assert not solver.provable(C("caution", "grilled_chicken", "bilal", "high_sugar_diabetes"))
    assert solver.provable(C("caution", "pizza", "sara", "high_sodium_hypertension"))
    assert solver.provable(C("caution", "ramen", "sara", "high_sodium_hypertension"))
    assert not solver.provable(C("caution", "steamed_vegetables", "sara", "high_sodium_hypertension"))


def test_portion_advice(solver):
    assert solver.provable(C("portion_advice", "pizza", "sara", "half_portion"))
    assert not solver.provable(C("portion_advice", "pizza", "ali", "half_portion"))
    assert not solver.provable(C("portion_advice", "fruit_salad", "sara", "half_portion"))


def test_meal_candidate_bands(solver):
    assert solver.provable(C("meal_candidate", "egg_white_omelette", "ali", "high"))
    assert solver.provable(C("meal_candidate", "quinoa_bowl", "ali", "high"))
    assert not solver.provable(C("meal_candidate", "quinoa_bowl", "ali", "ok"))
    assert not solver.provable(C("meal_candidate", "pizza", "ali", "high"))


# ----------------------------------------------------------------------
# Forward chaining (E-06, Q5)
# ----------------------------------------------------------------------
def test_forward_fixpoint(fb, rb):
    result = forward_chain(fb, rb)
    derived = {f.term for f in result.derived}
    assert C("recommended", "quinoa_bowl", "ali") in derived
    assert C("recommended", "egg_white_omelette", "ali") in derived
    assert C("final_verdict", "pad_thai", "sara", "avoid") in derived
    assert C("recommended", "pad_thai", "sara") not in derived
    assert C("category_member", "grilled_chicken", "dish") in derived
    assert C("diet_avoids", "vegan", "meat") in derived  # R-04 fired forward
    # no duplicates, every firing logged with a valid rule id
    keys = [str(f) for f in result.firings]
    assert len(keys) == len(set(keys))
    assert {f.rule_id for f in result.firings} <= {r.id for r in rb.rules}
    assert len(result.derived) > 200  # a rich derived model, not a token pass


def test_forward_and_backward_agree_on_recommended(fb, rb, solver):
    result = forward_chain(fb, rb)
    fwd = {f.term.args[0] for f in result.derived
           if f.term.functor == "recommended" and f.term.args[1] == "sara"}
    bwd = dishes_for(solver, C("recommended", V("Dish"), "sara"))
    assert fwd == bwd


# ----------------------------------------------------------------------
# DL bridge (S-05, Q4): threshold policy via integrate.py
# ----------------------------------------------------------------------
def test_dl_bridge_confident_prediction(rb):
    fb = build_factbase()
    integrate_predictions(fb, [("pad_thai", 0.92), ("ramen", 0.31)], "img1", user="sara")
    solver = Solver(fb, rb)
    assert matched_dish(fb, rb, "img1") == "pad_thai"
    assert not is_uncertain(fb, rb, "img1")
    # the allergy exception still wins over the confident image match
    assert solver.provable(C("verdict_for_image", "img1", "sara", "avoid"))
    assert not solver.provable(C("daily_pick", "sara", "pad_thai"))


def test_dl_bridge_low_confidence_is_uncertain(rb):
    fb = build_factbase()
    integrate_predictions(fb, [("sushi", 0.45)], "img2", user="bilal")
    solver = Solver(fb, rb)
    assert is_uncertain(fb, rb, "img2")
    assert matched_dish(fb, rb, "img2") is None
    assert not solver.provable(C("dish_matches_image", "img2", "sushi"))
    assert not solver.provable(C("verdict_for_image", "img2", "bilal", V("Verdict")))


def test_dl_bridge_daily_pick(rb):
    fb = build_factbase()
    integrate_predictions(fb, [("grilled_chicken", 0.88)], "img3", user="sara")
    solver = Solver(fb, rb)
    assert solver.provable(C("verdict_for_image", "img3", "sara", "recommended"))
    assert solver.provable(C("daily_pick", "sara", "grilled_chicken"))
    results = solver.query(C("verdict_for_image", "img3", "sara", "recommended"))
    text = render_proof(results[0][1])
    assert "[dl_model, conf=0.88]" in text  # provenance visible in the trace


def test_unsuccessful_query_is_an_answer_not_an_error(solver):
    # S-02 shape: nothing is recommended for a user/dish combo that fails —
    # the engine returns an empty proof list, never an exception.
    assert solver.query(C("recommended", "pizza", "ali")) == []
    assert solver.query(C("recommended", "pad_thai", "sara")) == []
