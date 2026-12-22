"""Diet Check API: FastAPI wrapper over the existing neuro-symbolic pipeline.

The symbolic layer (engine/, kb/) and app/pipeline.py are used exactly as
built for the KRR project. This module only translates HTTP <-> pipeline
calls and reads KB facts for menu/profile/rule listings. No rule, fact or
engine logic lives here.

Run from the repository root:
    uvicorn backend.main:app --reload --port 8000
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import pipeline  # noqa: E402
from engine.terms import C  # noqa: E402
from kb.facts import build_factbase  # noqa: E402
from kb.rules import RULES  # noqa: E402

app = FastAPI(
    title="Diet Check API",
    description="Neuro-symbolic diet recommendation: CNN predictions become "
                "symbolic facts, reasoned over by a 597-fact KB and 25 rules.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

NUTRITION_FIELDS = {
    "calories": "calories_kcal",
    "protein_g": "protein_g",
    "carbs_g": "carbs_g",
    "fat_g": "fat_g",
    "sugar_g": "sugar_g",
    "sodium_mg": "sodium_mg",
    "fibre_g": "fibre_g",
}
DIETS = ["vegetarian", "vegan", "gluten_free", "nut_free", "low_calorie", "diabetic"]
GOALS = ["weight_loss", "muscle_gain", "maintenance"]
CONDITIONS = ["none", "diabetes", "hypertension", "obesity", "heart_disease"]
ALLERGIES = ["none", "nut", "dairy", "egg", "gluten_grain", "seafood"]


# ----------------------------------------------------------------------
# KB read helpers (listings only; reasoning stays in the pipeline)
# ----------------------------------------------------------------------
def _facts_by_functor() -> dict[str, list[tuple]]:
    out: dict[str, list[tuple]] = {}
    for fact in build_factbase():
        out.setdefault(fact.term.functor, []).append(tuple(fact.term.args))
    return out


def dishes_payload() -> list[dict[str, Any]]:
    facts = _facts_by_functor()
    dishes: dict[str, dict[str, Any]] = {}
    for name, cuisine, course in facts.get("dish", []):
        dishes[name] = {
            "id": name,
            "name": name.replace("_", " ").title(),
            "cuisine": cuisine,
            "course": course,
            "ingredients": [],
            "nutrition": {},
            "spicy_level": None,
        }
    for dish, ingredient in facts.get("contains", []):
        if dish in dishes:
            dishes[dish]["ingredients"].append(ingredient)
    for functor, key in NUTRITION_FIELDS.items():
        for dish, value in facts.get(functor, []):
            if dish in dishes:
                dishes[dish]["nutrition"][key] = value
    for dish, level in facts.get("spicy_level", []):
        if dish in dishes:
            dishes[dish]["spicy_level"] = level
    for dish in dishes.values():
        dish["ingredients"].sort()
    return [dishes[k] for k in sorted(dishes)]


def profiles_payload() -> list[dict[str, Any]]:
    facts = _facts_by_functor()
    profiles = []
    for user in pipeline.DEMO_USERS:
        def one(functor: str):
            rows = [a for a in facts.get(functor, []) if a[0] == user]
            return rows[0][1] if rows else None

        profiles.append({
            "id": user,
            "name": user.title(),
            "diet": one("user_diet"),
            "goal": one("user_goal"),
            "conditions": [a[1] for a in facts.get("user_condition", []) if a[0] == user],
            "allergy": one("user_allergy") or "none",
            "bmi": one("user_bmi"),
            "age": one("user_age"),
            "dislikes": one("user_dislikes"),
        })
    return profiles


def rules_payload() -> list[dict[str, Any]]:
    return [
        {"id": rule.id, "name": rule.name, "description": rule.comment,
         "clauses": len(rule.clauses)}
        for rule in RULES
    ]


def stats_payload() -> dict[str, Any]:
    facts = _facts_by_functor()
    return {
        "facts": sum(len(v) for v in facts.values()),
        "rules": len(RULES),
        "dishes": len(facts.get("dish", [])),
        "cnn_classes": 25,
        "cnn_accuracy": 0.77,
        "tests_passing": 55,
        "confidence_threshold": 0.60,
    }


# ----------------------------------------------------------------------
# Request models
# ----------------------------------------------------------------------
class CustomProfile(BaseModel):
    diet: str
    goal: str
    conditions: list[str] = Field(default_factory=lambda: ["none"])
    allergy: str = "none"
    bmi: float = Field(default=24.0, ge=10.0, le=60.0)


class DishRequest(BaseModel):
    dish: str
    demo_user: Optional[str] = None
    custom_profile: Optional[CustomProfile] = None
    profile: Optional[CustomProfile] = None  # alias accepted for convenience


class PredictionsRequest(BaseModel):
    # [["pizza", 0.92], ...] or [{"label": "pizza", "confidence": 0.92}, ...]
    predictions: list[Any]
    demo_user: Optional[str] = None
    custom_profile: Optional[CustomProfile] = None
    profile: Optional[CustomProfile] = None


def _resolve_profile(demo_user: Optional[str],
                     custom: Optional[CustomProfile]) -> tuple[str, Optional[list]]:
    """Return (user_id, extra_facts) using the app/chrome.py fact pattern."""
    if demo_user:
        if demo_user not in pipeline.DEMO_USERS:
            raise HTTPException(
                status_code=422,
                detail=f"Unknown demo_user {demo_user!r}. "
                       f"Use one of {list(pipeline.DEMO_USERS)} or a custom_profile.")
        return demo_user, None
    if custom is None:
        raise HTTPException(
            status_code=422,
            detail="Provide either demo_user or custom_profile.")
    if custom.diet not in DIETS:
        raise HTTPException(status_code=422,
                            detail=f"diet must be one of {DIETS}")
    if custom.goal not in GOALS:
        raise HTTPException(status_code=422,
                            detail=f"goal must be one of {GOALS}")
    if custom.allergy not in ALLERGIES:
        raise HTTPException(status_code=422,
                            detail=f"allergy must be one of {ALLERGIES}")
    bad = [c for c in custom.conditions if c not in CONDITIONS]
    if bad:
        raise HTTPException(status_code=422,
                            detail=f"conditions must be chosen from {CONDITIONS}")
    user = "custom_user"
    facts = [C("user_diet", user, custom.diet),
             C("user_goal", user, custom.goal),
             C("user_bmi", user, float(custom.bmi))]
    chosen = [c for c in custom.conditions if c != "none"] or ["none"]
    for condition in chosen:
        facts.append(C("user_condition", user, condition))
    if custom.allergy != "none":
        facts.append(C("user_allergy", user, custom.allergy))
    return user, facts


def _enrich(package: dict[str, Any]) -> dict[str, Any]:
    """Attach the checked dish's menu record; normalise tuples for JSON."""
    package = dict(package)
    package["predictions"] = [
        {"label": label, "confidence": conf}
        for label, conf in package.get("predictions") or []
    ]
    dish_id = package.get("dish")
    if dish_id:
        match = next((d for d in dishes_payload() if d["id"] == dish_id), None)
        package["dish_detail"] = match
    else:
        package["dish_detail"] = None
    # The UI verdict vocabulary: recommended / avoid / uncertain (no verdict).
    package["verdict_label"] = package.get("verdict") or "uncertain"
    return package


