# Reconstructed dataset preparation utilities

**Provenance:** These are newly reconstructed implementations of the documented V3.0 procedure, not recovered original scripts. The original random selection lists, split manifest, pHash implementation parameters and exact duplicate-removal decisions were not available. The final published datasets, if accessible, are the authoritative experimental inputs. Do not expect this code to recreate the identical 11,946/642 images.

Run from the repository root with Python 3.10+ and `pip install -r requirements.txt`. All output directories must be new. No source images or labels are deleted or overwritten.

## 1. Sample paired images and labels

```bash
python dataset/reconstructed/prepare.py sample --images downloads/forks/images --labels downloads/forks/labels --count 351 --seed 42 --output work/forks_sample
python dataset/reconstructed/prepare.py sample --images downloads/bowls/images --labels downloads/bowls/labels --count 100 --seed 42 --output work/bowls_sample
```

The sample count is historical; seed 42 is a reconstruction choice, not a recovered preparation seed. Sampling is uniform without replacement from sorted image/label pairs. The sample manifest records filenames. Empty label files are valid negatives; missing or duplicate pairs are rejected.

## 2. Harmonize and merge sources

Use `example_sources.json` as a starting point, not a complete historical manifest. It demonstrates the documented kitchenware mapping and fork/bowl selection counts. Verify every source's class IDs against its own YAML; fork/bowl source IDs in the example are illustrative. Prepare the other eight collections using the [source table](../sources.md), including manual selection, bottle-label harmonization, spray-bottle exclusion, bowl-only selection and the recorded 640×640 resizing where applicable. Paths in the manifest are relative to its location. For sources with pre-existing split folders, enumerate each source split as a distinct manifest entry, using a unique prefix. This avoids filename collisions. For a remap-only operation on an existing YOLO split structure, use `remap` instead; it preserves split membership. Do not run `split` on already finalized data.

```bash
python dataset/reconstructed/prepare.py merge --manifest dataset/reconstructed/example_sources.json --output work/merged
```

Mapping values are target IDs; `null` removes a source class. By default an image whose original annotations were all removed is omitted rather than silently turned into a negative. Original empty labels are preserved. Coordinates are copied without re-encoding. Manual selections must be supplied as prepared paired folders. For a split-structured source, `remap --input SOURCE --mapping mapping.json --output DEST --resize 640` supports optional square resizing (interpolation is a reconstruction choice); omit `--resize` to preserve image bytes. `mapping.json` is an explicit old-ID to target-ID dictionary. For external test-only data, add `--external --max-instances 5` to omit images with more than five retained annotations; this is a reconstruction policy, not a verified historical selection algorithm. The manifest is saved with the output.

## 3. Multilabel stratification

```bash
python dataset/reconstructed/prepare.py split --input work/merged --output work/partitioned --seed 42
```

A deterministic greedy iterative multilabel allocation targets 80:10:10 with exact integer capacities. Rare remaining image-level labels are allocated first, and negative images form a separate stratum. This is a plausible reconstruction, not a claim that the historical implementation used this exact algorithm. It targets class presence, not exact instance-count equality. A split manifest is produced.

## 4. Perceptual hash screening

```bash
python dataset/reconstructed/prepare.py screen --internal work/partitioned --output work/internal_screen
python dataset/reconstructed/prepare.py screen --internal work/cleaned --external downloads/external --output work/external_screen
```

The internal screen compares different splits only, flagging Hamming distance strictly below 6 (0–5). The external screen compares external test images against all internal splits and flags distances up to and including 8. The implementation uses a DCT pHash with an 8×8 low-frequency block by default (64 bits), an ImageHash-style resize and median threshold. Hash size 8 is a reconstruction choice. The pairwise scan is quadratic in the number of images; it is deliberately simple and does not claim to be the original algorithm.

Review candidate pairs visually. Record one relative image path per line in an exclusion file. For internal screening, the historical choice of which member of each pair to remove is unknown; select exclusions explicitly rather than assuming train/validation/test priority. For external screening, remove external images only; documented distance-8 exceptions may be retained after review. Do not remove all same-split duplicates indiscriminately.

```bash
python dataset/reconstructed/prepare.py apply-exclusions --input work/partitioned --exclude internal_exclusions.txt --output work/cleaned
python dataset/reconstructed/prepare.py apply-exclusions --input downloads/external --exclude external_exclusions.txt --output work/external_cleaned --external
python dataset/reconstructed/prepare.py stats --input work/cleaned
python dataset/reconstructed/prepare.py stats --input work/external_cleaned --external
```

The external utility assumes the external source has already been assembled, mapped to the common taxonomy, and capped at five annotations per image. The exact Open Images selection, beverage-container manual selections and historical exceptions are not reconstructed. Use `stats` to check counts, and compare with the report. Repeat screening after exclusions if necessary. Retain all manifests to document future curation decisions.
