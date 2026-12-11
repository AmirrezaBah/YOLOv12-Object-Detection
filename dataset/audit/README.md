# Original dataset characterization and annotation review

Recovered from `PythonProject.zip`: `main.py` → `compare_test_datasets.py`; `annotation_audit.py` → `annotation_review.py`. The original numerical methods, random audit seed (42) and sampling target (18 images per class per split) are preserved. Local Windows paths were replaced by CLI arguments; output overwrite/deletion was disabled and the review tool now discovers the unique sampling manifest inside the audit ZIP. The original `test.py` was a local directory-listing diagnostic and is omitted.

```bash
python dataset/audit/compare_test_datasets.py --internal /path/to/v3 --external /path/to/external --output work/household_dataset_audit
python dataset/audit/annotation_review.py --audit-zip work/household_dataset_audit.zip --data-yaml /path/to/external/data.yaml --external /path/to/external --output work/external_annotation_review
```

The first tool writes image/instance descriptors, class and image summaries, sampling manifests and contact sheets. The second packages the 162 external sample entries for visual annotation inspection; repeated images across classes are possible. It expects the historical sample count and is not a general annotation validator. Neither script establishes causation or automatically corrects labels. Generated image contact sheets are for local review; verify rights before redistribution. These adaptations have not been rerun on the full datasets.