# ----------------------------------------------------------------------
# Endpoints
# ----------------------------------------------------------------------
@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "service": "diet-check-api", **stats_payload()}


@app.get("/dishes")
def dishes() -> dict[str, Any]:
    items = dishes_payload()
    return {"count": len(items), "dishes": items}


@app.get("/profiles")
def profiles() -> dict[str, Any]:
    return {
        "demo_users": profiles_payload(),
        "options": {"diets": DIETS, "goals": GOALS,
                    "conditions": CONDITIONS, "allergies": ALLERGIES},
    }


@app.get("/rules")
def rules() -> dict[str, Any]:
    items = rules_payload()
    return {"count": len(items), "rules": items}


@app.get("/stats")
def stats() -> dict[str, Any]:
    return stats_payload()


@app.post("/analyse/dish")
def analyse_dish(request: DishRequest) -> dict[str, Any]:
    user, user_facts = _resolve_profile(
        request.demo_user, request.custom_profile or request.profile)
    try:
        package = pipeline.analyse_dish(user, request.dish, user_facts=user_facts)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _enrich(package)


@app.post("/analyse/predictions")
def analyse_predictions(request: PredictionsRequest) -> dict[str, Any]:
    user, user_facts = _resolve_profile(
        request.demo_user, request.custom_profile or request.profile)
    predictions: list[tuple[str, float]] = []
    for item in request.predictions:
        try:
            if isinstance(item, dict):
                label = item["label"]
                conf = item.get("confidence", item.get("conf"))
            else:
                label, conf = item[0], item[1]
            conf = float(conf)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail="predictions must be [[label, confidence], ...] "
                       "or [{label, confidence}, ...]") from exc
        if not 0.0 <= conf <= 1.0:
            raise HTTPException(
                status_code=422,
                detail=f"confidence for {label!r} must be between 0 and 1")
        predictions.append((str(label), conf))
    if not predictions:
        raise HTTPException(status_code=422, detail="predictions must not be empty")
    predictions.sort(key=lambda p: p[1], reverse=True)
    package = pipeline.analyse_predictions(
        predictions, user, image_id="web_upload", user_facts=user_facts)
    return _enrich(package)


@app.post("/analyse/image")
async def analyse_image(
    file: UploadFile = File(...),
    demo_user: Optional[str] = Form(default=None),
    custom_profile: Optional[str] = Form(default=None),
) -> dict[str, Any]:
    """Server-side photo path (PyTorch). The web UI normally recognises the
    photo in the browser with ONNX and posts to /analyse/predictions."""
    custom = None
    if custom_profile:
        try:
            custom = CustomProfile(**json.loads(custom_profile))
        except (ValueError, TypeError) as exc:
            raise HTTPException(
                status_code=422,
                detail="custom_profile form field must be a JSON object") from exc
    user, user_facts = _resolve_profile(demo_user, custom)
    suffix = Path(file.filename or "upload.jpg").suffix or ".jpg"
    data = await file.read()
    if not data:
        raise HTTPException(status_code=422, detail="Uploaded file is empty")
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    try:
        package = pipeline.analyse_image(tmp_path, user, user_facts=user_facts)
    except ImportError as exc:
        raise HTTPException(
            status_code=501,
            detail="Server-side image recognition needs PyTorch, which is not "
                   "installed in this environment. Use the browser ONNX path "
                   "(POST /analyse/predictions) instead. "
                   f"({exc})") from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    finally:
        tmp_path.unlink(missing_ok=True)
    return _enrich(package)
