# YOLOv12 for Household-Object Detection and External Generalization

**Amirreza Bahmani** · Université de Picardie Jules-Verne (UPJV), Amiens, France

A comparative experimental study of YOLOv12 Nano, Small and Medium for nine household-object categories, conducted in the context of a broader visual-perception project for the Pepper humanoid robot.

> Repository setup: the complete research package has been prepared; the principal results and configuration templates are available here. The full report, original notebooks, figures and remaining experimental artifacts are not yet uploaded.

## Research objectives

1. Evaluate detection performance and computational trade-offs across three YOLOv12 model scales.
2. Examine category-level generalization from an internal held-out test split to an independently sourced external test set.
3. Review literature on domain shift, transparent-object perception and household food containers and serving objects.

The study concerns RGB object detection with axis-aligned bounding boxes. Physical deployment, camera integration and end-to-end testing on Pepper are outside its scope.

## Dataset and protocol

| Collection | Images | Annotated instances |
|---|---:|---:|
| Training | 9,610 | 10,643 |
| Validation | 1,168 | 1,252 |
| Internal test | 1,168 | 1,279 |
| V3.0 total | 11,946 | 13,174 |
| Independent external test | 642 | 970 |

Classes: bottle, bowl, cup, fork, glass, knife, plate, scissors, spoon.

The three COCO-pretrained variants were fine-tuned using the same configuration: 50 epochs, 640×640 input, batch size 8, seed 0, deterministic mode, automatic optimizer selection (AdamW), and a single Tesla T4 GPU per run.

## Principal results

| Model | Internal mAP@0.5 | Internal mAP@0.5:0.95 | External mAP@0.5 | External mAP@0.5:0.95 |
|---|---:|---:|---:|---:|
| Nano | 95.53% | 87.72% | 41.15% | 30.03% |
| Small | 96.26% | 88.09% | 40.08% | 29.46% |
| Medium | 96.45% | 88.20% | 40.52% | 29.42% |

| Model | Parameters | GMACs | Checkpoint (MiB) | Training (min) | Mean forward pass (ms) |
|---|---:|---:|---:|---:|---:|
| Nano | 2.57 M | 3.24 | 5.24 | 215.87 | 24.16 |
| Small | 9.26 M | 10.77 | 18.04 | 362.11 | 23.79 |
| Medium | 20.15 M | 33.89 | 38.87 | 567.51 | 26.28 |

The inference benchmark is model-only FP16 on a T4, not end-to-end or Pepper latency.

Increasing model scale yielded a modest internal improvement but did not improve external mAP under this protocol. Nano offers a computationally economical baseline for subsequent experiments. The results are descriptive: one training run per scale was performed, and the external set does not isolate individual causal factors.

[Overall evaluation metrics](results/comparative/overall_metrics.csv) · [Hardware measurements](results/comparative/hardware.csv)

## Citation

Bahmani, A. (2026). *An Exploratory Evaluation of YOLOv12 for Household-Object Detection and External Generalization*. Research report, Université de Picardie Jules-Verne (UPJV).

This research builds on the [YOLOv12 implementation](https://github.com/sunsmarterjie/yolov12/tree/b1035f8f97cd1a7440454a54f8bc19f989448159) and the original dataset creators. It is not a claim of peer-reviewed publication.
