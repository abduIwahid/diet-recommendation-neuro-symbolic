# Session 10 — 2026-12-22: full-stack rebuild (Next.js + FastAPI)

Wadi's order: "krr waly project ki website ka frontend or improve kro,
full start se again bnao, full stack website, Tailwind CSS, frameworks
etc use kro, CSS components." Streamlit app kept untouched as legacy
fallback; engine/kb/rules logic and facts unchanged.

## What was built

- `backend/` — FastAPI over the existing `app/pipeline.py`:
  GET /health, /dishes (33), /profiles, /rules (25), /stats;
  POST /analyse/dish, /analyse/predictions, /analyse/image
  (PyTorch server path, clear 501 without torch). Custom profiles use
  the `app/chrome.py` `_custom_profile` fact pattern. CORS open.
  `backend/generate_fallback.py` regenerates `web/lib/fallback.json`
  from the real KB for labelled cached browsing when the API is down;
  verdicts always require the live engine.
- `web/` — Next.js 16 App Router + TypeScript + Tailwind CSS v4,
  shadcn-style UI components authored in `web/components/ui/`
  (button, badge, card, input, select, slider, tabs, progress,
  skeleton; clsx + tailwind-merge), lucide-react, Motion, Three.js
  hero canvas (reduced-motion + offscreen pause), Plus Jakarta Sans.
  Warm cream / deep pine green / terracotta, flowing layout, fluid
  clamp type, 320–1920 no-overflow verified.
- Browser photo recognition: int8 ONNX (11 MB) via onnxruntime-web
  WASM (`onnxruntime-web/wasm` entry — the default bundle requests the
  jsep/WebGPU runtime files; do not switch back), exact
  `models/predict.py` preprocessing, top-3 posted to
  /analyse/predictions, R-15 uncertain state below 0.60. Sample photos
  in `web/public/samples/`, ORT runtime in `web/public/ort/`.
- README gained the full-stack section + run instructions; Streamlit
  marked legacy. Previews in `docs/web-preview-desktop.png` and
  `docs/web-preview-mobile.png`.

## Evidence

- `npm run build` passes (Next 16.5.3, TypeScript clean).
- API exercised with real payloads: ali+pizza avoid, sara+pad_thai
  avoid with high_sodium_hypertension caution + CONFLICT trace,
  bilal+pizza uncertain, custom vegan profile recommended,
  predictions below/above 0.60, unknown dish 404, bad user 422,
  image endpoint pizza 0.995.
- Playwright against production build + live API: API-live badge,
  Sara/Pad Thai AVOID verdict + trace CONFLICT visible, browser ONNX
  pizza sample recognised 99% and verdict derived, overflow 0px at
  320/390/768/1024/1440/1920, no console/page errors.
- Not pushed, not deployed — coordinator handles that after review.
