
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import pandas as pd
import random
import math
import zipfile
import hashlib
import warnings

# ============================================================
# CONFIGURATION
# ============================================================

# Publication adaptation: replace machine-specific paths with CLI arguments.
import argparse
parser = argparse.ArgumentParser(description="Original comparative dataset audit (portable paths).")
parser.add_argument("--internal", type=Path, required=True, help="V3.0 dataset root")
parser.add_argument("--external", type=Path, required=True, help="External dataset root")
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
INTERNAL_IMAGES = args.internal / "images/test"
INTERNAL_LABELS = args.internal / "labels/test"
EXTERNAL_IMAGES = args.external / "images/test"
EXTERNAL_LABELS = args.external / "labels/test"
OUTPUT = args.output
if OUTPUT.exists() or (OUTPUT.parent / "household_dataset_audit.zip").exists():
    raise FileExistsError("Choose a new output directory and parent without an existing audit ZIP.")

CLASSES = [
    "bottle",
    "bowl",
    "cup",
    "fork",
    "glass",
    "knife",
    "plate",
    "scissors",
    "spoon"
]

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"
}

SAMPLE_PER_CLASS = 18
RANDOM_SEED = 42

# ============================================================
# INITIALIZATION
# ============================================================

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

OUTPUT.mkdir(parents=True, exist_ok=True)

SAMPLES_DIR = OUTPUT / "contact_sheets"
SAMPLES_DIR.mkdir(exist_ok=True)

# ============================================================
# FILE DISCOVERY
# ============================================================

def get_images(folder):

    if not folder.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {folder}"
        )

    files = [
        f for f in folder.iterdir()
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    ]

    mapping = {}

    for file in files:

        stem = file.stem

        if stem in mapping:
            raise ValueError(
                f"Duplicate image filename stem: {stem}\n"
                f"{mapping[stem]}\n{file}"
            )

        mapping[stem] = file

    return mapping


# ============================================================
# YOLO LABEL READING
# ============================================================

def read_labels(label_path):

    instances = []

    if not label_path.exists():
        return instances, "missing"

    try:
        lines = label_path.read_text(
            encoding="utf-8"
        ).splitlines()

    except UnicodeDecodeError:
        lines = label_path.read_text(
            errors="replace"
        ).splitlines()

    for line_number, line in enumerate(lines, start=1):

        line = line.strip()

        if not line:
            continue

        parts = line.split()

        if len(parts) != 5:
            instances.append({
                "valid": False,
                "reason": "incorrect_column_count",
                "line": line_number
            })
            continue

        try:
            class_id = int(float(parts[0]))

            xc, yc, width, height = map(
                float, parts[1:]
            )

        except ValueError:

            instances.append({
                "valid": False,
                "reason": "non_numeric_value",
                "line": line_number
            })

            continue

        if not (
            0 <= class_id < len(CLASSES)
        ):
            instances.append({
                "valid": False,
                "reason": "invalid_class_id",
                "line": line_number
            })
            continue

        finite = all(
            math.isfinite(v)
            for v in (xc, yc, width, height)
        )

        valid = (
            finite
            and width > 0
            and height > 0
            and 0 <= xc <= 1
            and 0 <= yc <= 1
            and 0 <= width <= 1
            and 0 <= height <= 1
            and xc - width / 2 >= -0.001
            and yc - height / 2 >= -0.001
            and xc + width / 2 <= 1.001
            and yc + height / 2 <= 1.001
        )

        instances.append({

            "valid": valid,

            "class_id": class_id,

            "class_name": CLASSES[class_id],

            "x_center": xc,
            "y_center": yc,

            "width": width,
            "height": height,

            "bbox_area": width * height,

            "bbox_aspect_ratio": (
                width / height
                if height > 0 else np.nan
            ),

            "line": line_number
        })

    if len(instances) == 0:
        return instances, "empty"

    return instances, "present"


# ============================================================
# IMAGE-LEVEL VISUAL DESCRIPTORS
# ============================================================

