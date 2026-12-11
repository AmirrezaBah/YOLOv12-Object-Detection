
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import pandas as pd
import shutil
import csv

# --------------------------------------------------
# PATHS
# --------------------------------------------------

import argparse
parser = argparse.ArgumentParser(description="Original annotation review package generator (portable paths).")
parser.add_argument("--audit-zip", type=Path, required=True)
parser.add_argument("--data-yaml", type=Path, required=True)
parser.add_argument("--external", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
AUDIT_ZIP, DATA_YAML = args.audit_zip, args.data_yaml
EXTERNAL_IMAGES = args.external / "images/test"
EXTERNAL_LABELS = args.external / "labels/test"
OUTPUT_DIR = args.output
OUTPUT_ZIP = OUTPUT_DIR.with_suffix(".zip")
if OUTPUT_DIR.exists() or OUTPUT_ZIP.exists():
    raise FileExistsError("Choose a new output directory.")

# --------------------------------------------------
# EXTRACT THE ORIGINAL SAMPLE MANIFEST
# --------------------------------------------------

with ZipFile(AUDIT_ZIP, "r") as archive:
    matches = [name for name in archive.namelist() if name.endswith("/sampling_manifest.csv")]
    if len(matches) != 1:
        raise ValueError("Expected exactly one sampling_manifest.csv in the archive")
    manifest_name = matches[0]

    with archive.open(manifest_name) as f:
        manifest = pd.read_csv(f)

external_samples = manifest[
    manifest["split"] == "external"
].copy()

if len(external_samples) != 162:
    raise ValueError(
        f"Expected 162 external samples, found {len(external_samples)}"
    )

# --------------------------------------------------
# PREPARE OUTPUT
# --------------------------------------------------


images_out = OUTPUT_DIR / "images"
labels_out = OUTPUT_DIR / "labels"

images_out.mkdir(parents=True)
labels_out.mkdir(parents=True)

review_rows = []

# --------------------------------------------------
# COPY ORIGINAL IMAGES AND LABELS
# --------------------------------------------------

for index, row in external_samples.reset_index(drop=True).iterrows():

    image_name = row["image_name"]

    image_path = EXTERNAL_IMAGES / image_name
    label_path = EXTERNAL_LABELS / (
        Path(image_name).stem + ".txt"
    )

    if not image_path.exists():
        print("MISSING IMAGE:", image_path)
        continue

    if not label_path.exists():
        print("MISSING LABEL:", label_path)
        continue

    new_name = (
        f"{row['class_name']}_{index + 1:03d}"
        + image_path.suffix.lower()
    )

    new_label_name = Path(new_name).with_suffix(".txt")

    shutil.copy2(
        image_path,
        images_out / new_name
    )

    shutil.copy2(
        label_path,
        labels_out / new_label_name
    )

    review_rows.append({
        "sample_id": index + 1,
        "class_name": row["class_name"],
        "original_filename": image_name,
        "review_image": new_name,
        "review_label": new_label_name.name,
        "original_image_path": str(image_path),
        "original_label_path": str(label_path)
    })

# --------------------------------------------------
# INCLUDE CLASS MAPPING
# --------------------------------------------------

if not DATA_YAML.exists():
    raise FileNotFoundError(
        f"data.yaml not found: {DATA_YAML}"
    )

shutil.copy2(DATA_YAML, OUTPUT_DIR / "data.yaml")

# --------------------------------------------------
# SAVE MANIFEST
# --------------------------------------------------

review_manifest = pd.DataFrame(review_rows)

review_manifest.to_csv(
    OUTPUT_DIR / "review_manifest.csv",
    index=False
)

# --------------------------------------------------
# CREATE ZIP
# --------------------------------------------------

with ZipFile(OUTPUT_ZIP, "w", ZIP_DEFLATED) as archive:

    for file in OUTPUT_DIR.rglob("*"):
        if file.is_file():
            archive.write(
                file,
                file.relative_to(OUTPUT_DIR)
            )

print("\nReview package created.")
print("Images copied:", len(review_rows))
print("Output:", OUTPUT_ZIP)
