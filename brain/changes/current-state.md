# Current state — what actually exists right now

**As of 2026-11-24 (session 01).**

- **Exists:** the complete project brain (documentation only). Project root:
  AGENT.md, README.md, CONTRIBUTING.md. `paper/` holds only a README
  placeholder. **No code, no repo initialised yet, no paper selected.**
- **Current phase:** Phase 0 — paper shortlist (BUILD_PLAN.md). The
  instructor-approval gate has NOT cleared; no implementation may start.
- **Authoritative brief (assumed):** afternoon document
  `AIC372_Semester_Project_Description.pdf` (neuro-symbolic, Python).
  ⚠️ **Inconsistency to resolve:** the morning Prolog brief also exists;
  Wadi's confirmation of which is authoritative is pending (ADR-001).
- **Domain:** not locked. Leading candidate: restaurant/diet (Direction A,
  PAPER_SELECTION.md). Domain + paper are decided together at the gate.
- **Team:** Abdul Wahid, Faseeh, Daniyal Badshah — division in TEAM.md is a
  proposal awaiting Wadi's sign-off.
- **Open unknowns:** due date (not in the brief), submission format/channel,
  group number (only relevant if the morning brief revives), training
  compute choice. See SUBMISSION.md + DECISIONS.md open decisions.
- **Deprecated/removed:** everything from the morning Prolog brief (SWI-Prolog
  file plan, 40-facts/15-rules targets, `AIC372_Project_GroupNo.zip`) —
  discarded in session 01 before being written into any plan file.

## Resolution — 24 Nov 2026 (19:33 PKT)
Wadi confirmed: the AFTERNOON neuro-symbolic brief is authoritative; the morning Prolog brief is superseded. Both were sent by Dr. Sharif. The plan in this brain stands as written.

## Update — 8 Dec 2026 (session 02, Backend Engineer)
- **Domain locked to Direction A** (restaurant menu & diet recommendation);
  the symbolic backend is BUILT: `kb/` (597 facts, 25 rules, 45-predicate
  registry), `engine/` (unification with occurs check, SLD backward chaining
  with proof trees, forward chaining to fixpoint, tracer, DL integration
  boundary), `tests/` — **pytest 34/34 green**. Forward chaining derives
  1,145 facts from the base KB. Details:
  `brain/changes/sessions/2026-12-08-02-symbolic-backend-built.md`.
- **Still open:** `models/` (DL training — ML agent), `app/main.py` CLI
  (stub only — UI agent), paper selection record in `paper/`.

## Update — 8 Dec 2026 (session 03, Frontend + Integrations Engineer)
- **End-to-end demo BUILT + VERIFIED:** `app/pipeline.py` (image ->
  predict -> integrate -> verdict package; profile-only path; custom
  runtime profiles), `app/main.py` CLI per API_SPEC incl. `--demo`,
  `app/web.py` Streamlit UI, `tests/test_queries.py` (21 new tests).
  **Full suite: 55/55 passed** under `.venv/bin/python -m pytest`.
  CLI `--demo` runs Q1-Q7 start to finish (Q5: 1,145 derived facts);
  web UI verified headless (HTTP 200 + Streamlit AppTest click-through
  with zero exceptions). Details + honest model-accuracy notes:
  `brain/changes/sessions/2026-12-08-03-frontend-integrations-cli-web-tests.md`.
- **Still open:** paper selection record in `paper/`; demo-day runbook
  rehearsal on the presentation machine.
- DATA_MODEL.md's vocabulary + rule-plan tables now describe the AS-BUILT
  system (25 rules, R-01…R-25); `kb/rules.py` is the source of truth.

## Build closed — 8 Dec 2026 (session 04)
Full pipeline verified end-to-end by builders + independent QA + Reviewer +
Coordinator regression. Remaining work is submission-side only: file the
NutriRec PDF + IF evidence in paper/, write the final report + slides, and
confirm Dr. Sharif's paper+domain approval (recorded UNKNOWN). Known
limitations are listed in session 04's note — all documented, none hidden.

