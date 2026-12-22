"""Reasoning-trace rendering (brain/API_SPEC.md format).

Every answer carries an indented proof tree: each node names its rule ID
or `[fact, source]`; DL facts show `[dl_model, conf=0.87]`; negation as
failure prints as `NOT PROVABLE: <goal> (closed world)`; and when an
`avoid` conclusion overrides a recommendation path, a `CONFLICT:` line
names the deciding priority rule (R-12).
"""
from __future__ import annotations

from .backward import ProofNode, Solver
from .kb import FactBase, RuleBase
from .terms import C


def render_proof(node: ProofNode) -> str:
    """Render one proof tree in the API_SPEC indented format."""
    lines = [f"GOAL {node.goal}"]
    lines.extend(_render_node(node, prefix="", is_last=True, is_root=True))
    return "\n".join(lines)


def _render_node(node: ProofNode, prefix: str, is_last: bool,
                 is_root: bool = False) -> list[str]:
    head = node.label or node.goal
    if is_root:
        lines = [f"└─ {head}"]
        child_prefix = "   "
    else:
        connector = "└─ " if is_last else "├─ "
        lines = [f"{prefix}{connector}{head}"]
        child_prefix = prefix + ("   " if is_last else "│  ")
    for i, child in enumerate(node.children):
        lines.extend(_render_node(child, child_prefix,
                                  is_last=i == len(node.children) - 1))
    return lines


def render_firings(firings) -> str:
    """Render a forward-chaining firing log, one line per firing."""
    return "\n".join(str(f) for f in firings)


def explain_final_verdict(factbase: FactBase, rulebase: RuleBase,
                          dish: str, user: str) -> str:
    """Full explanation of the verdict for one (dish, user) pair.

    If `avoid` is derivable, its proof is shown; when the dish also
    reached the recommendation path (goal-fit + diet-suitable) or was
    confidently recognised from an image, a CONFLICT line records that
    R-12 (exception priority) decided the outcome — the designed
    conflict case of the brief (TESTING.md S-03).
    """
    solver = Solver(factbase, rulebase)
    avoid_proofs = solver.query(C("final_verdict", dish, user, "avoid"))
    rec_proofs = solver.query(C("final_verdict", dish, user, "recommended"))

    if avoid_proofs:
        text = render_proof(avoid_proofs[0][1])
        if rec_proofs or _reached_recommendation_path(solver, factbase, dish, user):
            text += (
                f"\nCONFLICT: {dish} reached the recommendation path for "
                f"{user}, but an avoid(...) conclusion also holds — R-12 "
                f"(exception priority) decides: final_verdict = avoid."
            )
        return text
    if rec_proofs:
        return render_proof(rec_proofs[0][1])
    return f"GOAL final_verdict({dish}, {user}, ?)\nNo proof found."


def _reached_recommendation_path(solver: Solver, factbase: FactBase,
                                 dish: str, user: str) -> bool:
    """True when everything except allergy-safety points to 'recommended',
    or a confident image match identified the dish — i.e. there was a
    genuine recommendation path for the exception to override."""
    if solver.provable(C("recommended", dish, user)):
        return True
    diet = None
    for fact in factbase.candidates(C("user_diet", user, "")):
        if fact.term.args[0] == user:
            diet = fact.term.args[1]
    if diet is not None and solver.provable(C("suitable_for", dish, diet)) \
            and solver.provable(C("goal_fit", dish, user)):
        return True
    for fact in factbase:
        if fact.term.functor == "predicted_dish" and fact.term.args[1] == dish:
            if solver.provable(C("dish_matches_image", fact.term.args[0], dish)):
                return True
    return False
