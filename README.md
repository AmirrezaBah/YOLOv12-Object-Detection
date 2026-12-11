# YOLOv12 for Household-Object Detection and External Generalization

**Amirreza Bahmani** · Université de Picardie Jules-Verne (UPJV), Amiens, France

An exploratory comparative study of YOLOv12 Nano, Small and Medium for nine household-object categories, conducted in the context of a broader visual-perception project for the Pepper humanoid robot.

[**Research report (PDF)**](report/research_report.pdf) · [Dataset documentation](dataset/README.md) · [Experiment notebooks](notebooks/) · [Results](results/) · [Reproduction guide](docs/reproduction.md)

## Research objectives

1. Evaluate the detection-performance and computational trade-offs of three YOLOv12 model scales.
2. Examine category-level generalization from an internal held-out test split to an independently sourced external test set.
3. Review literature on domain shift, transparent-object perception, and household food containers and serving objects to identify relevant directions for further investigation.

The scope is RGB object detection using axis-aligned bounding boxes. Physical deployment, camera integration and end-to-end testing on Pepper are outside this study.

## Dataset and protocol

| Collection | Images | Annotated instances |
|---|---:|---:|
| V3.0 training | 9,610 | 10,643 |
| V3.0 validation | 1,168 | 1,252 |
| V3.0 internal test | 1,168 | 1,279 |
| **V3.0 total** | **11,946** | **13,174** |
| Independent external test | 642 | 970 |

**Classes:** bottle, bowl, cup, fork, glass, knife, plate, scissors, spoon.

V3.0 combines eleven existing datasets, harmonized to a common class mapping. Selective sampling reduced the class imbalance ratio from approximately 5.21:1 to 1.89:1. Multilabel stratification and cross-partition perceptual-hash screening were used to reduce potential leakage. The external test set was assembled separately from Open Images and a beverage-container collection, then screened against V3.0. It was reserved for evaluation, not training or checkpoint selection.

All three COCO-pretrained variants were fine-tuned with the same configuration: 50 epochs, 640×640 input, batch size 8, seed 0, deterministic mode, automatic optimizer selection (AdamW), and a single Tesla T4 GPU per run. See the [report](report/research_report.pdf) and [original configuration files](results/) for details.

## Principal results

| Model | Internal mAP@0.5 | Internal mAP@0.5:0.95 | External mAP@0.5 | External mAP@0.5:0.95 |
|---|---:|---:|---:|---:|
| Nano | 95.53% | 87.72% | 41.15% | 30.03% |
| Small | 96.26% | 88.09% | 40.08% | 29.46% |
| Medium | 96.45% | 88.20% | 40.52% | 29.42% |

![Internal and external mAP comparison](results/comparative/model_comparison.png)

| Model | Parameters | GMACs | Checkpoint (MiB) | Training (min) | Mean forward pass (ms) |
|---|---:|---:|---:|---:|---:|
| Nano | 2.57 M | 3.24 | 5.24 | 215.87 | 24.16 |
| Small | 9.26 M | 10.77 | 18.04 | 362.11 | 23.79 |
| Medium | 20.15 M | 33.89 | 38.87 | 567.51 | 26.28 |

The inference benchmark is model-only FP16 on a T4, not end-to-end or Pepper latency. Training times include validation, checkpointing and backup callbacks. THOP operation estimates are reported as GMACs.

**Findings:** Increasing model scale yielded a modest internal improvement (0.48 percentage points from Nano to Medium), but did not improve external mAP under this protocol. All nine categories degraded externally, with plates showing the largest mean AP reduction (about 89 percentage points) and scissors the smallest (about 28). Nano offers a computationally economical baseline for subsequent experiments. The results are descriptive: one training run per scale was performed, and the external set does not isolate individual causal factors.

### Experiment records

