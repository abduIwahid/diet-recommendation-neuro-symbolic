"""End-to-end pipeline: DL prediction -> symbolic facts -> verdict package.

One clean function layer over the built backend:

    image --(models.predict, lazy)--> top-3 predictions
          --(engine.integrate)------> predicted_dish facts (provenance kept)
          --(engine.backward)-------> final_verdict + proof trace + extras

`models.predict` is imported LAZILY inside `analyse_image` so every
engine-only path (profile verdicts, the CLI demo queries, the tests) runs
on plain python3 without torch installed.

Every public function builds a FRESH factbase + rulebase, so concurrent
callers (CLI, web UI, tests) never share mutable KB state.
"""
from __future__ import annotations

from pathlib import Path

from engine.backward import Solver, find_all
from engine.integrate import integrate_predictions, is_uncertain, matched_dish
from engine.terms import C, V
from engine.tracer import explain_final_verdict, render_proof
from kb.facts import build_factbase
from kb.rules import build_rulebase

DEMO_USERS = ("ali", "sara", "bilal")


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def _fresh_kb(extra_facts=None):
    """A fresh (factbase, rulebase, solver), optionally with extra facts."""
    fb = build_factbase()
    rb = build_rulebase()
    for fact in extra_facts or ():
        fb.add(fact)
    return fb, rb, Solver(fb, rb)


def _values(fb, rb, goal, var: str) -> list[str]:
    """Sorted, de-duplicated string bindings of `var` over all proofs."""
    return sorted({str(b[var]) for b in find_all(fb, rb, goal)})


def _fact_value(fb, functor: str, dish: str):
    for fact in fb.candidates(C(functor, dish, V("_X"))):
        if fact.term.args[0] == dish:
            return fact.term.args[1]
    return None


def meal_candidates(fb, rb, user: str) -> dict[str, list[str]]:
    """Ranked recommendations for a user: R-17 'high' vs R-18 'ok'."""
    return {
        "high": _values(fb, rb, C("meal_candidate", V("Dish"), user, "high"), "Dish"),
        "ok": _values(fb, rb, C("meal_candidate", V("Dish"), user, "ok"), "Dish"),
    }


def _same_category_recommendations(fb, rb, solver: Solver, dish: str,
                                   user: str) -> list[str]:
    """Other recommended dishes sharing a category root with `dish`."""
    roots = set(_values(fb, rb, C("category_member", dish, V("Root")), "Root"))
    out = []
    for alt in _values(fb, rb, C("recommended", V("Dish"), user), "Dish"):
        if alt == dish:
            continue
        alt_roots = set(_values(fb, rb, C("category_member", alt, V("Root")), "Root"))
        if roots & alt_roots:
            out.append(alt)
    return out


def verdict_package(fb, rb, solver: Solver, dish: str, user: str) -> dict:
    """The full verdict package for one (dish, user) pair on a given KB."""
    if solver.provable(C("final_verdict", dish, user, "avoid")):
        verdict = "avoid"
    elif solver.provable(C("final_verdict", dish, user, "recommended")):
        verdict = "recommended"
    else:
        verdict = None  # neither derivable: a first-class answer, not an error

    if verdict == "avoid":
        alternatives = _values(
            fb, rb, C("safe_swap", dish, V("Alt"), user), "Alt")
        alternatives_kind = "safe_swap (R-19)"
    else:
        alternatives = _same_category_recommendations(fb, rb, solver, dish, user)
        alternatives_kind = "recommended dishes in the same category (R-20)"

    return {
        "dish": dish,
        "user": user,
        "verdict": verdict,
        "explanation": explain_final_verdict(fb, rb, dish, user),
        "cautions": _values(fb, rb, C("caution", dish, user, V("Reason")), "Reason"),
        "portion_advice": _values(
            fb, rb, C("portion_advice", dish, user, V("Advice")), "Advice"),
        "alternatives": alternatives,
        "alternatives_kind": alternatives_kind,
        "meal_candidates": meal_candidates(fb, rb, user),
        "calories": _fact_value(fb, "calories", dish),
    }