def analyze_image(image_path):

    with Image.open(image_path) as source:

        image = source.convert("RGB")

        array = np.asarray(
            image,
            dtype=np.float32
        ) / 255.0

        height, width = array.shape[:2]

        # Approximate luminance
        luminance = (
            0.2126 * array[:, :, 0]
            + 0.7152 * array[:, :, 1]
            + 0.0722 * array[:, :, 2]
        )

        brightness = float(luminance.mean())

        contrast = float(luminance.std())

        # Approximate colour saturation
        saturation = (
            array.max(axis=2)
            - array.min(axis=2)
        )

        mean_saturation = float(
            saturation.mean()
        )

        # Edge density proxy
        gx = np.abs(
            np.diff(luminance, axis=1)
        )

        gy = np.abs(
            np.diff(luminance, axis=0)
        )

        edge_density = float(
            (
                (gx > 0.12).mean()
                + (gy > 0.12).mean()
            ) / 2
        )

        # Sharpness proxy based on edge-response variance
        edge_image = image.convert("L").filter(
            ImageFilter.FIND_EDGES
        )

        edge_array = np.asarray(
            edge_image,
            dtype=np.float32
        )

        sharpness_proxy = float(
            edge_array.var()
        )

        return {

            "image_width": width,
            "image_height": height,

            "image_aspect_ratio": width / height,

            "brightness_mean": brightness,

            "contrast_std": contrast,

            "mean_saturation": mean_saturation,

            "edge_density_proxy": edge_density,

            "sharpness_proxy": sharpness_proxy
        }


# ============================================================
# BOUNDING BOX OVERLAP
# ============================================================

def calculate_iou(box_a, box_b):

    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b

    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)

    ix2 = min(ax2, bx2)
    iy2 = min(ay2, by2)

    intersection = (
        max(0, ix2 - ix1)
        * max(0, iy2 - iy1)
    )

    area_a = (
        (ax2 - ax1) * (ay2 - ay1)
    )

    area_b = (
        (bx2 - bx1) * (by2 - by1)
    )

    union = area_a + area_b - intersection

    return (
        intersection / union
        if union > 0 else 0
    )


# ============================================================
# DATASET PROCESSING
# ============================================================

image_records = []
instance_records = []
sample_candidates = defaultdict(dict)
diagnostic_records = []

datasets = {

    "internal": (
        INTERNAL_IMAGES,
        INTERNAL_LABELS
    ),

    "external": (
        EXTERNAL_IMAGES,
        EXTERNAL_LABELS
    )
}


for split, (image_folder, label_folder) in datasets.items():

    print("\n" + "=" * 60)
    print(f"PROCESSING: {split.upper()}")
    print("=" * 60)

    images = get_images(image_folder)

    print(f"Images found: {len(images)}")

    if not label_folder.exists():
        raise FileNotFoundError(
            f"Label directory does not exist: {label_folder}"
        )

    missing_labels = 0
    empty_labels = 0
    invalid_instances = 0

    for index, (stem, image_path) in enumerate(
        sorted(images.items()), start=1
    ):

        label_path = label_folder / f"{stem}.txt"

        instances, label_status = read_labels(
            label_path
        )

        if label_status == "missing":
            missing_labels += 1

        elif label_status == "empty":
            empty_labels += 1

        valid_instances = [
            obj for obj in instances
            if obj.get("valid", False)
        ]

        invalid_instances += (
            len(instances) - len(valid_instances)
        )

        try:
            visual = analyze_image(image_path)

        except Exception as error:

            print(
                f"WARNING: Could not process "
                f"{image_path.name}: {error}"
            )

            continue

        # Bounding-box overlap measurements
        boxes = []

        for obj in valid_instances:

            xc = obj["x_center"]
            yc = obj["y_center"]

            w = obj["width"]
            h = obj["height"]

            boxes.append((
                xc - w / 2,
                yc - h / 2,
                xc + w / 2,
                yc + h / 2
            ))

        max_iou = 0
        overlap_pairs = 0

        for i in range(len(boxes)):

            for j in range(i + 1, len(boxes)):

                iou = calculate_iou(
                    boxes[i], boxes[j]
                )

                max_iou = max(max_iou, iou)

                if iou > 0:
                    overlap_pairs += 1

        image_record = {

            "split": split,

            "image_name": image_path.name,

            "image_path": str(image_path),

            "label_status": label_status,

            "annotated_instance_count": len(valid_instances),

            "annotated_class_count": len(
                set(
                    obj["class_name"]
                    for obj in valid_instances
                )
            ),

            "max_bbox_iou": max_iou,

            "overlapping_bbox_pairs": overlap_pairs,

            **visual
        }

        image_records.append(image_record)

        # Object-level measurements
        for obj in valid_instances:

            instance_record = {

                "split": split,

                "image_name": image_path.name,

                "image_path": str(image_path),

                "class_id": obj["class_id"],

                "class_name": obj["class_name"],

                "bbox_width_fraction": obj["width"],

                "bbox_height_fraction": obj["height"],

                "bbox_area_fraction": obj["bbox_area"],

                "bbox_aspect_ratio": obj["bbox_aspect_ratio"],

                "x_center": obj["x_center"],

                "y_center": obj["y_center"],

                "image_width": visual["image_width"],

                "image_height": visual["image_height"],

                "valid_box": obj["valid"]
            }

            instance_records.append(instance_record)

            # Keep one representative image record per class/image.
            if obj["class_name"] in CLASSES:

                sample_candidates[
                    (split, obj["class_name"])
                ][stem] = {

                    "image_path": image_path,

                    "image_name": image_path.name,

                    "instances": valid_instances,

                    "width": visual["image_width"],

                    "height": visual["image_height"]
                }

        if index % 100 == 0:

            print(
                f"Processed {index}/{len(images)} images"
            )

    diagnostic_records.append({

        "split": split,

        "images_found": len(images),

        "missing_label_files": missing_labels,

        "empty_label_files": empty_labels,

        "invalid_annotations": invalid_instances
    })

    print(f"Missing label files: {missing_labels}")
    print(f"Empty label files: {empty_labels}")
    print(f"Invalid annotations: {invalid_instances}")


