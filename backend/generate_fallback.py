"""Generate web/lib/fallback.json from the real KB (dishes, profiles, rules,
stats) so menu browsing still works when the API is unreachable. Verdicts
are never generated here; they always come from the live rule engine.

Run from the repository root:  python3 backend/generate_fallback.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Import the payload builders without starting the server. FastAPI is only
# needed for the app object; stub it if the backend deps are not installed.
try:
    from backend.main import (ALLERGIES, CONDITIONS, DIETS, GOALS,
                              dishes_payload, profiles_payload,
                              rules_payload, stats_payload)
except ModuleNotFoundError:  # pragma: no cover - fallback for bare python
    import types

    for name in ("fastapi", "fastapi.middleware.cors", "pydantic"):
        sys.modules.setdefault(name, types.ModuleType(name))
    raise SystemExit(
        "Install backend deps first: pip install -r backend/requirements-backend.txt")

payload = {
    "generated_from": "kb/facts.py + kb/rules.py via backend payload builders",
    "dishes": dishes_payload(),
    "demo_users": profiles_payload(),
    "options": {"diets": DIETS, "goals": GOALS,
                "conditions": CONDITIONS, "allergies": ALLERGIES},
    "rules": rules_payload(),
    "stats": stats_payload(),
}
out = ROOT / "web" / "lib" / "fallback.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(payload, indent=2) + "\n")
print(f"wrote {out} dishes={len(payload['dishes'])} rules={len(payload['rules'])}")
