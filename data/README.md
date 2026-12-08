# Data — Food-101 subset

## Source

Food-101 (Bossard, Guillaumin & Van Gool, "Food-101 — Mining Discriminative
Components with Random Forests", ECCV 2014): 101 food categories, 101,000
images. Official dataset page:
https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/

The original tarball URL
(`https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/food-101.tar.gz`)
returned **404 Not Found** on 2026-12-08, so the data was fetched from the
official ETH Zurich mirror of the same dataset on Hugging Face
(`ethz/food101`, parquet shards, kept in `data/hf_parquet/`). The mirror's
`train` split is the official Food-101 training split (750 images/class) and
its `validation` split is the official Food-101 test split (250 manually
reviewed images/class) — the same split semantics as `meta/train.txt` /
`meta/test.txt` in the tarball.

## Licence note

Food-101 images were collected from the web and are distributed by ETH
Zurich for research use; see the dataset page above for terms. This project
uses the data for a university course project only and redistributes
  nothing beyond the 12 sample test images kept in demo_data/ for the demo; it redistributes
nothing — the subset is generated locally by `models/dataset.py`.

## Subset (built by `models/dataset.py`, seed 42)

25 classes (exact Food-101 folder names, shared as atoms with the KB):
caesar_salad, chicken_curry, chicken_wings, chocolate_cake, club_sandwich,
dumplings, french_fries, fried_rice, greek_salad, grilled_salmon,
hamburger, hot_dog, ice_cream, lasagna, nachos, pad_thai, pancakes, pho,
pizza, ramen, spaghetti_bolognese, spring_rolls, steak, sushi, tacos.

Per class: **300 train + 50 validation** (disjoint, carved from the official
train split) + **100 test** (from the official test split).
Total: 11,250 images in `data/food101_subset/{train,val,test}/<class>/`.
Exact counts are recorded in `data/food101_subset/subset_counts.json`.

Rebuild: `.venv/bin/python -m models.dataset`