# ----------------------------------------------------------------------
# Profile-only path (no image, no torch)
# ----------------------------------------------------------------------
def analyse_dish(user: str, dish: str, user_facts=None) -> dict:
    """Verdict package for a known user (or a custom profile) and a dish atom.

    `user_facts` is an optional list of extra ground facts (used by the
    web UI to assert a custom profile into the fresh factbase at runtime;
    kb/facts.py itself is never edited).
    """
    fb, rb, solver = _fresh_kb(user_facts)
    if not any(f.term.functor == "dish" and f.term.args[0] == dish for f in fb):
        raise ValueError(f"Unknown dish: {dish!r} (not in the KB menu)")
    package = verdict_package(fb, rb, solver, dish, user)
    package.update({"mode": "profile", "predictions": [], "confidence": None,
                    "matched": None, "uncertain": None, "image_id": None})
    return package


# ----------------------------------------------------------------------
# Prediction-integration path (predictions supplied or produced by DL)
# ----------------------------------------------------------------------
def analyse_predictions(predictions: list[tuple[str, float]], user: str,
                        image_id: str = "img", user_facts=None) -> dict:
    """Integrate a prediction list into a fresh KB and reason about it."""
    fb, rb, solver = _fresh_kb(user_facts)
    integrate_predictions(fb, list(predictions), image_id, user=user)
    dish = matched_dish(fb, rb, image_id)
    uncertain = is_uncertain(fb, rb, image_id)
    top_label, top_conf = (predictions[0] if predictions else (None, None))

    if dish is None:
        package = {
            "dish": None,
            "user": user,
            "verdict": None,
            "explanation": (
                f"GOAL verdict_for_image({image_id}, {user}, ?)\n"
                f"No proof found: the top prediction "
                f"{top_label} (conf={top_conf:.2f}) is below the 0.60 threshold "
                f"(R-15 uncertain_prediction), so no dish is matched and no "
                f"verdict can be derived."
            ) if predictions else "No predictions supplied.",
            "cautions": [],
            "portion_advice": [],
            "alternatives": [],
            "alternatives_kind": "none (no matched dish)",
            "meal_candidates": meal_candidates(fb, rb, user),
            "calories": None,
        }
    else:
        package = verdict_package(fb, rb, solver, dish, user)
        # Show the image-level proof (R-16 -> R-14 -> final verdict) first,
        # then the dish-level explanation with any CONFLICT line.
        img_proofs = solver.query(C("verdict_for_image", image_id, user,
                                    V("Verdict"))) if package["verdict"] else []
        if img_proofs:
            package["explanation"] = (
                render_proof(img_proofs[0][1]) + "\n\n" + package["explanation"])
        package["daily_pick"] = solver.provable(C("daily_pick", user, dish))

    package.update({
        "mode": "image",
        "predictions": [(str(label), float(conf)) for label, conf in predictions],
        "confidence": float(top_conf) if top_conf is not None else None,
        "matched": dish is not None,
        "uncertain": uncertain,
        "image_id": image_id,
    })
    return package


def analyse_image(image_path: str | Path, user: str, user_facts=None) -> dict:
    """Full end-to-end flow for one photo: predict, integrate, reason.

    Raises ImportError with a clear instruction when torch (the project
    .venv) is unavailable, and FileNotFoundError for a missing image.
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {path}")
    try:
        from models.predict import predict  # lazy: torch only needed here
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise ImportError(
            "The DL model needs PyTorch, which lives in the project "
            "virtualenv. Re-run with:  .venv/bin/python -m app.main"
        ) from exc
    predictions = predict(path)
    image_id = path.stem
    return analyse_predictions(predictions, user, image_id=image_id,
                               user_facts=user_facts)


# ----------------------------------------------------------------------
# Q7 helper: vegan dessert under a calorie cap (graceful failure)
# ----------------------------------------------------------------------
def vegan_desserts_under(max_kcal: int = 300) -> list[str]:
    """Dessert-category dishes that are vegan-suitable and under the cap.

    There is no single rule for this compound question, so it is answered
    by composing the KB: category_member (R-20) for 'dessert',
    suitable_for (R-02) for 'vegan', and the stored calories fact.
    An empty list is the designed, graceful 'no' answer.
    """
    fb, rb, solver = _fresh_kb()
    out = []
    for dish in _values(fb, rb, C("category_member", V("Dish"), "dessert"), "Dish"):
        kcal = _fact_value(fb, "calories", dish)
        if kcal is not None and kcal < max_kcal and \
                solver.provable(C("suitable_for", dish, "vegan")):
            out.append(dish)
    return out
