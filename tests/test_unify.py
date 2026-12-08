"""E-series engine unit tests: unification (TESTING.md E-01 … E-04)."""
from engine.terms import C, V, apply, term_str
from engine.unify import occurs_check, unify


def test_atom_unifies_with_itself():
    assert unify("pizza", "pizza", {}) == {}
    assert unify(42, 42, {}) == {}


def test_different_atoms_fail():
    assert unify("pizza", "sushi", {}) is None
    assert unify(42, 43, {}) is None


def test_variable_binds_to_atom():
    subst = unify(V("X"), "pizza", {})
    assert subst is not None and subst[V("X")] == "pizza"


def test_compound_cross_binding():
    # E-02: unify f(X, b) with f(a, Y) -> {X=a, Y=b}
    subst = unify(C("f", V("X"), "b"), C("f", "a", V("Y")), {})
    assert subst is not None
    assert subst[V("X")] == "a"
    assert subst[V("Y")] == "b"


def test_functor_and_arity_mismatch_fail():
    assert unify(C("f", "a"), C("g", "a"), {}) is None
    assert unify(C("f", "a"), C("f", "a", "b"), {}) is None


def test_occurs_check_blocks_infinite_term():
    # E-03: X cannot unify with f(X)
    assert occurs_check(V("X"), C("f", V("X")), {})
    assert unify(V("X"), C("f", V("X")), {}) is None
    # nested occurrence is also caught
    assert unify(V("X"), C("f", C("g", V("X"))), {}) is None


def test_variable_variable_and_chains():
    subst = unify(V("X"), V("Y"), {})
    subst = unify(V("Y"), "ramen", subst)
    assert apply(V("X"), subst) == "ramen"


def test_input_substitution_is_not_mutated():
    original = {}
    unify(V("X"), "pizza", original)
    assert original == {}


def test_apply_renders_ground_term():
    subst = unify(C("dish", V("D"), "italian"), C("dish", "pizza", V("C")), {})
    assert term_str(apply(C("dish", V("D"), V("C")), subst)) == "dish(pizza, italian)"
