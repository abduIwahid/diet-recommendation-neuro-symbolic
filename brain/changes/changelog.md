# Changelog — verified changes only

## 2026-12-09 — Frontend upgrade ("Diet Check") + live demo link (session 07)
- **Change:** `app/web.py` presentation rebuilt — Diet Check branding, illustrated SVG food background (`app/assets/bg.svg`, baked-in scrim, data-URI embed), frosted content card, sidebar profiles, fresh green/teal palette, Plus Jakarta Sans; `.streamlit/config.toml` theme added; Material icon-font CSS bug found in QA and fixed. README gained a "Live demo" section + `docs/ui-preview.png`; repo homepage set to https://diet-check.streamlit.app.
  → **Reason:** Wadi's order — frontend upgrade, full background image/video, GitHub + README update, alongside his own Streamlit Cloud deploy at diet-check.streamlit.app.
  → **Affected Area:** `app/web.py`, `app/assets/bg.svg`, `.streamlit/config.toml`, `docs/ui-preview.png`, README, GitHub metadata.
  → **Impact:** the deployed app (auto-redeploys from main) now presents as a branded product; zero behaviour change — pipeline, rules and verdicts identical.
  → **Evidence:** commit `8c5e1908` with per-file API read-back verification; local Playwright screenshots at 1280px + 390px inspected (menu + photo modes end-to-end); `app.main --demo` exit 0.
  → **Status:** Done (Verified locally; Wadi's Cloud deploy in his hands).

## 2026-12-08 — Completion round: paper PDF, report, slides, public repo (session 05)
- **Change:** NutriRec PDF filed in `paper/` (genuine IEEE version of record, 14 pp, verified) + IF 3.6 (2024) evidence recorded in `paper/reference.md`; final report written to `report/` (DOCX + PDF, 20 pages); presentation deck in `slides/` (13 slides); root README rewritten; MIT LICENSE + .gitignore added; PUBLIC repo created and pushed.
  → **Reason:** Wadi's order — create the repo and complete the full project including every submission-side item.
  → **Affected Area:** `paper/`, `report/`, `slides/`, README, LICENSE, .gitignore, GitHub.
  → **Impact:** the project is submission-complete except Dr. Sharif's approval verdict (showing Fri 11 Dec 2026).
  → **Evidence:** repo https://github.com/abduIwahid/diet-recommendation-neuro-symbolic — 99 files, commit 3b42b20f, recursive-tree read-back verified (key files + sizes, no leaked paths); demo re-run exit 0 on the shipped state. Session file `changes/sessions/2026-12-08-05-completion-repo-report-slides.md`.
  → **Status:** Done (Verified).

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

- 2026-12-09 (session 08): Web UI restructured into a four-page site (landing Home, Check a Dish with drag-and-drop photo dropzone, Menu Browser, How It Works) with shared header/footer via app/chrome.py + st.navigation; behaviour verified identical (Playwright click-through + demo exit 0). README layout + ui-preview refreshed.

- 2026-12-09 (session 09): UI de-boxed on Wadi's correction — frosted content card and bordered containers removed, content flows on the background (radial-gradient scrim in bg.svg), verdict bands softened, expanders opened up, sidebar blended; behaviour verified identical (screenshots + live AVOID verdict + demo exit 0). ui-preview refreshed.
