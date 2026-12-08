"""Backward chaining: an SLD-style goal solver with proof-tree capture.

Design (brain/ARCHITECTURE.md):
- Goals are solved left-to-right; each solution is yielded as a
  substitution together with the proof tree that produced it.
- Facts match first, then rules (standardised apart at every use).
- Depth cap (default 25) prunes runaway recursion; the taxonomy and rule
  chains in this KB are at most ~6 deep, so the cap never hides a proof.
- Negation as failure: `Not(G)` succeeds iff a full proof search for `G`
  finds nothing (closed-world assumption, documented per rule in
  brain/DATA_MODEL.md). The proof node is kept so the tracer can print
  `NOT PROVABLE: G (closed world)`.
- Builtins evaluate comparisons once both sides are ground; a non-ground
  comparison simply fails (it is an answer, never an exception).
- `Or` tries each branch in order.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

from .kb import FactBase, RuleBase, standardise_apart
from .terms import Builtin, Compound, Not, Or, Substitution, Term, Var
from .terms import apply, term_str, term_vars, walk
from .unify import unify

MAX_DEPTH = 25

_BINOPS = {
    "gte": ("≥", lambda a, b: a >= b),
    "lte": ("≤", lambda a, b: a <= b),
    "gt": (">", lambda a, b: a > b),
    "lt": ("<", lambda a, b: a < b),
    "eq": ("=", lambda a, b: a == b),
    "neq": ("≠", lambda a, b: a != b),
}


@dataclass
class ProofNode:
    """One node of a proof tree (rendered by engine/tracer.py)."""

    goal: str                       # the goal as proved (after substitution)
    kind: str                       # fact | rule | naf | builtin | or
    label: str = ""                 # display label, e.g. "RULE R-10 avoid(...)"
    rule_id: str | None = None
    source: str | None = None       # fact provenance
    confidence: float | None = None
    children: list["ProofNode"] = field(default_factory=list)


class Solver:
    """SLD resolution over a FactBase + RuleBase."""

    def __init__(self, factbase: FactBase, rulebase: RuleBase,
                 max_depth: int = MAX_DEPTH) -> None:
        self.fb = factbase
        self.rb = rulebase
        self.max_depth = max_depth

    # -- public API ---------------------------------------------------------
    def query(self, goal: Compound) -> list[tuple[dict[str, Term], ProofNode]]:
        """All proofs of a single goal: [(bindings, proof_tree), …]."""
        results: list[tuple[dict[str, Term], ProofNode]] = []
        qvars = term_vars(goal)
        for subst, nodes in self._solve([goal], {}, 0):
            bindings = {v.name: apply(v, subst) for v in qvars}
            results.append((bindings, nodes[0]))
        return results

    def provable(self, goal: Compound) -> bool:
        """True iff the goal has at least one proof."""
        return next(self._solve([goal], {}, 0), None) is not None

    def solve_goals(self, goals: list, subst: Substitution | None = None,
                    ) -> Iterator[tuple[Substitution, list[ProofNode]]]:
        """Yield (substitution, proof nodes) for a sequence of goals."""
        yield from self._solve(list(goals), dict(subst or {}), 0)

    # -- core ---------------------------------------------------------------
    def _solve(self, goals: list, subst: Substitution, depth: int,
               ) -> Iterator[tuple[Substitution, list[ProofNode]]]:
        if not goals:
            yield subst, []
            return
        first, rest = goals[0], goals[1:]

        if isinstance(first, Compound):
            yield from self._solve_compound(first, rest, subst, depth)
        elif isinstance(first, Not):
            yield from self._solve_not(first, rest, subst, depth)
        elif isinstance(first, Builtin):
            yield from self._solve_builtin(first, rest, subst, depth)
        elif isinstance(first, Or):
            yield from self._solve_or(first, rest, subst, depth)
        else:  # pragma: no cover - defensive
            return

    def _solve_compound(self, goal: Compound, rest: list,
                        subst: Substitution, depth: int):
        # 1) match against stored facts
        for fact in self.fb.candidates(goal):
            s2 = unify(goal, fact.term, subst)
            if s2 is None:
                continue
            proved = term_str(apply(goal, s2))  # type: ignore[arg-type]
            if fact.source == "dl_model" and fact.confidence is not None:
                label = f"{proved}   [dl_model, conf={fact.confidence:.2f}]"
            else:
                label = f"{proved}   [fact, {fact.source}]"
            node = ProofNode(goal=proved, kind="fact", label=label,
                             source=fact.source, confidence=fact.confidence)
            for s3, rest_nodes in self._solve(rest, s2, depth):
                node.goal = term_str(apply(goal, s3))  # type: ignore[arg-type]
                yield s3, [node, *rest_nodes]
        # 2) match against rule heads (standardised apart)
        if depth >= self.max_depth:
            return
        for rule, clause in self.rb.clauses_for(goal.functor):
            fresh = standardise_apart(clause)
            s2 = unify(goal, fresh.head, subst)
            if s2 is None:
                continue
            for s3, body_nodes in self._solve(list(fresh.body), s2, depth + 1):
                for s4, rest_nodes in self._solve(rest, s3, depth):
                    proved = term_str(apply(goal, s4))  # type: ignore[arg-type]
                    node = ProofNode(
                        goal=proved, kind="rule", rule_id=rule.id,
                        label=f"RULE {rule.id} {term_str(clause.head)}",
                        children=body_nodes)
                    yield s4, [node, *rest_nodes]

    def _solve_not(self, goal: Not, rest: list, subst: Substitution, depth: int):
        inner = goal.goal
        # Negation as failure: a complete (depth-capped) search for a proof
        # of the inner goal. Any proof at all makes the negation fail.
        found = next(self._solve([inner], subst, depth + 1), None)
        if found is not None:
            return
        shown = term_str(apply(inner, subst))  # type: ignore[arg-type]
        node = ProofNode(goal=f"NOT {shown}", kind="naf",
                         label=f"NOT PROVABLE: {shown} (closed world)")
        for s2, rest_nodes in self._solve(rest, subst, depth):
            yield s2, [node, *rest_nodes]

    def _solve_builtin(self, goal: Builtin, rest: list,
                       subst: Substitution, depth: int):
        if goal.name not in _BINOPS or len(goal.args) != 2:
            return
        symbol, op = _BINOPS[goal.name]
        left = walk(goal.args[0], subst)   # type: ignore[arg-type]
        right = walk(goal.args[1], subst)  # type: ignore[arg-type]
        if isinstance(left, Var) or isinstance(right, Var):
            return  # comparisons need ground operands in this engine
        try:
            ok = op(left, right)  # type: ignore[operator]
        except TypeError:
            return
        if not ok:
            return
        shown = f"{term_str(left)} {symbol} {term_str(right)}"
        node = ProofNode(goal=shown, kind="builtin", label=f"{shown}   [builtin]")
        for s2, rest_nodes in self._solve(rest, subst, depth):
            yield s2, [node, *rest_nodes]

    def _solve_or(self, goal: Or, rest: list, subst: Substitution, depth: int):
        for branch in goal.branches:
            branch = list(branch)
            for s2, nodes in self._solve(branch + rest, subst, depth):
                branch_nodes, rest_nodes = nodes[:len(branch)], nodes[len(branch):]
                node = ProofNode(goal="OR", kind="or", label="OR",
                                 children=branch_nodes)
                yield s2, [node, *rest_nodes]


def find_all(factbase: FactBase, rulebase: RuleBase, goal: Compound,
             ) -> list[dict[str, Term]]:
    """Convenience: just the bindings of every proof of `goal`."""
    return [bindings for bindings, _ in Solver(factbase, rulebase).query(goal)]
