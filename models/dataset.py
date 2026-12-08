"""Dataset construction and loading for the Food-101 25-class subset.

The DL label space is aligned with the knowledge-base vocabulary: the 25
class names below are exact Food-101 folder names and are shared, as atoms,
with the KB side of the project.

Source data
-----------
Food-101 (Bossard et al., ECCV 2014), downloaded from the official ETH
Zurich mirror of the dataset on Hugging Face (``ethz/food101``) because the
original tarball URL (data.vision.ee.ethz.ch/.../food-101.tar.gz) returned
404 at build time (2026-12-08). The mirror carries the same images and the
same official splits: its ``train`` split is the Food-101 training split
(750 images/class) and its ``validation`` split is the Food-101 test split
(250 manually reviewed images/class).

Licence: the Food-101 images were collected from the web and are distributed
by ETH Zurich for research purposes; see the dataset page
https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/ and the paper
(Bossard, Guillaumin & Van Gool, ECCV 2014). We redistribute nothing; the
subset is built locally from the downloaded parquet shards.

Subset plan (deterministic, seed 42)
------------------------------------
Per class: 300 train + 50 validation (both carved from the official train
split, disjoint) + 100 test (from the official test split).
Layout: ``data/food101_subset/{train,val,test}/<class>/*.jpg``

Run ``python -m models.dataset`` (or execute this file) to rebuild the
subset from ``data/hf_parquet/*.parquet``.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARQUET_DIR = PROJECT_ROOT / "data" / "hf_parquet"
SUBSET_DIR = PROJECT_ROOT / "data" / "food101_subset"
LABELS_PATH = PROJECT_ROOT / "models" / "labels.json"

SEED = 42

# The 25 classes, in model output order (alphabetical, matching the
# canonical Food-101 classes.txt ordering restricted to this subset).
CLASSES: list[str] = [
    "caesar_salad",
    "chicken_curry",
    "chicken_wings",
    "chocolate_cake",
    "club_sandwich",
    "dumplings",
    "french_fries",
    "fried_rice",
    "greek_salad",
    "grilled_salmon",
    "hamburger",
    "hot_dog",
    "ice_cream",
    "lasagna",
    "nachos",
    "pad_thai",
    "pancakes",
    "pho",
    "pizza",
    "ramen",
    "spaghetti_bolognese",
    "spring_rolls",
    "steak",
    "sushi",
    "tacos",
]

# Canonical Food-101 label order (classes.txt, alphabetical) — the integer
# labels in the ETH parquet shards index into this list.
FOOD101_ALL_CLASSES: list[str] = [
    "apple_pie", "baby_back_ribs", "baklava", "beef_carpaccio",
    "beef_tartare", "beet_salad", "beignets", "bibimbap", "bread_pudding",
    "breakfast_burrito", "bruschetta", "caesar_salad", "cannoli",
    "caprese_salad", "carrot_cake", "ceviche", "cheesecake", "cheese_plate",
    "chicken_curry", "chicken_quesadilla", "chicken_wings",
    "chocolate_cake", "chocolate_mousse", "churros", "clam_chowder",
    "club_sandwich", "crab_cakes", "creme_brulee", "croque_madame",
    "cup_cakes", "deviled_eggs", "donuts", "dumplings", "edamame",
    "eggs_benedict", "escargots", "falafel", "filet_mignon", "fish_and_chips",
    "foie_gras", "french_fries", "french_onion_soup", "french_toast",
    "fried_calamari", "fried_rice", "frozen_yogurt", "garlic_bread",
    "gnocchi", "greek_salad", "grilled_cheese_sandwich", "grilled_salmon",
    "guacamole", "gyoza", "hamburger", "hot_and_sour_soup", "hot_dog",
    "huevos_rancheros", "hummus", "ice_cream", "lasagna",
    "lobster_bisque", "lobster_roll_sandwich", "macaroni_and_cheese",
    "macarons", "miso_soup", "mussels", "nachos", "omelette", "onion_rings",
    "oysters", "pad_thai", "paella", "pancakes", "panna_cotta", "peking_duck",
    "pho", "pizza", "pork_chop", "poutine", "prime_rib", "pulled_pork_sandwich",
    "ramen", "ravioli", "red_velvet_cake", "risotto", "samosa", "sashimi",
    "scallops", "seaweed_salad", "shrimp_and_grits", "spaghetti_bolognese",
    "spaghetti_carbonara", "spring_rolls", "steak", "strawberry_shortcake",
    "sushi", "tacos", "takoyaki", "tiramisu", "tuna_tartare", "waffles",
]

N_TRAIN, N_VAL, N_TEST = 300, 50, 100


def build_subset() -> dict[str, int]:
    """Extract the 25-class subset from the parquet shards. Idempotent-ish:
    rebuilds the subset directory contents for the selected classes."""
    import pyarrow.parquet as pq

    # Prefer the label names embedded in the parquet metadata (authoritative);
    # fall back to the embedded canonical list.
    all_classes = FOOD101_ALL_CLASSES
    probe = next(PARQUET_DIR.glob("train-*.parquet"), None)
    if probe is not None:
        meta = pq.ParquetFile(probe).schema_arrow.metadata or {}
        if b"huggingface" in meta:
            info = json.loads(meta[b"huggingface"])
            names = info["info"]["features"]["label"]["names"]
            if len(names) == 101:
                all_classes = names
    assert all_classes == FOOD101_ALL_CLASSES, "label order mismatch"
    wanted = {all_classes.index(c): c for c in CLASSES}
    rng = random.Random(SEED)

    # Pass 1: index rows per (split, class) without decoding images.
    index: dict[tuple[str, int], list[tuple[Path, int]]] = {}
    shards = {"train": sorted(PARQUET_DIR.glob("train-*.parquet")),
              "test": sorted(PARQUET_DIR.glob("validation-*.parquet"))}
    if not shards["train"] or not shards["test"]:
        raise FileNotFoundError(
            f"Parquet shards not found in {PARQUET_DIR}. Download them first "
            "(see data/parquet_download.log / module docstring).")

    for split, files in shards.items():
        for shard in files:
            pf = pq.ParquetFile(shard)
            row_idx = 0
            for batch in pf.iter_batches(batch_size=1024, columns=["label"]):
                for lab in batch.column("label").to_pylist():
                    if lab in wanted:
                        index.setdefault((split, lab), []).append((shard, row_idx))
                    row_idx += 1

    # Choose rows deterministically.
    chosen: dict[tuple[str, str], list[tuple[Path, int]]] = {}
    for lab, cls in wanted.items():
        train_rows = index.get(("train", lab), [])
        test_rows = index.get(("test", lab), [])
        rng.shuffle(train_rows)
        rng.shuffle(test_rows)
        if len(train_rows) < N_TRAIN + N_VAL or len(test_rows) < N_TEST:
            raise RuntimeError(f"Not enough rows for {cls}: "
                               f"train={len(train_rows)} test={len(test_rows)}")
        chosen[("train", cls)] = train_rows[:N_TRAIN]
        chosen[("val", cls)] = train_rows[N_TRAIN:N_TRAIN + N_VAL]
        chosen[("test", cls)] = test_rows[:N_TEST]

    wanted_rows: dict[Path, set[int]] = {}
    for rows in chosen.values():
        for shard, r in rows:
            wanted_rows.setdefault(shard, set()).add(r)

    # Pass 2: decode only the chosen images and write them out.
    targets: dict[tuple[Path, int], Path] = {}
    counters: dict[tuple[str, str], int] = {}
    for (split, cls), rows in chosen.items():
        for shard, r in rows:
            n = counters.get((split, cls), 0)
            counters[(split, cls)] = n + 1
            out = SUBSET_DIR / split / cls / f"{cls}_{split}_{n:03d}.jpg"
            out.parent.mkdir(parents=True, exist_ok=True)
            targets[(shard, r)] = out

    for shard, rows_wanted in wanted_rows.items():
        pf = pq.ParquetFile(shard)
        row_idx = 0
        for batch in pf.iter_batches(batch_size=512, columns=["image", "label"]):
            images = batch.column("image").to_pylist()
            for img in images:
                if row_idx in rows_wanted:
                    targets[(shard, row_idx)].write_bytes(img["bytes"])
                row_idx += 1

    counts = {f"{split}/{cls}": counters.get((split, cls), 0)
              for split in ("train", "val", "test") for cls in CLASSES}
    (SUBSET_DIR / "subset_counts.json").write_text(json.dumps(counts, indent=2))
    return counts


IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def eval_transform() -> transforms.Compose:
    return transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


def train_transform() -> transforms.Compose:
    return transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


def get_dataset(split: str, train: bool = False) -> datasets.ImageFolder:
    tf = train_transform() if train else eval_transform()
    ds = datasets.ImageFolder(SUBSET_DIR / split, transform=tf)
    if ds.classes != CLASSES:
        raise RuntimeError(f"Folder classes {ds.classes} != CLASSES")
    return ds


def get_dataloader(split: str, batch_size: int = 32, train: bool = False,
                   num_workers: int = 2) -> DataLoader:
    ds = get_dataset(split, train=train)
    return DataLoader(ds, batch_size=batch_size, shuffle=train,
                      num_workers=num_workers)


if __name__ == "__main__":
    counts = build_subset()
    total = sum(counts.values())
    print(f"Subset built: {total} images")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
