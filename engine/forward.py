"""Forward chaining to fixpoint, with a complete firing log.

Semantics: a rule body is *satisfied* when it is provable from the base
facts by the backward solver (facts + rules). Each round, every ground
head instance that is provable but not yet known becomes a derived fact
with provenance `derived(R-xx)`, and the firing (rule id + bindings + new
fact) is appended to the log — the log IS the forward trace required by
brain/API_SPEC.md. Rounds repeat until a round adds nothing (fixpoint).

Why bodies are evaluated by proof search rather than by matching only
stored facts: derived predicates (suitable_for, recommended, …) are never
stored, so a fact-matching-only forward chainer could never fire the
rules that consume them. Proof-search evaluation gives the same least
model for this stratified KB (negation is only applied to predicates of
strictly lower strata: violates_* → suitable/allergy_safe → recommended →
final_verdict), and it keeps forward and backward answers identical by
construction — the test suite cross-checks the two engines.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .backward import Solver
from .kb import Fact, FactBase, RuleBase
from .terms import Compound, apply, is_ground, term_str, term_vars


@dataclass
class Firing:
    """One rule firing: which rule, under which bindings, deriving what."""

    rule_id: str
    bindings: dict
    fact: Compound

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        binds = ", ".join(f"{k}={term_str(v)}" for k, v in self.bindings.items())
        return f"{self.rule_id} [{binds}] => {term_str(self.fact)}"


@dataclass
class ForwardResult:
    derived: list[Fact] = field(default_factory=list)
    firings: list[Firing] = field(default_factory=list)
    rounds: int = 0


def forward_chain(factbase: FactBase, rulebase: RuleBase,
                  max_rounds: int = 50) -> ForwardResult:
    """Derive every conclusion of the KB; return facts + firing log."""
    solver = Solver(factbase, rulebase)
    known: set[str] = {term_str(f.term) for f in factbase}
    result = ForwardResult()

    for round_no in range(1, max_rounds + 1):
        result.rounds = round_no
        new_facts: list[Fact] = []
        for rule in rulebase.rules:
            for clause in rule.clauses:
                head_vars = term_vars(clause.head)
                for subst, _nodes in solver.solve_goals(list(clause.body)):
                    head = apply(clause.head, subst)  # type: ignore[arg-type]
                    if not isinstance(head, Compound) or not is_ground(head):
                        continue
                    key = term_str(head)
                    if key in known:
                        continue
                    known.add(key)
                    fact = Fact(head, source=f"derived({rule.id})")
                    new_facts.append(fact)
                    bindings = {v.name: apply(v, subst) for v in head_vars}
                    result.firings.append(Firing(rule.id, bindings, head))
        result.derived.extend(new_facts)
        if not new_facts:
            break
    return result
