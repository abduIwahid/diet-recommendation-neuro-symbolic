*Draft — for presentation to the instructor on selection*

# Neuro-Symbolic Restaurant Menu & Diet Recommendation with a Rule-Based Reasoning Engine

**AIC372 — Knowledge Representation and Reasoning · Semester Project Proposal**
**Team:** Abdul Wahid · Faseeh · Daniyal Badshah

## 1. The paper we will implement

Deng, X., & Tu, W. (2026). "Personalized Nutrition-Aware Dietary Recommendation
With Multimodal Large Language Models" (NutriRec). *IEEE Access*, vol. 14,
pp. 21791–21804, published 3 February 2026. DOI: 10.1109/ACCESS.2026.3660702.

NutriRec is a multimodal-LLM framework for personalized dietary recommendation
that links nutritional reasoning with collaborative dietary patterns. It builds
unified representations of meals and food items from textual descriptions,
ingredient lists, nutrient profiles, and images, and recommends dishes matched
to a user's nutritional needs and dietary patterns.

## 2. What we will build

- **DL model:** fine-tune a ResNet-18 dish classifier on a Food-101 subset
  (25 dish classes; 7,500 train / 1,250 val / 2,500 test images), in PyTorch.
  The frozen ImageNet backbone is a fixed feature extractor; only the
  classifier head is trained — laptop-feasible in hours.
- **Prediction → facts:** each prediction becomes symbolic facts
  (`predicted_dish/3` with confidence; all predictions are asserted with
  their confidence as provenance — below 0.60 the match rule R-14 withholds
  the dish match, so no verdict can be derived from them; see R-15).
- **Knowledge base:** 597 hand-built facts — 33 dishes (25 model classes + 8
  menu-only alternatives), each with ingredients and a full nutrition panel
  (calories, protein, carbs, fat, sugar, sodium, fibre), diet definitions
  (vegan / vegetarian / gluten-free / diabetic / low-calorie), and 3
  fully-profiled demo users (diet, allergies, health conditions, goals).
- **Rules:** exactly 25 rules (R-01…R-25) covering diet suitability, allergy
  bans, calorie limits, health-condition restrictions, conflict handling
  (model says "eat", allergy fact says "don't" — the exception rule decides),
  and alternative-dish recommendation.
- **Inference engine:** hand-built in pure Python — unification with occurs
  check, SLD backward chaining with proof trees, forward chaining to fixpoint,
  and a tracer that renders every conclusion as a step-by-step reasoning
  trace. No Prolog, no off-the-shelf reasoner, per the brief.
- **Queries & demo:** a query interface answering 5+ sample queries (e.g.
  "Is this dish suitable for Sara, and why?", "What should she eat instead?"),
  each answered with its trace; a dish-photo demo (photo in → verdict out).

## 3. Declared extension — read this before approving

NutriRec's reasoning core is a multimodal large language model: it has no
knowledge base, no rules, no inference engine, and no reasoning traces. The
brief requires exactly those things (hand-built KB + 20–25 rules + hand-built
inference engine), so a literal implementation of NutriRec cannot satisfy the
brief. We state openly that we implement **NutriRec's problem** — personalized,
nutrition-aware dish recommendation from a dish image plus a user profile —
and **replace its LLM reasoning core with our own symbolic layer**: a small
fine-tuned CNN for dish recognition plus a hand-built KB, 25 rules, and a
hand-built engine. The paper's problem framing, nutritional-reasoning idea,
and personalization goal are implemented as published; the reasoning engine
on top of them is our addition, documented as such.

## 4. Work division

- **Abdul Wahid** — DL model, prediction→fact integration, the paper's
  methodology and its faithful reproduction.
- **Faseeh** — knowledge base and the 25 rules (dishes, ingredients,
  nutrition, diets, allergies, conditions).
- **Daniyal Badshah** — inference engine, query interface and reasoning
  traces; report and slides.

## 5. Tools

Python · PyTorch (CPU training on the frozen-backbone features) · a hand-built
rule engine in pure Python — no Prolog and no off-the-shelf reasoner, per the
brief.

## 6. Status at drafting (8 Dec 2026, ~12:20 PKT)

- **Symbolic backend BUILT and verified:** `kb/` (597 facts, 25 rules) +
  `engine/` (unification, backward/forward chaining, tracer) — **pytest 34/34
  green**; forward chaining derives 1,145 facts to fixpoint; forward and
  backward engines agree on every checked recommendation.
- **DL training RUNNING** since 12:18 PKT today (ResNet-18 head, 60 epochs,
  early stopping); no checkpoint yet.
- **Still to build:** the CLI / demo query interface (`app/main.py` is a
  stub); the paper PDF and impact-factor evidence still to be filed in
  `paper/` (impact factor must be verified on the journal's official page —
  no figure is quoted here from memory).
- **Approval status UNKNOWN:** this proposal has not yet been shown to
  Dr. Sharif. If he approved the diet domain in today's (Tue 8 Dec,
  10:00–11:30) KRR class, that approval supersedes this note — otherwise
  this proposal is for the **Friday 11 Dec, 08:30, LT 8** KRR class.

## 7. Viva caveat (honest)

If the instructor requires the paper's method to be implemented literally
(the multimodal-LLM core), this direction cannot satisfy the brief's
hand-built-engine requirement, and the fallback is the Rice Disease proposal
(`proposal/RICE_PROPOSAL.md` — 2026 Elsevier paper, IF 8.9, repo already
live). The diet direction stands or falls on the instructor accepting the
declared extension in Section 3.
