# Notebook curation

Original cell indices are zero-based. Retained original code and outputs were compared exactly against the uploaded notebooks before redacting the private Roboflow workspace name and URL from one Medium output. All scientific outputs remain unchanged. Markdown headings and a disabled execution gate were added. Kaggle platform metadata was removed (kernel/language metadata retained). No GPU rerun was performed.

| Model | Original cells | Retained original code cells | Removed indices |
|---|---:|---:|---|
| nano | 34 | 29 | 29, 30, 31, 32, 33 |
| small | 34 | 29 | 29, 30, 31, 32, 33 |
| medium | 63 | 39 | 27, 28, 31, 33, 34, 35, 36, 38, 39, 40, 42, 43, 44, 49, 50, 51, 52, 54, 55, 58, 59, 60, 61, 62 |

Nano: removed remote deletion/copy and inventory cells; extracted its validation call into a new optional cell with the original scientific outputs (not rerun; storage-cleanup messages omitted). Small: removed redundant cross-run inventories and qualitative-copy cells. Medium: removed three failed cells (28, 33, 39), redundant intermediate exports and training-set explorations, remote inventories, and unused cells; retained the final internal export (41), external export (47), validator source (53) and validation export (56). Benchmark order was retained. The source of Small’s separate validation CSV is not present as a dedicated export cell in the supplied notebook; its values are preserved as supplied.
