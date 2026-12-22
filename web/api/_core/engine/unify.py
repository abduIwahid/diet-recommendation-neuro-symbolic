"""Robinson unification with the occurs check.

`unify(t1, t2, subst)` returns an extended substitution, or `None` on
failure. The input substitution is never mutated. Standardising apart
(renaming a rule's variables fresh at every use) lives in `engine/kb.py`
and is applied by the solver before each rule use.
"""
from __future__ import annotations

from .terms import Compound, Substitution, Term, Var, apply, walk


def occurs_check(var: Var, term: Term, subst: Substitution) -> bool:
    """True iff `var` occurs in `term` (under `subst`) — binding would loop."""
    term = walk(term, subst)
    if isinstance(term, Var):
        return term == var
    if isinstance(term, Compound):
        return any(occurs_check(var, a, subst) for a in term.args)
    return False


def unify(t1: Term, t2: Term, subst: Substitution) -> Substitution | None:
    """Unify two terms under `subst`; return the extended subst or None."""
    working = dict(subst)
    result = _unify(t1, t2, working)
    return result


def _unify(t1: Term, t2: Term, subst: Substitution) -> Substitution | None:
    t1 = walk(t1, subst)
    t2 = walk(t2, subst)

    if isinstance(t1, Var):
        if isinstance(t2, Var) and t1 == t2:
            return subst
        if occurs_check(t1, t2, subst):
            return None
        subst[t1] = t2
        return subst
    if isinstance(t2, Var):
        return _unify(t2, t1, subst)

    if isinstance(t1, Compound) and isinstance(t2, Compound):
        if t1.functor != t2.functor or t1.arity != t2.arity:
            return None
        for a1, a2 in zip(t1.args, t2.args):
            subst = _unify(a1, a2, subst)
            if subst is None:
                return None
        return subst

    # Both atoms (str / number): unify iff equal. bool is excluded on purpose
    # (True == 1 in Python would be a silent bug in a KB).
    if type(t1) is type(t2) and t1 == t2:
        return subst
    if isinstance(t1, (int, float)) and isinstance(t2, (int, float)) and t1 == t2:
        return subst
    return None


def unify_all(pairs, subst: Substitution) -> Substitution | None:
    """Unify a sequence of (term, term) pairs, threading the substitution."""
    for a, b in pairs:
        subst = unify(a, b, subst)
        if subst is None:
            return None
    return subst


__all__ = ["unify", "unify_all", "occurs_check", "apply"]
