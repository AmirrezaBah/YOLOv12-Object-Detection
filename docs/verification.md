# Package verification

Checks performed during preparation:

- All three supplied experiment ZIP archives passed their CRC integrity checks. All 183 retained original artifact files (102 repository files, 78 optional image montages and three release checkpoints) were checked against their recorded SHA-256 digests and sizes. The three `last.pt` files were omitted. The original source archives were not modified.
- All six overall metric exports were compared with the derived summary table; 189 available per-class numerical values were compared against the report's displayed values within rounding tolerance, with no mismatches. Medium external per-class P/R/AP50 are not present in the original CSV and were not reconstructed as exact values.
- All three notebooks passed `nbformat` validation and Python/IPython syntax parsing; no retained error outputs remain. Scientific saved outputs were preserved, including Nano's extracted validation output. One private Roboflow workspace name/URL was redacted. A pattern scan found no embedded access tokens, refresh tokens, API keys or personal email addresses in retained notebook cells. This is not a comprehensive security audit.
- The approved LaTeX source was preserved. It compiled twice with the included figures into a 36-page document; extracted text matched the supplied final compiled PDF exactly. No unresolved references or horizontal overflow warnings were detected in that build.
- Three synthetic unit tests passed, including paired sampling, remapping, split-preserving remap, stratification, pHash threshold behavior, cross-split/external screening, explicit exclusions and statistics. The recovered comparative audit and annotation-review scripts also ran successfully on synthetic datasets (36 images, 324 annotations; 162 external sample entries).
- All local Markdown links were checked. The comparison chart was visually inspected.

Not performed: full dataset reconstruction, GPU retraining or evaluation, checkpoint deserialization, verification of dataset public availability, a full rights audit, or publication to GitHub. The reconstructed tools and local evaluation wrapper are newly written; only CPU-side synthetic tests and static checks were performed. The original separate Small plate prediction diagnostic is not in the supplied archive; see the diagnostic note for the distinction between that inspection and the validator JSON.

## Post-publication verification (2026-12-13)

- The public GitHub repository, its principal documentation links, archived evaluation summaries, and checkpoint release metadata were checked. The three validation-selected checkpoints' GitHub-reported sizes and SHA-256 digests match `weights/checksums.csv`.
- Authenticated Kaggle CLI output from the dataset owner confirmed both original dataset slugs and file inventories. Dataset IDs: `13421306` (V3.0) and `13416476` (external). Before changing visibility, both metadata responses included `isPrivate: true`; fresh responses afterwards omitted the field, consistent with public visibility. Independent non-owner download and exact historical version mapping remain unverified. See [dataset documentation](../dataset/README.md).
- This follow-up did not rerun training or evaluation, download the datasets or checkpoint binaries, or verify redistribution permissions. The historical package-preparation checks above remain unchanged.
