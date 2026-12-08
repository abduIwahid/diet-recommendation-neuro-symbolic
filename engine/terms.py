"""Term representation for the hand-built inference engine.

Terms (brain/ARCHITECTURE.md):
- atoms are plain Python strings / numbers,
- variables are `Var("X")`,
- compound terms are `Compound(functor, args)` — a fact is a *ground* compound.

Goals in a rule body are compounds plus three goal wrappers:
- `Not(goal)`        — negation as failure (closed world),
- `Builtin(name, …)` — comparisons: gte / lte / gt / lt / eq / neq,
- `Or(branches)`     — disjunction of goal sequences.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import count
from typing import Union

Term = Union[str, int, float, "Var", "Compound"]
Substitution = dict["Var", Term]


@dataclass(frozen=True)
class Var:
    """A logic variable. Identity is by name (after standardising apart)."""

    name: str

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return self.name


@dataclass(frozen=True)
class Compound:
    """A compound term / literal: functor applied to argument terms."""

    functor: str
    args: tuple = ()

    @property
    def arity(self) -> int:
        return len(self.args)

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return term_str(self)


# --------------------------------------------------------------------------
# Goal wrappers (only ever appear in rule bodies / queries, never as facts)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Not:
    """Negation as failure: succeeds iff `goal` has no proof (closed world)."""

    goal: Term


@dataclass(frozen=True)
class Builtin:
    """A built-in comparison goal, e.g. Builtin('gte', (Var('P'), 25))."""

    name: str
    args: tuple = ()


@dataclass(frozen=True)
class Or:
    """Disjunction: a tuple of branches, each a tuple of goals."""

    branches: tuple = ()


Goal = Union[Compound, Not, Builtin, Or]


# --------------------------------------------------------------------------
# Convenience constructors (used by kb/ data and by tests)
# --------------------------------------------------------------------------
def V(name: str) -> Var:
    return Var(name)


_anon_counter = count(1)


def ANON() -> Var:
    """A fresh anonymous variable (each occurrence is distinct)."""
    return Var(f"_anon{next(_anon_counter)}")


def C(functor: str, *args: Term) -> Compound:
    return Compound(functor, tuple(args))


def NOT(goal: Term) -> Not:
    return Not(goal)


def CMP(name: str, *args: Term) -> Builtin:
    return Builtin(name, tuple(args))


def OR(*branches: tuple) -> Or:
    return Or(tuple(tuple(b) for b in branches))


# --------------------------------------------------------------------------
# Substitutions
# --------------------------------------------------------------------------
def walk(term: Term, subst: Substitution) -> Term:
    """Dereference a variable through the substitution chain."""
    while isinstance(term, Var) and term in subst:
        term = subst[term]
    return term


def apply(term: Term, subst: Substitution) -> Term:
    """Apply a substitution to a term (recursively, fully dereferenced)."""
    term = walk(term, subst)
    if isinstance(term, Compound):
        return Compound(term.functor, tuple(apply(a, subst) for a in term.args))
    if isinstance(term, Not):
        return Not(apply(term.goal, subst))  # type: ignore[arg-type]
    if isinstance(term, Builtin):
        return Builtin(term.name, tuple(apply(a, subst) for a in term.args))
    if isinstance(term, Or):
        return Or(tuple(tuple(apply(g, subst) for g in branch) for branch in term.branches))
    return term


def is_ground(term: Term) -> bool:
    """True iff the term contains no variables."""
    if isinstance(term, Var):
        return False
    if isinstance(term, Compound):
        return all(is_ground(a) for a in term.args)
    return True


def term_vars(term) -> list[Var]:
    """All variables occurring in a term/goal, in first-appearance order."""
    seen: list[Var] = []

    def visit(t) -> None:
        if isinstance(t, Var):
            if t not in seen:
                seen.append(t)
        elif isinstance(t, Compound):
            for a in t.args:
                visit(a)
        elif isinstance(t, Not):
            visit(t.goal)
        elif isinstance(t, Builtin):
            for a in t.args:
                visit(a)
        elif isinstance(t, Or):
            for branch in t.branches:
                for g in branch:
                    visit(g)

    visit(term)
    return seen


def term_str(term) -> str:
    """Human-readable rendering, e.g. `recommended(quinoa_bowl, ali)`."""
    if isinstance(term, Var):
        return term.name
    if isinstance(term, Compound):
        inner = ", ".join(term_str(a) for a in term.args)
        return f"{term.functor}({inner})"
    if isinstance(term, float):
        return f"{term:g}"
    return str(term)
