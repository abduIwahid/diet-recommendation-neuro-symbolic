"""CLI for the Restaurant Menu & Diet Recommendation System.

Surface exactly per brain/API_SPEC.md:
  1) ask a goal            e.g.  recommended(Dish, ali)
  2) run demo queries Q1-Q7
  3) classify an image and reason about it   (needs the project .venv)
  4) forward-chain everything and list derived facts (summary + count)
  5) show KB stats
  0) exit

Non-interactive demo-day safety net:
  python -m app.main --demo     (or .venv/bin/python -m app.main --demo)

All input errors are friendly messages + re-prompt, never a traceback.
An underivable goal is a first-class answer: "No proof found".
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from engine.backward import Solver
from engine.forward import forward_chain
from engine.terms import C, V, Var, term_str
from engine.tracer import explain_final_verdict, render_firings, render_proof
from kb.facts import build_factbase, fact_counts
from kb.rules import build_rulebase
from kb.vocabulary import PREDICATES, is_registered

from app import pipeline

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEMO_DATA = PROJECT_ROOT / "demo_data"


# ----------------------------------------------------------------------
# Goal parsing (menu option 1)
# ----------------------------------------------------------------------
_GOAL_RE = re.compile(r"^\s*([a-z][a-z0-9_]*)\s*\((.*)\)\s*$", re.DOTALL)


class GoalError(ValueError):
    """A user-facing parse/validation problem (never a traceback)."""


def parse_goal(text: str):
    """Parse `functor(arg, ...)`; Capitalised args are variables.

    Numbers become int/float; anything else is an atom. Raises GoalError
    with a friendly message for malformed input, unknown predicates and
    wrong arity.
    """
    match = _GOAL_RE.match(text or "")
    if not match:
        raise GoalError(
            "That does not look like a goal. Use the form "
            "predicate(Arg, ...) — e.g. recommended(Dish, ali) — with "
            "variables Capitalised.")
    functor, arg_text = match.group(1), match.group(2).strip()
    raw_args = [a.strip() for a in arg_text.split(",")] if arg_text else []
    if any(not a for a in raw_args):
        raise GoalError("Empty argument in goal — check the commas.")
    args = []
    for raw in raw_args:
        if raw[0].isupper() or raw.startswith("_"):
            args.append(Var(raw))
        else:
            try:
                args.append(int(raw))
                continue
            except ValueError:
                pass
            try:
                args.append(float(raw))
                continue
            except ValueError:
                pass
            if not re.fullmatch(r"[a-z0-9_]+", raw):
                raise GoalError(
                    f"Argument {raw!r} is not a valid atom, number or "
                    f"Capitalised variable.")
            args.append(raw)
    if functor not in PREDICATES:
        raise GoalError(
            f"Unknown predicate {functor!r}. Known predicates: "
            + ", ".join(sorted(PREDICATES)))
    if not is_registered(functor, len(args)):
        spec = PREDICATES[functor]
        raise GoalError(
            f"Wrong number of arguments for {functor}: it takes "
            f"{spec.arity} ({spec.meaning}).")
    return C(functor, *args)


def ask_goal(fb, rb, text: str) -> str:
    """Answer one parsed goal as text: bindings + proof, or No proof found."""
    try:
        goal = parse_goal(text)
    except GoalError as exc:
        return f"Sorry: {exc}"
    solver = Solver(fb, rb)
    try:
        results = solver.query(goal)
    except Exception:  # the engine answers, it does not crash the CLI
        return f"GOAL {term_str(goal)}\nNo proof found."
    if not results:
        return f"GOAL {term_str(goal)}\nNo proof found."
    lines = []
    seen_bindings = set()
    for bindings, node in results:
        key = tuple(sorted((k, term_str(v)) for k, v in bindings.items()))
        if key in seen_bindings:
            continue  # same answer via a second derivation (e.g. R-05 clauses)
        seen_bindings.add(key)
        if bindings:
            bound = ", ".join(f"{k} = {term_str(v)}" for k, v in bindings.items())
            lines.append(f"YES — {bound}")
        else:
            lines.append("YES")
        lines.append(render_proof(node))
    return "\n".join(lines)


# ----------------------------------------------------------------------
# Demo queries Q1-Q7
# ----------------------------------------------------------------------
def _print_package(pkg: dict, out=print) -> None:
    if pkg.get("predictions"):
        out("  Predictions (top-3):")
        for label, conf in pkg["predictions"]:
            out(f"    {label}: {conf:.3f}")
    if pkg.get("matched") is False:
        out("  Matched dish: none (uncertain prediction, R-15)")
    elif pkg.get("dish"):
        conf = pkg.get("confidence")
        conf_txt = f" (confidence {conf:.3f})" if conf is not None else ""
        out(f"  Dish: {pkg['dish']}{conf_txt}")
    verdict = pkg.get("verdict")
    out(f"  Final verdict for {pkg['user']}: "
        f"{verdict if verdict else 'no verdict derivable'}")
    if pkg.get("cautions"):
        out(f"  Cautions: {', '.join(pkg['cautions'])}")
    if pkg.get("portion_advice"):
        out(f"  Portion advice: {', '.join(pkg['portion_advice'])}")
    if pkg.get("alternatives"):
        out(f"  Alternatives [{pkg['alternatives_kind']}]: "
            f"{', '.join(pkg['alternatives'])}")
    out("  Reasoning trace:")
    for line in pkg["explanation"].splitlines():
        out(f"    {line}")


def run_demo_queries(out=print) -> None:
    fb = build_factbase()
    rb = build_rulebase()
    solver = Solver(fb, rb)

    out("=" * 72)
    out("Q1  What dishes are recommended for Ali?   [backward chaining]")
    out("    Goal: recommended(Dish, ali)")
    dishes = sorted({str(b["Dish"]) for b, _node in
                     solver.query(C("recommended", V("Dish"), "ali"))})
    out(f"    Answer: {', '.join(dishes)}")

    out("=" * 72)
    out("Q2  Why is quinoa_bowl recommended for Ali?   [backward + trace]")
    results = solver.query(C("recommended", "quinoa_bowl", "ali"))
    if results:
        for line in render_proof(results[0][1]).splitlines():
            out(f"    {line}")
    else:
        out("    No proof found.")

    out("=" * 72)
    out("Q3  Is pad_thai safe for Sara (nut allergy)?   [NAF + conflict]")
    out("    Driven through the profile-only path (dish atom, no photo),")
    out("    because demo_data/ holds no pad_thai image.")
    _print_package(pipeline.analyse_dish("sara", "pad_thai"), out)

    out("=" * 72)
    out("Q4  A photo: what is it, and should the user eat it?   [DL -> KB]")
    pizza = DEMO_DATA / "pizza_01.jpg"
    try:
        pkg = pipeline.analyse_image(pizza, "bilal")
        out(f"    Image: {pizza.name} for bilal (diabetes, maintenance)")
        _print_package(pkg, out)
    except ImportError as exc:
        out(f"    {exc}")
    except FileNotFoundError as exc:
        out(f"    {exc}")
    sushi = DEMO_DATA / "sushi_01.jpg"
    try:
        pkg = pipeline.analyse_image(sushi, "sara")
        out(f"    Image: {sushi.name} for sara (nut allergy, weight_loss)")
        _print_package(pkg, out)
    except ImportError as exc:
        out(f"    {exc}")
    except FileNotFoundError as exc:
        out(f"    {exc}")

    out("=" * 72)
    out("Q5  What follows from today's facts?   [forward chaining]")
    result = forward_chain(build_factbase(), build_rulebase())
    out(f"    Derived {len(result.derived)} facts in {result.rounds} rounds "
        f"({len(result.firings)} rule firings logged).")
    out("    First firings:")
    for line in render_firings(result.firings[:10]).splitlines():
        out(f"      {line}")

    out("=" * 72)
    out("Q6  A safe alternative to pad_thai for Sara   [safe_swap, R-19]")
    pkg = pipeline.analyse_dish("sara", "pad_thai")
    out(f"    safe_swap alternatives: {', '.join(pkg['alternatives'])}")

    out("=" * 72)
    out("Q7  Is there a vegan dessert under 300 kcal?   [graceful failure]")
    found = pipeline.vegan_desserts_under(300)
    if found:
        out(f"    Answer: {', '.join(found)}")
    else:
        out("    No proof found: no dessert-category dish is both "
            "vegan-suitable (R-02) and under 300 kcal. "
            "(chocolate_cake is 450 kcal and not vegan; ice_cream is "
            "280 kcal but contains dairy/egg.)")
    out("=" * 72)


# ----------------------------------------------------------------------
# Menu actions
# ----------------------------------------------------------------------
def _kb_stats(out=print) -> None:
    fb = build_factbase()
    rb = build_rulebase()
    counts = fact_counts(fb)
    out(f"Facts: {len(fb)} total")
    for functor in sorted(counts):
        out(f"  {functor}: {counts[functor]}")
    out(f"Rules: {len(rb)} (R-01 to R-25)")
    out(f"Predicates registered: {len(PREDICATES)}")


def _forward_summary(out=print, ask=input) -> None:
    result = forward_chain(build_factbase(), build_rulebase())
    out(f"Derived {len(result.derived)} facts in {result.rounds} rounds; "
        f"{len(result.firings)} firings logged.")
    by_rule: dict[str, int] = {}
    for firing in result.firings:
        by_rule[firing.rule_id] = by_rule.get(firing.rule_id, 0) + 1
    out("Firings by rule: " + ", ".join(
        f"{rid}={n}" for rid, n in sorted(by_rule.items())))
    out("Sample derived facts:")
    for fact in result.derived[:15]:
        out(f"  {term_str(fact.term)}   [{fact.source}]")
    if ask is not None:
        answer = ask(f"Show all {len(result.derived)} derived facts? [y/N] ")
        if answer.strip().lower() == "y":
            for fact in result.derived:
                out(f"  {term_str(fact.term)}   [{fact.source}]")


def _classify_image(ask=input, out=print) -> None:
    image = ask("Image path (e.g. demo_data/pizza_01.jpg): ").strip()
    user = ask("User (ali / sara / bilal): ").strip().lower()
    if user not in pipeline.DEMO_USERS:
        out(f"Unknown user {user!r}. Demo users: "
            f"{', '.join(pipeline.DEMO_USERS)}.")
        return
    path = Path(image)
    if not path.is_absolute() and not path.exists():
        path = PROJECT_ROOT / path
    try:
        pkg = pipeline.analyse_image(path, user)
    except FileNotFoundError:
        out(f"Sorry: no image file at {image!r}. Check the path and try again.")
        return
    except ImportError as exc:
        out(str(exc))
        return
    _print_package(pkg, out)


MENU = """\
------------------------------------------------------------------
Restaurant Menu & Diet Recommendation System
  1) Ask a goal            (e.g. recommended(Dish, ali))
  2) Run demo queries Q1-Q7
  3) Classify an image and reason about it
  4) Forward-chain everything and list derived facts
  5) Show KB stats
  0) Exit"""


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--demo" in argv:
        run_demo_queries()
        return
    fb = build_factbase()
    rb = build_rulebase()
    print(MENU)
    while True:
        try:
            choice = input("Choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if choice == "0":
            return
        elif choice == "1":
            try:
                goal_text = input("Goal: ")
            except (EOFError, KeyboardInterrupt):
                print()
                return
            print(ask_goal(fb, rb, goal_text))
        elif choice == "2":
            run_demo_queries()
        elif choice == "3":
            _classify_image()
        elif choice == "4":
            _forward_summary()
        elif choice == "5":
            _kb_stats()
        else:
            print("Sorry: please enter a number from the menu (0-5).")
        print(MENU)


if __name__ == "__main__":  # pragma: no cover
    main()
