"""DL → symbolic integration boundary (the neuro-symbolic bridge).

`models/predict.py` (owned by the ML agent) returns
`list[(label, confidence)]`. This module is the ONLY place those outputs
enter the symbolic side: each prediction becomes a `predicted_dish/3`
fact with provenance `(dl_model, confidence)`, and — when a user
presented the image — an `image_shown_by/2` fact.

Threshold policy (brain/ARCHITECTURE.md, default 0.60):
- The fact is stored whatever the confidence (provenance keeps it honest).
- Rule R-14 only accepts predictions at confidence >= 0.60 as a dish
  match; below that, R-15 flags the image `uncertain_prediction` and no
  recommendation rule can fire from the prediction alone (the solver
  simply finds no `dish_matches_image` proof — test S-05).
"""
from __future__ import annotations

from .backward import Solver
from .kb import Fact, FactBase, RuleBase
from .terms import C

CONFIDENCE_THRESHOLD = 0.60


def integrate_predictions(factbase: FactBase,
                          predictions: list[tuple[str, float]],
                          image_id: str,
                          user: str | None = None) -> list[Fact]:
    """Assert DL predictions as symbolic facts; return the facts added.

    `predictions` is the model's top-k output: [(label, confidence), …]
    with labels drawn from the KB dish vocabulary (the label space and
    the KB vocabulary are the same set by design — brain/DATA_MODEL.md).
    """
    added: list[Fact] = []
    for label, confidence in predictions:
        added.append(factbase.add(
            C("predicted_dish", image_id, label, float(confidence)),
            source="dl_model", confidence=float(confidence)))
    if user is not None:
        added.append(factbase.add(C("image_shown_by", image_id, user),
                                  source="kb"))
    return added


def is_uncertain(factbase: FactBase, rulebase: RuleBase, image_id: str) -> bool:
    """True iff R-15 derives uncertain_prediction(image_id)."""
    return Solver(factbase, rulebase).provable(C("uncertain_prediction", image_id))


def matched_dish(factbase: FactBase, rulebase: RuleBase,
                 image_id: str) -> str | None:
    """The dish R-14 accepts for this image, or None if none qualifies."""
    solver = Solver(factbase, rulebase)
    from .terms import V
    results = solver.query(C("dish_matches_image", image_id, V("Dish")))
    if not results:
        return None
    return str(results[0][0]["Dish"])
