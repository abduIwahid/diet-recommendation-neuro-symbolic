# Paper reference — implemented paper (AIC372 semester project)

**Full reference:** Deng, X., & Tu, W. (2026). "Personalized Nutrition-Aware
Dietary Recommendation With Multimodal Large Language Models" (NutriRec).
*IEEE Access*, vol. 14, pp. 21791–21804, published 3 February 2026.
**DOI:** 10.1109/ACCESS.2026.3660702

**What we implement:** NutriRec's *problem* — personalized, nutrition-aware
dietary recommendation from food imagery + user profile — with a declared
extension: NutriRec's reasoning core is a multimodal LLM, which cannot
satisfy the course brief's requirement of a hand-built knowledge base,
20–25 logical rules and an inference engine. Our system therefore replaces
the LLM core with a CNN dish classifier (ResNet-18, Food-101 subset) whose
predictions become symbolic facts, plus a hand-built KB (597 facts),
25 rules and a hand-written unification/chaining engine. This mirrors the
declared-extension pattern used in this project's rice-disease proposal.
Full rationale: `proposal/DIET_PROPOSAL.md` §3 and §6.

**Status / evidence filing:**
- [x] NutriRec PDF filed in this folder (8 Dec 2026):
      `NutriRec_Deng_Tu_2026.pdf` — the genuine version of record from IEEE
      Xplore (article 11370882), 14 pages, 2,004,744 bytes, title/authors/DOI
      verified against the PDF's first page. Licence: CC BY 4.0 (gold OA,
      confirmed via Crossref + Semantic Scholar).
- [x] Impact factor for *IEEE Access*: **3.6 (2024)** — from the journal's
      official Reviewer Information document on ieeeaccess.ieee.org
      (https://ieeeaccess.ieee.org/wp-content/uploads/2025/09/Reviewer-Information.pdf,
      Bibliometrics box; verified 8 Dec 2026).
- [ ] Dr. M. Sharif's approval of paper + domain — recorded as UNKNOWN in
      the proposal; the project is being shown to him on **Friday
      11 Dec 2026**; the team must record his verdict after that class.
