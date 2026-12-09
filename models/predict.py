"""Inference wrapper — the ONLY module the engine side imports from models/.

Contract (brain/ARCHITECTURE.md):
    predict(image_path) -> list[(label, confidence)]

Returns the top-3 predictions as (label, softmax probability) tuples,
sorted by confidence descending. Runs on CPU. The checkpoint is loaded
once, lazily, at module level on first use.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CKPT_PATH = PROJECT_ROOT / "models" / "checkpoints" / "dish_cnn.pt"
# The 44.8 MB checkpoint is too large for the GitHub repo, so it is hosted
# on the Hugging Face Hub and downloaded on first use when missing locally.
HF_CKPT_URL = (
    "https://huggingface.co/abdu1wahid/diet-cnn-checkpoint"
    "/resolve/main/dish_cnn.pt"
)

_model: nn.Module | None = None
_classes: list[str] | None = None

_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def _ensure_checkpoint() -> None:
    """Download the checkpoint from Hugging Face if it is not on disk."""
    if CKPT_PATH.exists():
        return
    CKPT_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        urllib.request.urlretrieve(HF_CKPT_URL, CKPT_PATH)
    except Exception as exc:
        CKPT_PATH.unlink(missing_ok=True)
        raise FileNotFoundError(
            f"Model checkpoint not found at {CKPT_PATH} and downloading "
            f"it from {HF_CKPT_URL} failed ({exc}). "
            "Train it first with: python -m models.train") from exc


def _load() -> tuple[nn.Module, list[str]]:
    global _model, _classes
    if _model is not None and _classes is not None:
        return _model, _classes
    _ensure_checkpoint()
    if not CKPT_PATH.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found at {CKPT_PATH}. "
            "Train it first with: python -m models.train")
    ckpt = torch.load(CKPT_PATH, map_location="cpu", weights_only=False)
    classes: list[str] = ckpt["classes"]
    net = models.resnet18(weights=None)
    in_features = net.fc.in_features
    net.fc = nn.Sequential(nn.Dropout(p=0.2), nn.Linear(in_features, len(classes)))
    net.load_state_dict(ckpt["state_dict"])
    net.eval()
    _model, _classes = net, classes
    return net, classes


def predict(image_path: str | Path, top_k: int = 3) -> list[tuple[str, float]]:
    """Classify a dish image. Returns top-k [(label, confidence), ...]."""
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {path}")
    net, classes = _load()
    image = Image.open(path).convert("RGB")
    x = _transform(image).unsqueeze(0)
    with torch.no_grad():
        probs = torch.softmax(net(x), dim=1)[0]
    top = torch.topk(probs, k=min(top_k, len(classes)))
    return [(classes[i], float(p)) for p, i in zip(top.values, top.indices)]


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("usage: python -m models.predict <image_path>")
        raise SystemExit(2)
    for label, conf in predict(sys.argv[1]):
        print(f"{label}: {conf:.4f}")
