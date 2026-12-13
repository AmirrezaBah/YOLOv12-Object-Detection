# Datasets

The experiments used two already prepared YOLO detection datasets. Use these versions for evaluation or retraining; the reconstruction utilities are not a replacement for the historical datasets.

| Dataset | Recorded Kaggle slug | Images | Instances |
|---|---|---:|---:|
| V3.0 train | [unified-dataset-v3-0-after-hashing](https://www.kaggle.com/datasets/amirrezabahmani/unified-dataset-v3-0-after-hashing) | 9,610 | 10,643 |
| V3.0 validation | same dataset | 1,168 | 1,252 |
| V3.0 internal test | same dataset | 1,168 | 1,279 |
| Independent external test | [external-test-set-for-v3-0](https://www.kaggle.com/datasets/amirrezabahmani/external-test-set-for-v3-0) | 642 | 970 |

Links are derived from the exact mounted Kaggle slugs recorded in the notebooks. The dataset files are not included in this Git repository.

### Availability and version verification (2026-12-13)

Authenticated Kaggle CLI metadata and file listings obtained by the dataset owner confirm that both collections exist under the recorded slugs. The dataset IDs are `13421306` (V3.0) and `13416476` (external test). Both initially reported `isPrivate: true`; after the visibility change, fresh metadata for both omitted that field, consistent with public visibility. The dataset IDs remained unchanged. On 2026-12-13, the author additionally confirmed that both dataset pages and their file inventories were visible in a signed-out incognito browser session. This supports public page and file-inventory accessibility without owner authentication. Actual downloads using a separate non-owner account have not been tested.

Both datasets were listed as last updated on 2026-11-17 before the final experiments. The original notebook metadata recorded dataset version IDs `22308947` and `22317507` without a verified mapping between ID and slug. Exact historical version numbers and byte-for-byte identity have not been independently established. The latest owner-side metadata reports an unspecified licence (`unknown`); see [source attribution](sources.md) and [licensing notes](../LICENSE.md).

## Taxonomy

| ID | Name | V3.0 instances | External instances |
|---:|---|---:|---:|
| 0 | bottle | 1,083 | 122 |
| 1 | bowl | 1,434 | 113 |
| 2 | cup | 2,047 | 97 |
| 3 | fork | 1,383 | 103 |
| 4 | glass | 1,248 | 57 |
| 5 | knife | 1,401 | 120 |
| 6 | plate | 1,799 | 120 |
| 7 | scissors | 1,124 | 120 |
| 8 | spoon | 1,655 | 118 |

Cup includes handled drinking vessels; Glass is intended for ordinary handleless drinking glasses. Wine glasses are excluded. Internal bottle examples primarily represent plastic bottles. Labels are normalized YOLO axis-aligned bounding boxes, not polygons or oriented boxes. There are 55 negative images in V3.0. The external set has at most five annotated objects per image.

## Preparation and analysis

- [Historical assembly notes](assembly_notes.txt) — original source notes with local paths removed.
- [Source attribution](sources.md) — eleven internal source collections and two external sources, with recorded licences and selection decisions.
- [Reconstructed preparation tools](reconstructed/README.md) — paired sampling, merging/remapping, multilabel partitioning, perceptual hash screening and exclusion manifests.
- [Original comparative audit code](audit/README.md) — portable adaptations of the scripts recovered from the project archive, used for image descriptors, bounding-box statistics and visual review.
- [YOLO configuration templates](data.yaml) and [external template](external.yaml) — set `path` to the actual dataset root before use. The original notebooks generate absolute-path configurations themselves.

The full dataset construction methodology and descriptive comparison are documented in the [research report](../report/research_report.pdf). No source images or raw annotations are distributed here. Keep the external set independent of training, hyperparameter selection and checkpoint selection.
