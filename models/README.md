# Models — dish classifier (DL half)

## What this is

A Food-101 dish classifier over the 25 classes that the knowledge base
reasons about (the label atoms in `labels.json` are shared with the KB).
Transfer learning: torchvision **ResNet-18** with ImageNet-1K pretrained
weights, **backbone fully frozen**, only a new classifier head trained
(`Dropout(0.2) + Linear(512, 25)`).

## Results (real, measured on the held-out test split)

| Metric | Value |
|---|---|
| **Test accuracy (top-1)** | **0.7700** on 2,500 test images (100/class × 25) |
| Validation accuracy (top-1) | 0.7240 on 1,250 images |
| Best 5 classes | french_fries 0.93, pizza 0.92, fried_rice 0.92, pho 0.91, pad_thai 0.91 |
| Worst 5 classes | tacos 0.52, chicken_curry 0.55, ramen 0.60, grilled_salmon 0.61, nachos 0.62 |

Full per-class accuracy is in `metrics.json`. Test accuracy exceeding
validation accuracy is expected here: the test split is Food-101's manually
reviewed clean split, while our validation set was carved from the noisy
training split (Food-101 training images are deliberately uncleaned).

## Training configuration

- Architecture: ResNet-18 (`IMAGENET1K_V1` weights), backbone frozen —
  **no backbone layer was fine-tuned, including layer4**; this is a
  frozen-backbone (linear-probe style) result and is reported as such.
- Because the backbone is frozen, it is a fixed feature extractor: features
  (512-d avgpool output) were extracted once per image and cached
  (`checkpoints/features.pt`), and the head was trained on the cached
  features. With no augmentation this is the same model and optimisation
  problem as an end-to-end frozen-backbone loop; it avoids recomputing
  identical features every epoch on CPU. The saved checkpoint is a full
  end-to-end ResNet-18 state dict, and `predict.py` runs the real network
  on raw images.
- Head training: Adam, lr 1e-3, weight decay 1e-4, cosine schedule,
  batch 32, cross-entropy, max 60 epochs with early stopping on validation
  accuracy (stopped at epoch 24; best-val weights kept). Seed 42.
- Inputs: 224×224 (resize 256 → center-crop), ImageNet normalisation.
  Augmentation: **none** (stated plainly — adding augmentation would
  require end-to-end training and was out of CPU budget).
- Data: 7,500 train / 1,250 val / 2,500 test images (see `../data/README.md`).
- Wall time: ~14 min total (feature extraction ~13 min on this 4-CPU box).

## Files

- `dataset.py` — builds the subset from the parquet shards; dataloaders.
- `train.py` — feature extraction + head training; writes checkpoint + metrics.
- `predict.py` — the only integration surface:
  `predict(image_path) -> list[(label, confidence)]` (top-3, softmax,
  CPU, checkpoint loaded lazily once). Missing image or checkpoint raises
  a clear `FileNotFoundError`.
- `labels.json` — the 25 class names in model output order.
- `metrics.json` — measured metrics and full training configuration.
- `checkpoints/dish_cnn.pt` — best-val checkpoint (state dict + class list
  + architecture name + config in the saved dict).
- `train.log` — the actual training run log.

## Demo verification

`predict.py` was run end-to-end on all 12 images in `../demo_data/`
(test-split images named by true class). 8 of 12 top-1 predictions were
correct, consistent with the 77% test accuracy — e.g. pizza 0.9945,
pho 0.9694, ramen 0.9065, chocolate_cake 0.9941 correct; caesar_salad,
grilled_salmon, ice_cream and tacos misclassified (their per-class test
accuracies are among the lowest, see `metrics.json`).

## Reproduce

```bash
.venv/bin/python -m models.dataset   # rebuild subset from data/hf_parquet/
.venv/bin/python -m models.train     # train head, write checkpoint + metrics
.venv/bin/python -m models.predict demo_data/pizza_01.jpg
```