| Model | Notebook with saved outputs | Original training history | Internal test | External test |
|---|---|---|---|---|
| Nano | [Notebook](notebooks/yolov12_nano.ipynb) | [CSV](results/nano/training_artifacts/results.csv) · [Curves](results/nano/training_artifacts/results.png) | [Metrics](results/nano/evaluation/internal_test/internal_test_metrics.json) · [Matrix](results/nano/evaluation/internal_test/confusion_matrix_normalized.png) | [Metrics](results/nano/evaluation/external_test/external_test_metrics.json) · [Matrix](results/nano/evaluation/external_test/confusion_matrix_normalized.png) |
| Small | [Notebook](notebooks/yolov12_small.ipynb) | [CSV](results/small/training_artifacts/results.csv) · [Curves](results/small/training_artifacts/results.png) | [Metrics](results/small/evaluation/internal_test/internal_test_metrics.json) · [Matrix](results/small/evaluation/internal_test/confusion_matrix_normalized.png) | [Metrics](results/small/evaluation/external_test/external_test_metrics.json) · [Matrix](results/small/evaluation/external_test/confusion_matrix_normalized.png) |
| Medium | [Notebook](notebooks/yolov12_medium.ipynb) | [CSV](results/medium/training_artifacts/results.csv) · [Curves](results/medium/training_artifacts/results.png) | [Metrics](results/medium/evaluation/internal_test/internal_test_metrics.json) · [Matrix](results/medium/evaluation/internal_test/confusion_matrix_normalized.png) | [Metrics](results/medium/evaluation/external_test/external_test_metrics.json) · [Matrix](results/medium/evaluation/external_test/confusion_matrix_normalized.png) |

[Overall metrics](results/comparative/overall_metrics.csv) · [Per-class metrics](results/comparative/per_class_metrics.csv) · [Category-level generalization](results/comparative/category_generalization.csv) · [Hardware measurements](results/comparative/hardware.csv)

## Repository organization

```text
├── report/                 # Research report, LaTeX source and figures
├── notebooks/              # Curated original training/evaluation notebooks
├── dataset/
│   ├── audit/              # Recovered original comparative analysis code
│   ├── reconstructed/      # Reconstructed dataset preparation utilities
│   ├── sources.md          # Source attribution and selection decisions
│   └── *.yaml              # YOLO dataset configuration templates
├── results/
│   ├── nano/               # Original experiment artifacts
│   ├── small/
│   ├── medium/
│   └── comparative/        # Derived comparative tables and figure
├── weights/                # Checkpoint checksums and release instructions
├── scripts/                # Lightweight result verification
├── tests/                  # Synthetic tests for reconstructed utilities
└── docs/                   # Reproduction and provenance notes
```

## Reproduction

The notebooks retain the original successful code and outputs, including training logs, evaluation and benchmark results. They use the authors' pinned [YOLOv12 implementation](https://github.com/sunsmarterjie/yolov12/tree/b1035f8f97cd1a7440454a54f8bc19f989448159), not a current PyPI substitution. See the [reproduction guide](docs/reproduction.md) for GPU setup, dataset paths, backup configuration and evaluation without retraining. The three validation-selected checkpoints and historical training backups are publicly available in the [checkpoint release](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/tag/training-checkpoints-v1); see [weights and checksums](weights/README.md).

To inspect the archived numerical results locally (no GPU required):

```bash
python scripts/summarize_results.py
```

For dataset preparation and characterization tools:

```bash
python -m pip install -r requirements.txt
python dataset/reconstructed/prepare.py --help
python -m unittest discover -s tests -v
```

The reconstructed preparation tools implement the documented sampling, harmonization, stratification and pHash screening methodology. They are explicitly distinguished from the original experiment code; they do not claim to reproduce the exact historical split or manual selections. Use the actual prepared datasets for reproducing the reported experiments.

## Citation and acknowledgements

If referencing this work, cite the accompanying report:

> Bahmani, A. (2026). *An Exploratory Evaluation of YOLOv12 for Household-Object Detection and External Generalization*. Research report, Université de Picardie Jules-Verne (UPJV).

This study builds on YOLOv12 by Tian, Ye and Doermann and the original dataset creators. See the [report bibliography](report/research_report.pdf), [dataset source attribution](dataset/sources.md), and [licensing notes](LICENSE.md). The report is a research report, not a claim of peer-reviewed publication.
