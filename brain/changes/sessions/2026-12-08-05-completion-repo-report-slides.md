# Session 05 — 2026-12-08 — Completion round: paper PDF, report, slides, public repo

Wadi's order (18:26 PKT): "repo bnao or full project abhi complete kro" —
create the GitHub repo AND complete every remaining submission-side item.

- **NutriRec PDF OBTAINED (Scout):** the genuine version of record from
  IEEE Xplore (article 11370882, via the stamp endpoint after Crossref
  supplied the article number). `paper/NutriRec_Deng_Tu_2026.pdf` —
  14 pages, 2,004,744 bytes, MD5 ac1412bbc0acff9fca8cf3055262ae81;
  title/authors/DOI verified against the extracted first-page text.
  Licence CC BY 4.0 (gold OA). **IEEE Access IF = 3.6 (2024)**, verified
  from the journal's official Reviewer Information document
  (ieeeaccess.ieee.org) — now recorded in `paper/reference.md`.
- **Final report (Documenter):** `report/KRR_Diet_Recommendation_Project_Report.docx`
  + `.pdf` — **20 pages**, all 16 sections in the required order, 4 tables
  (architecture, per-class accuracy for all 25 classes from metrics.json,
  R-01…R-25, contributions), Q2 proof tree as a monospace block, all 9
  documented limitations. Generator kept at `report/generate_report.py`.
- **Slides (Presenter):** `slides/KRR_Diet_Recommendation_Presentation.pptx`
  — **13 slides**, 16:9, deep-teal accent, shapes-drawn architecture
  diagram, real Q2 proof tree, real demo cases (pizza/Bilal, pad_thai/Sara
  conflict, sushi uncertain). Verified by re-opening with python-pptx.
- **Repo (DevOps/Coordinator):** PUBLIC
  https://github.com/abduIwahid/diet-recommendation-neuro-symbolic
  created via `POST /user/repos` (JARVIS PAT). Root README rewritten
  (overview, declared extension, verified results table, run instructions,
  checkpoint note, limitations), MIT LICENSE with team names, .gitignore.
  **Push:** 99 files, 11.5 MB, one commit
  `3b42b20fc33467484a51b8709d0a8f3f877c578c` via the Git-Data-API script;
  independent read-back of the recursive git tree confirmed all key files
  with matching sizes and NO leaked paths (.venv, data images/parquet,
  checkpoints, __pycache__ all absent). Secret scan before push: clean.
  **Excluded by design:** `models/checkpoints/dish_cnn.pt` (44.8 MB) and
  `features.pt` (23.1 MB) — retrain via `models/train.py`; metrics in
  `models/metrics.json`. Food-101 data (5.3 GB) excluded; only
  `data/README.md` + `subset_counts.json` shipped.
- **Demo re-verified on the shipped state:** `.venv/bin/python -m app.main
  --demo` exit 0, Q1–Q7 all answer (run twice this session by the
  Coordinator: before and after the push).
- **Still open (unchanged, honestly):** Dr. Sharif's paper+domain approval
  is NOT yet confirmed — the showing is Friday 11 Dec 2026, 08:30, LT 8;
  the team must record his verdict afterwards. Report/slides/contribution
  ownership per TEAM.md stands.
