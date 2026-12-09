# Restaurant Menu & Diet Recommendation System — a Neuro-Symbolic System

> A Deep Learning model's predictions become **symbolic facts**, reasoned
> over by a hand-built knowledge base (597 facts, **25 logical rules**) and a
> hand-written inference engine (unification, forward + backward chaining) —
> and every conclusion carries a readable **reasoning trace** (its proof).

**Course:** Knowledge Representation and Reasoning (AIC372), COMSATS
University Islamabad, Attock Campus — Fall 2026. Instructor: Dr. M. Sharif.
**Team:** Abdul Wahid · Faseeh · Daniyal Badshah (division in `brain/TEAM.md`).

## Live demo

**Try it: [diet-check.streamlit.app](https://diet-check.streamlit.app)** —
pick a demo profile (or build a custom one), choose a dish from the menu
or a photo, and get a colour-coded verdict with cautions, portion advice,
alternatives and the full reasoning trace behind it.

![Diet Check web UI](docs/ui-preview.png)

## The implemented paper — and our declared extension

Deng, X., & Tu, W. (2026). *Personalized Nutrition-Aware Dietary
Recommendation With Multimodal Large Language Models* (NutriRec).
**IEEE Access**, vol. 14, pp. 21791–21804. DOI:
[10.1109/ACCESS.2026.3660702](https://doi.org/10.1109/ACCESS.2026.3660702)
(IEEE Access impact factor 3.6, 2024 — evidence in `paper/reference.md`;
the paper PDF itself is in `paper/`, CC BY 4.0.)

NutriRec's reasoning core is a multimodal LLM: it has no knowledge base, no
rules and no inference engine. The course brief requires exactly those, so —
stated openly — **we implement NutriRec's problem** (personalised,
nutrition-aware dish recommendation from a dish image + a user profile) and
**replace its LLM core with our symbolic layer**: a small CNN dish
classifier + a hand-built KB, 25 rules and a hand-built engine. Full
rationale: `proposal/DIET_PROPOSAL.md` §3.

## Verified results (measured, not promised)

| Component | Result |
|---|---|
| Dish classifier (ResNet-18, Food-101 subset, 25 classes) | **77.0% top-1** on the full 2,500-image test split (val 72.4%); independent re-check on 100 fresh images: 80/100 |
| Knowledge base | 597 hand-built facts · 33 dishes · 45-predicate registry |
| Rules | exactly 25 (R-01…R-25): NAF ×6, recursion, comparisons, disjunction, conflict priority |
| Inference engine | pure-Python: unification with occurs check, backward chaining with proof trees, forward chaining → **1,145 derived facts** at fixpoint |
| Tests | **55/55 pytest tests pass** (34 symbolic-backend + 21 query tests) |

Honest scaling note: to fit a CPU budget the CNN's ImageNet backbone stayed
frozen and only the classifier head was trained, on cached frozen features,
with no augmentation and no deeper fine-tuning. Details:
`models/metrics.json`, `models/README.md`.

## Run it

```bash
# scripted demo — the whole Q1–Q7 run, non-interactive (demo-day safety net)
.venv/bin/python -m app.main --demo

# interactive CLI (engine-only paths also work under plain python3)
.venv/bin/python -m app.main

# web UI — demo profiles + custom profile form + photo upload
.venv/bin/streamlit run app/web.py        # http://localhost:8501

# tests (budget ~2 minutes)
.venv/bin/python -m pytest tests/ -q
```

Setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.

Demo highlights (real runs): a pizza photo for Bilal (diabetes) is
recognised at 0.995 confidence but gets **no recommendation** — the rules
withhold it; pad_thai for Sara (nut allergy) derives both a recommendation
path and an allergy `avoid`, and the conflict rule R-12 decides, printing a
`CONFLICT:` line in the trace; a sushi photo at 0.43 confidence is honestly
reported **uncertain** (below the 0.60 threshold, R-15) with no verdict.

## The pipeline

```
 dish photo ──▶ ResNet-18 ──▶ (label, confidence) ──▶ integrate.py
                                                          │ predicted_dish/3
                                                          ▼  fact + provenance
 ┌──────────────────────────────────────────────────────────────┐
 │ Knowledge base — 597 facts + 25 FOL/Horn rules               │
 │ Inference engine — unification · backward chaining (proof    │
 │ trees) · forward chaining (fixpoint) · conflict rules        │
 └────────────┬─────────────────────────────────────────────────┘
              ▼
   verdict + reasoning trace + cautions + alternatives (CLI & web UI)
```

## Repository layout

```
app/        pipeline, CLI (app/main.py), Streamlit UI: app/web.py is
            the multipage entry (st.navigation, main file unchanged);
            shared chrome (header, footer, styles, profile sidebar,
            results renderer) in app/chrome.py; pages in app/pages/
            (Home landing, Check a Dish with drag-and-drop photo
            upload, Menu Browser, How It Works); art in app/assets/
docs/       ui-preview.png — screenshot of the web UI landing page
engine/     terms, unification, KB store, backward/forward chaining, tracer, DL bridge
kb/         facts (597), the 25 rules, predicate vocabulary
models/     dataset build, training, inference; metrics.json + labels.json
            (checkpoints are NOT in this repo — 44.8 MB; retrain with
             models/train.py, see models/README.md)
tests/      pytest: engine + unification + 15 expected-output queries
demo_data/  12 sample dish photos used by the demo
paper/      NutriRec PDF (CC BY 4.0) + reference.md (citation, IF evidence)
proposal/   DIET_PROPOSAL.md (incl. the declared extension) + rice fallback
report/     final project report (DOCX + PDF)
slides/     presentation deck for the instructor showing
brain/      the project brain — start at brain/00-START-HERE.md
```

## Marks map (brief §6)

Paper 10 · DL 15 · KR + KB 20 · Rules + inference 20 · Integration 15 ·
Queries + explainability 10 · Testing + demo 10 = **100**.
Full mapping: `brain/DEMO_PITCH.md`.

## Known limitations (stated, not hidden)

Portion rule R-25 does not consume BMI (BMI/age/dislikes facts are
rule-dead); caution/portion answers carry no proof trace; safe-swap lists
are broad (root-category walk); the KB is closed-world — an unlisted
ingredient is treated as absent; the 0.60 confidence threshold is a policy
choice. Nutrition values are per-serving estimates for a course project —
**this system is not medical or dietary advice.**

## License

MIT — see `LICENSE`. The NutriRec paper PDF remains © its authors under
CC BY 4.0. Food-101 images are not redistributed here (see `data/README.md`).