# ============================================================
# SAVE DATA TABLES
# ============================================================

image_df = pd.DataFrame(image_records)

instance_df = pd.DataFrame(instance_records)

diagnostic_df = pd.DataFrame(diagnostic_records)

image_df.to_csv(
    OUTPUT / "image_metrics.csv",
    index=False,
    encoding="utf-8-sig"
)

instance_df.to_csv(
    OUTPUT / "instance_metrics.csv",
    index=False,
    encoding="utf-8-sig"
)

diagnostic_df.to_csv(
    OUTPUT / "dataset_diagnostics.csv",
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# CLASS-LEVEL SUMMARY
# ============================================================

if not instance_df.empty:

    class_summary = instance_df.groupby(
        ["class_name", "split"]
    ).agg(

        instance_count=(
            "class_name", "count"
        ),

        mean_bbox_area=(
            "bbox_area_fraction", "mean"
        ),

        median_bbox_area=(
            "bbox_area_fraction", "median"
        ),

        mean_bbox_width=(
            "bbox_width_fraction", "mean"
        ),

        mean_bbox_height=(
            "bbox_height_fraction", "mean"
        ),

        median_bbox_aspect_ratio=(
            "bbox_aspect_ratio", "median"
        ),

        mean_x_position=(
            "x_center", "mean"
        ),

        mean_y_position=(
            "y_center", "mean"
        )

    ).reset_index()

    class_summary.to_csv(
        OUTPUT / "class_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )


# ============================================================
# IMAGE-LEVEL SUMMARY
# ============================================================

visual_columns = [

    "annotated_instance_count",

    "image_width",

    "image_height",

    "brightness_mean",

    "contrast_std",

    "mean_saturation",

    "edge_density_proxy",

    "sharpness_proxy",

    "max_bbox_iou"
]

if not image_df.empty:

    image_summary = image_df.groupby(
        "split"
    )[visual_columns].agg(
        ["count", "mean", "median", "std"]
    )

    image_summary.to_csv(
        OUTPUT / "image_descriptor_summary.csv",
        encoding="utf-8-sig"
    )


# ============================================================
# CONTACT SHEET GENERATION
# ============================================================

def generate_contact_sheet(
    split,
    class_name,
    records
):

    if not records:
        return

    columns = 3

    tile_width = 360

    tile_height = 290

    rows = math.ceil(len(records) / columns)

    sheet = Image.new(
        "RGB",
        (
            columns * tile_width,
            rows * tile_height
        ),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for index, record in enumerate(records):

        x0 = (index % columns) * tile_width

        y0 = (index // columns) * tile_height

        try:

            with Image.open(
                record["image_path"]
            ) as source:

                original_width, original_height = source.size

                image = source.convert("RGB")

                image.thumbnail(
                    (tile_width - 12, tile_height - 65)
                )

                px = x0 + (
                    tile_width - image.width
                ) // 2

                py = y0 + 5

                sheet.paste(image, (px, py))

                overlay = ImageDraw.Draw(sheet)

                scale_x = image.width / original_width

                scale_y = image.height / original_height

                # Draw all valid annotations.
                for obj in record["instances"]:

                    xc = obj["x_center"]
                    yc = obj["y_center"]

                    w = obj["width"]
                    h = obj["height"]

                    left = px + (
                        xc - w / 2
                    ) * original_width * scale_x

                    top = py + (
                        yc - h / 2
                    ) * original_height * scale_y

                    right = px + (
                        xc + w / 2
                    ) * original_width * scale_x

                    bottom = py + (
                        yc + h / 2
                    ) * original_height * scale_y

                    color = (
                        "red"
                        if obj["class_name"] == class_name
                        else "yellow"
                    )

                    overlay.rectangle(
                        (left, top, right, bottom),
                        outline=color,
                        width=2
                    )

                draw.text(
                    (x0 + 6, y0 + tile_height - 48),

                    f"{split} | {class_name}",

                    fill="black"
                )

                draw.text(
                    (x0 + 6, y0 + tile_height - 27),

                    record["image_name"],

                    fill="black"
                )

        except Exception as error:

            draw.text(
                (x0 + 6, y0 + 10),

                f"Error: {error}",

                fill="red"
            )

    output_file = (
        SAMPLES_DIR
        / f"{split}_{class_name}.jpg"
    )

    sheet.save(output_file, quality=90)


sampling_manifest = []

for class_name in CLASSES:

    for split in ["internal", "external"]:

        candidates = list(
            sample_candidates[
                (split, class_name)
            ].values()
        )

        # Stable sampling independent of Python's randomized hash.
        seed_text = f"{RANDOM_SEED}_{split}_{class_name}"

        stable_seed = int(
            hashlib.sha256(
                seed_text.encode()
            ).hexdigest()[:8],
            16
        )

        rng = random.Random(stable_seed)

        rng.shuffle(candidates)

        selected = candidates[:SAMPLE_PER_CLASS]

        for record in selected:

            sampling_manifest.append({

                "split": split,

                "class_name": class_name,

                "image_name": record["image_name"],

                "image_path": str(record["image_path"])
            })

        generate_contact_sheet(
            split,
            class_name,
            selected
        )


pd.DataFrame(
    sampling_manifest
).to_csv(
    OUTPUT / "sampling_manifest.csv",
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# README
# ============================================================

readme = """
HOUSEHOLD OBJECT GENERALIZATION AUDIT
======================================

Purpose
-------
Descriptive comparison of the internal and external test datasets.

Generated files
---------------
image_metrics.csv:
    Image-level visual descriptors and annotation counts.

instance_metrics.csv:
    Object-level bounding-box measurements.

class_summary.csv:
    Category-wise bounding-box statistics.

image_descriptor_summary.csv:
    Descriptive image-level statistics by dataset split.

dataset_diagnostics.csv:
    Missing labels, empty labels and invalid annotation counts.

sampling_manifest.csv:
    Exact images selected for visual inspection.

contact_sheets/:
    Representative annotated images for each category and split.

IMPORTANT LIMITATIONS
---------------------

1. These measurements do not prove that a particular visual
   characteristic caused a detection performance difference.

2. Brightness, contrast, saturation, edge density and sharpness
   are approximate image-level descriptors.

3. Bounding-box overlap is NOT a direct measurement of physical
   object occlusion.

4. Bounding-box dimensions describe annotations, not necessarily
   the complete physical dimensions of objects.

5. Transparency, reflectivity, material, unusual object designs,
   semantic context and annotation correctness require visual
   inspection.

6. Contact sheets contain random samples, not every image.

7. The external dataset's annotations have not been comprehensively
   independently verified. This limitation must remain explicit.

8. All reported measurements are descriptive, not causal evidence.

Recommended interpretation
---------------------------

Compare internal and external datasets separately for each category.

Pay particular attention to:

- Fork, knife and spoon
- Bottle, bowl and cup
- Glass
- Plate and scissors

Look for concrete visual differences before proposing explanations.
Do not infer causation from correlations or illustrative examples.
"""

(OUTPUT / "README.txt").write_text(
    readme,
    encoding="utf-8"
)


# ============================================================
# CREATE ZIP ARCHIVE
# ============================================================

zip_path = OUTPUT.parent / "household_dataset_audit.zip"

with zipfile.ZipFile(
    zip_path,
    "w",
    zipfile.ZIP_DEFLATED
) as archive:

    for file in OUTPUT.rglob("*"):

        if file.is_file():

            archive.write(
                file,
                file.relative_to(OUTPUT.parent)
            )


# ============================================================
# FINAL REPORT
# ============================================================

print("\n" + "=" * 60)

print("AUDIT COMPLETED")

print("=" * 60)

print(f"Images processed: {len(image_df)}")

print(f"Valid object annotations: {len(instance_df)}")

print(
    f"Contact sheets generated: "
    f"{len(list(SAMPLES_DIR.glob('*.jpg')))}"
)

print(f"\nOutput directory:\n{OUTPUT}")

print(f"\nZIP archive:\n{zip_path}")

print("\nSend the ZIP archive for further analysis.")
