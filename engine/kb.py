"""Knowledge-base containers: FactBase and RuleBase.

- Every fact carries provenance `(source, confidence)` —
  source ∈ {kb, dl_model, derived(R-xx)} (brain/ARCHITECTURE.md).
- Facts are indexed by (functor, arity) so goal matching stays cheap.
- Rules are data: `Rule` objects with one or more `Clause`s (head + body).
  A rule with several clauses is one numbered rule with alternative
  derivations (e.g. R-20's base + recursive clauses for category_member).
- `standardise_apart` renames a clause's variables fresh at every use —
  mandatory for correct SLD resolution when a rule fires twice in a proof.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import count

from .terms import Compound, Goal, Term, Var, apply, term_str, term_vars


@dataclass(frozen=True)
class Fact:
    """A ground fact plus its provenance."""

    term: Compound
    source: str = "kb"
    confidence: float | None = None

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return term_str(self.term)


class FactBase:
    """An indexed store of ground facts with provenance."""

    def __init__(self) -> None:
        self._index: dict[tuple[str, int], list[Fact]] = {}
        self._keys: set[str] = set()

    def add(self, term: Compound, source: str = "kb",
            confidence: float | None = None) -> Fact:
        """Add a ground fact (duplicates of term+source are ignored)."""
        fact = Fact(term, source, confidence)
        key = f"{term_str(term)}|{source}"
        if key not in self._keys:
            self._keys.add(key)
            self._index.setdefault((term.functor, term.arity), []).append(fact)
        return fact

    def candidates(self, pattern: Compound) -> list[Fact]:
        """All facts whose functor/arity could unify with `pattern`."""
        return list(self._index.get((pattern.functor, pattern.arity), ()))

    def contains_ground(self, term: Compound) -> bool:
        return any(f.term == term for f in self.candidates(term))

    def functors(self) -> set[str]:
        return {functor for (functor, _arity) in self._index}

    def __len__(self) -> int:
        return sum(len(v) for v in self._index.values())

    def __iter__(self):
        for facts in self._index.values():
            yield from facts


# --------------------------------------------------------------------------
# Rules
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Clause:
    """One `head :- body` clause of a rule."""

    head: Compound
    body: tuple = ()


@dataclass(frozen=True)
class Rule:
    """A numbered KB rule (R-01 … R-25) with one or more clauses."""

    id: str
    name: str
    clauses: tuple
    comment: str = ""


class RuleBase:
    """An ordered store of rules, indexed by head functor."""

    def __init__(self, rules: list[Rule]) -> None:
        self.rules: list[Rule] = list(rules)
        self._by_head: dict[str, list[tuple[Rule, Clause]]] = {}
        for rule in self.rules:
            for clause in rule.clauses:
                self._by_head.setdefault(clause.head.functor, []).append((rule, clause))

    def clauses_for(self, functor: str) -> list[tuple[Rule, Clause]]:
        return list(self._by_head.get(functor, ()))

    def get(self, rule_id: str) -> Rule:
        for rule in self.rules:
            if rule.id == rule_id:
                return rule
        raise KeyError(rule_id)

    def __len__(self) -> int:
        return len(self.rules)


# --------------------------------------------------------------------------
# Standardising apart
# --------------------------------------------------------------------------
_fresh_counter = count(1)


def standardise_apart(clause: Clause) -> Clause:
    """Return a copy of `clause` with every variable renamed fresh.

    Without this, using the same rule twice in one proof would force both
    uses to share bindings (the classic SLD correctness bug, test E-04).
    """
    tag = next(_fresh_counter)
    mapping: dict[Var, Var] = {}
    for var in term_vars(clause.head) + [v for g in clause.body for v in term_vars(g)]:
        if var not in mapping:
            mapping[var] = Var(f"{var.name}#{tag}")
    new_head = apply(clause.head, mapping)  # type: ignore[arg-type]
    new_body = tuple(apply(g, mapping) for g in clause.body)  # type: ignore[arg-type]
    return Clause(new_head, new_body)  # type: ignore[arg-type]
