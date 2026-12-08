# Changelog — verified changes only

## 2026-12-08 — Frontend + integrations layer built (session 03)
- **Change:** `app/pipeline.py`, full CLI in `app/main.py` (menu + `--demo`), Streamlit web UI in `app/web.py`, and `tests/test_queries.py` (21 tests) added; README updated.
  → **Reason:** wire the verified symbolic backend + DL model into the end-to-end demo the brief is marked on (integration 15 + queries/explainability 10).
  → **Affected Area:** `app/`, `tests/`, README. No changes to `kb/`, `engine/`, `models/`.
  → **Impact:** the system now runs photo -> prediction -> symbolic verdict with a full reasoning trace from CLI, `--demo` script and web UI.
  → **Evidence:** full pytest suite 55/55 under `.venv/bin/python`; CLI `--demo` exit 0 (Q1-Q7, 1,145 forward-derived facts); Streamlit server HTTP 200 + AppTest click-through, zero exceptions. Session file `changes/sessions/2026-12-08-03-frontend-integrations-cli-web-tests.md`.
  → **Status:** Done (Verified).

## 2026-11-24 — Project initialized
- **Change:** Project brain created (root docs + full `/brain` per the project-brain standard, incl. TEAM / SUBMISSION / JUDGE_QA / DEMO_DATA / RETRO additions). No code yet.
  → **Reason:** Wadi's standing brain-first rule; the assignment was re-scoped the same day (see below).
  → **Affected Area:** whole project (documentation only).
  → **Impact:** Phase 0 (paper shortlist) can start; implementation is gated on instructor approval.
  → **Evidence:** session file `changes/sessions/2026-11-24-01-brain-scaffold-and-rescope.md`; brief at `~/workspace/user/files/AIC372_Semester_Project_Description.pdf`.
  → **Status:** Done (Verified).
- **Change:** Plan re-scoped from the morning SWI-Prolog expert-system brief to the afternoon Neuro-Symbolic (Python + DL + 2026 paper) brief before any design work was written.
  → **Reason:** a second, different official PDF arrived 2026-11-24 afternoon.
  → **Affected Area:** PRD, BUILD_PLAN, ARCHITECTURE, DATA_MODEL, SUBMISSION, marks map.
  → **Impact:** Prolog design discarded entirely; domain demoted to candidate status (ADR-002).
  → **Evidence:** DECISIONS ADR-001/ADR-002; both PDFs in `~/workspace/user/files/`.
  → **Status:** Done (Verified) — brief-authority confirmation by Wadi still pending.

- 2026-12-08 (session 04): QA + Reviewer pass complete (55/55 tests, accuracy claim independently verified 0.80@100 vs 0.77 claimed); Coordinator applied the Reviewer's must-fix doc/spec corrections + ask_goal dedupe; paper/reference.md filed. Build closed; submission artefacts (paper PDF/IF, report, slides) remain.
