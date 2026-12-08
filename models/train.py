"""Train the dish classifier: transfer learning with a frozen ResNet-18.

Approach (honest, CPU-feasible): the ImageNet-pretrained ResNet-18 backbone
is frozen. Because a frozen backbone is a fixed feature extractor, we run it
once over every split and cache the 512-d avgpool features; the classifier
head (Dropout + Linear 512->25) is then trained on the cached features with
batch size 32, seed 42, 224px inputs. This is mathematically the same model
and the same frozen-backbone training as an end-to-end loop (no augmentation
is used, which is stated plainly in models/README.md); it simply avoids
recomputing identical frozen features every epoch on a small CPU box.

The saved checkpoint is a full end-to-end ResNet-18 state dict (backbone +
trained head), so models/predict.py runs the real network on raw images.

Outputs:
  models/checkpoints/dish_cnn.pt   best-val checkpoint
  models/metrics.json              real measured test metrics
  models/labels.json               class names in model output order
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from torchvision import models

from models.dataset import CLASSES, get_dataloader

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CKPT_PATH = PROJECT_ROOT / "models" / "checkpoints" / "dish_cnn.pt"
METRICS_PATH = PROJECT_ROOT / "models" / "metrics.json"
LABELS_PATH = PROJECT_ROOT / "models" / "labels.json"
FEATURES_PATH = PROJECT_ROOT / "models" / "checkpoints" / "features.pt"

SEED = 42
BATCH_SIZE = 32
HEAD_EPOCHS = 60
HEAD_LR = 1e-3
WEIGHT_DECAY = 1e-4
PATIENCE = 12


def build_model(num_classes: int = 25) -> nn.Module:
    weights = models.ResNet18_Weights.IMAGENET1K_V1
    net = models.resnet18(weights=weights)
    in_features = net.fc.in_features
    net.fc = nn.Sequential(nn.Dropout(p=0.2), nn.Linear(in_features, num_classes))
    for name, p in net.named_parameters():
        p.requires_grad = name.startswith("fc.")
    return net


@torch.no_grad()
def extract_features(net: nn.Module, loader: DataLoader) -> tuple[torch.Tensor, torch.Tensor]:
    """Run the frozen backbone (all layers before fc) once per image."""
    backbone = nn.Sequential(*list(net.children())[:-1])  # conv..avgpool
    backbone.eval()
    feats, labels = [], []
    for x, y in loader:
        f = backbone(x).flatten(1)
        feats.append(f)
        labels.append(y)
    return torch.cat(feats), torch.cat(labels)


def evaluate_head(head: nn.Module, feats: torch.Tensor, labels: torch.Tensor) -> tuple[float, torch.Tensor]:
    head.eval()
    with torch.no_grad():
        preds = head(feats).argmax(1)
    acc = (preds == labels).float().mean().item()
    per_class = torch.zeros(len(CLASSES))
    for i, c in enumerate(CLASSES):
        mask = labels == i
        per_class[i] = (preds[mask] == labels[mask]).float().mean().item()
    return acc, per_class


def main() -> None:
    torch.manual_seed(SEED)
    torch.set_num_threads(4)
    t0 = time.time()

    net = build_model(len(CLASSES))
    head = net.fc

    # ---- feature extraction (cached; backbone is frozen) ----
    if FEATURES_PATH.exists():
        cache = torch.load(FEATURES_PATH)
        print("Loaded cached features.", flush=True)
    else:
        cache = {}
        for split in ("train", "val", "test"):
            loader = get_dataloader(split, batch_size=64, num_workers=2)
            f, y = extract_features(net, loader)
            cache[split] = (f, y)
            print(f"features[{split}]: {tuple(f.shape)} "
                  f"({time.time() - t0:.0f}s)", flush=True)
        FEATURES_PATH.parent.mkdir(parents=True, exist_ok=True)
        torch.save(cache, FEATURES_PATH)

    x_train, y_train = cache["train"]
    x_val, y_val = cache["val"]
    x_test, y_test = cache["test"]

    # ---- train the head on cached features ----
    train_ds = TensorDataset(x_train, y_train)
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True,
                              generator=torch.Generator().manual_seed(SEED))
    opt = torch.optim.Adam(head.parameters(), lr=HEAD_LR, weight_decay=WEIGHT_DECAY)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=HEAD_EPOCHS)
    loss_fn = nn.CrossEntropyLoss()

    best_val, best_state, bad_epochs = -1.0, None, 0
    for epoch in range(1, HEAD_EPOCHS + 1):
        head.train()
        for xb, yb in train_loader:
            opt.zero_grad()
            loss = loss_fn(head(xb), yb)
            loss.backward()
            opt.step()
        sched.step()
        val_acc, _ = evaluate_head(head, x_val, y_val)
        if val_acc > best_val:
            best_val, bad_epochs = val_acc, 0
            best_state = {k: v.clone() for k, v in head.state_dict().items()}
        else:
            bad_epochs += 1
        if epoch % 5 == 0 or epoch == 1:
            print(f"epoch {epoch:3d}  val_acc={val_acc:.4f}  best={best_val:.4f}",
                  flush=True)
        if bad_epochs >= PATIENCE:
            print(f"early stop at epoch {epoch}", flush=True)
            break

    assert best_state is not None
    head.load_state_dict(best_state)

    # ---- final evaluation on the test split ----
    test_acc, per_class = evaluate_head(head, x_test, y_test)
    val_acc, _ = evaluate_head(head, x_val, y_val)
    print(f"FINAL val_acc={val_acc:.4f} test_acc={test_acc:.4f}", flush=True)

    # ---- save checkpoint (full end-to-end model) ----
    CKPT_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "state_dict": net.state_dict(),
        "classes": CLASSES,
        "arch": "resnet18",
        "pretrained_weights": "IMAGENET1K_V1",
        "backbone_frozen": True,
        "seed": SEED,
        "val_accuracy": val_acc,
        "test_accuracy": test_acc,
    }, CKPT_PATH)
    LABELS_PATH.write_text(json.dumps(CLASSES, indent=2) + "\n")

    per_class_dict = {c: round(float(per_class[i]), 4)
                      for i, c in enumerate(CLASSES)}
    ranked = sorted(per_class_dict.items(), key=lambda kv: kv[1])
    metrics = {
        "test_accuracy_top1": round(test_acc, 4),
        "val_accuracy_top1": round(val_acc, 4),
        "n_test_images": int(len(y_test)),
        "n_train_images": int(len(y_train)),
        "n_val_images": int(len(y_val)),
        "num_classes": len(CLASSES),
        "per_class_accuracy": per_class_dict,
        "best_5_classes": [c for c, _ in ranked[-5:]][::-1],
        "worst_5_classes": [c for c, _ in ranked[:5]],
        "training": {
            "arch": "resnet18",
            "pretrained_weights": "IMAGENET1K_V1",
            "backbone_frozen": True,
            "head": "Dropout(0.2) + Linear(512, 25)",
            "epochs_head": HEAD_EPOCHS,
            "optimizer": "Adam",
            "lr": HEAD_LR,
            "weight_decay": WEIGHT_DECAY,
            "batch_size": BATCH_SIZE,
            "input_size": 224,
            "seed": SEED,
            "augmentation": "none (frozen-backbone features cached once; "
                            "resize + center-crop only)",
            "wall_time_seconds": round(time.time() - t0, 1),
        },
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2), flush=True)
    print(f"Done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