## Completion — 8 Dec 2026 (session 05)
Wadi ordered the full completion + repo. DONE: NutriRec PDF filed in
`paper/` (genuine IEEE version of record, verified; IF 3.6 (2024) evidence
in `paper/reference.md`); final report in `report/` (DOCX + PDF, 20 pages);
slides in `slides/` (13 slides, 16:9); PUBLIC repo live at
https://github.com/abduIwahid/diet-recommendation-neuro-symbolic
(99 files pushed, tree read-back verified; checkpoints + dataset excluded
by design and documented). Demo re-run on the shipped state: exit 0.
**Only open item: Dr. Sharif's paper+domain approval — showing Friday
11 Dec 2026, 08:30, LT 8; record his verdict after that class.**
Details: `brain/changes/sessions/2026-12-08-05-completion-repo-report-slides.md`.

## Report rebuild — 8 Dec 2026 (session 06)
Wadi's order: organize the report, fix font sizes, add visuals/graphs, cut
the detail. DONE: `report/generate_report.py` rewritten — consistent
Calibri hierarchy (H1 16 / H2 13 / body 11), page numbers, short contents,
**20 pp → 15 pp**, prose cut to main points + bullets. Six matplotlib
figures from real data only: architecture diagram, dataset/accuracy
results, per-class accuracy (all 25, two-panel), rules-by-group chart,
testing summary (55/55), Q2 proof-tree diagram. Full 25-rule table moved
to Appendix B (compact). QA gate passed by visual inspection of rendered
pages (title, architecture, DL, rules, results, testing, appendix) — two
chart-label clipping defects found and fixed before shipping.

## Frontend upgrade + live link — 9 Dec 2026 (session 07)
Wadi's order: upgrade the frontend, full SVG/video background, update
GitHub + README. DONE: `app/web.py` rebranded as **Diet Check** —
illustrated food SVG background (`app/assets/bg.svg`, baked-in uniform
scrim, embedded as data URI), frosted content card, sidebar profiles,
fresh green/teal palette, Plus Jakarta Sans, colour-coded verdict
cards; `.streamlit/config.toml` theme added. Presentation only — the
demo (`app.main --demo`, exit 0) and live Playwright passes (menu +
photo modes, 1280px + 390px) prove the pipeline is untouched. A CSS
icon-font bug (Material ligatures rendering as text) was caught in QA
and fixed. Pushed in commit `8c5e1908` (read-back verified); README
gained a "Live demo" section + `docs/ui-preview.png`; repo homepage
set to **https://diet-check.streamlit.app**. Wadi is running the
Streamlit Cloud deploy himself under that subdomain; pushes to main
auto-redeploy. Details:
`brain/changes/sessions/2026-12-09-07-frontend-upgrade-and-live-link.md`.

## Multipage restructure — 9 Dec 2026 (session 08)
Wadi's order: a landing page, the rest as separate pages, header +
footer, and drag-and-drop for photos. DONE: the Streamlit UI is now a
four-page site — `app/web.py` is a thin `st.navigation` entry (path
unchanged, Cloud deploy unaffected); shared chrome in `app/chrome.py`
(header with nav pills + footer on every page, styles, profile
sidebar, results renderer); pages in `app/pages/`: Home (landing:
hero, CTA, building blocks, 4-step strip, demo profiles), Check a
Dish (photo flow with a large styled drag-and-drop dropzone,
jpg/jpeg/png/webp), Menu Browser (menu flow), How It Works
(architecture figure, verified model/engine facts, 25 rules in 6
groups, limitations). Behaviour identical: Playwright click-through
(landing CTA → check page; menu verdict caesar_salad/ali = AVOID with
trace) and `app.main --demo` exit 0. README layout updated;
`docs/ui-preview.png` is now the landing page. Details:
`brain/changes/sessions/2026-12-09-08-multipage-restructure.md`.

## Update — 2026-12-09 (session 09): flowing background, no fixed boxes

Wadi's correction: "background ke uper ye again white fix boxes na
hon na." DONE: the frosted content card and every bordered section
container are removed — content now flows directly on the SVG
background (whose uniform scrim became a soft radial lightening,
strongest behind the content column). Verdict alerts are soft
tinted bands without shadow; expanders are open sections under a
divider line; the sidebar is a translucent wash; header/footer
blend into the background. The dashed dropzone outline stays (input
affordance). Behaviour verified identical: Playwright screenshots
(1280px + 390px) inspected box-free and legible, live menu verdict
caesar_salad/ali = AVOID, `app.main --demo` exit 0.
`docs/ui-preview.png` refreshed. Details:
`brain/changes/sessions/2026-12-09-09-flowing-background-no-boxes.md`.
