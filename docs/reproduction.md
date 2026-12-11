# Reproduction guide

## Read existing results without training

Start with [the report](../report/research_report.pdf), the three notebooks (saved outputs are preserved), and [comparative metrics](../results/comparative/overall_metrics.csv). All experiment exports are already included; no GPU is needed to inspect them. The CSVs in `results/comparative/` are derived from original exports, not new experiments. Run `python scripts/summarize_results.py` to print the principal metrics and verify the archived tables.

## Historical training workflow

The original environment was Kaggle with Python 3.13.16, PyTorch 2.11.0+cu130, CUDA 13.0, YOLOv12's Ultralytics 8.3.63 code at commit `b1035f8f97cd1a7440454a54f8bc19f989448159`, and one Tesla T4 (device 0; two exposed). Exact package versions beyond recorded metadata were not fully frozen. The notebooks clone the pinned upstream repository, install it editable without dependencies, install THOP, and patch the existing FlashAttention fallback. Do not substitute the current PyPI Ultralytics package or a newer YOLOv12 architecture. The original GPU environment is not reproduced by the CPU-only `requirements.txt`.

1. Create a fresh Kaggle notebook with GPU and internet enabled. Attach the two datasets listed in [dataset/README.md](../dataset/README.md). Check the expected image counts and class order. Adjust dataset paths if the mount differs.
2. Import the relevant notebook. Read its cells before execution. The original workflow uses a Kaggle secret named `RCLONE_DRIVE_TOKEN` containing your own rclone Google Drive token JSON; it is not included. Configure your own Google Drive remote and use a new run directory. The original rclone installation cell executes the upstream installer with `sudo`; review it before use. Never paste credentials into notebook cells or commit `rclone.conf`. The first added code cell is a deliberate execution gate; enable it only after configuring the environment. It does not sandbox subsequent cells.
3. Run in a fresh kernel. The training settings are 50 epochs, 640×640, batch 8, device 0, workers 2, patience 15, seed 0, deterministic mode, optimizer auto, AMP, validation enabled, checkpoints every 5 epochs. The logs show AdamW selected automatically. Use the original `best.pt` for evaluation. Each run has its own telemetry and argument files. Historical training times include backup callbacks, so a different backup setup or GPU can change wall time.
4. Evaluate the held-out internal test and external test separately with the saved evaluation cells (`split="test"`, `imgsz=640`, `batch=8`, `device=0`, `workers=2`, `plots=True`, `save_json=True`). Do not train or select checkpoints using the external collection. The benchmark measures model-only FP16 forward passes, 50 warm-ups and 300 timed passes, not complete camera-to-detection latency.

## Evaluation without retraining

The notebook setup and compatibility patch must still be applied to load the archived checkpoints. After the environment setup, set `BEST_PT` to the downloaded validation-selected checkpoint and execute the relevant evaluation setup and evaluation cells (including dataset checks and helper definition for Nano/Small). For Medium, the external integrity check defines `total_objects` and the internal test cell creates `EVAL_DIR`; execute those dependencies before external evaluation. Skip remote backup cells if you only need local results. The historical notebooks are archival, not a fully refactored one-click inference package. Their outputs were not regenerated during curation.

## Interpretation and provenance

- The native summary P/R values use the validator's F1-selected operating point, not a common fixed confidence. AP is based on confidence-ranked predictions; NMS IoU is distinct from AP matching IoU.
- The Medium external per-class export contains AP@0.5:0.95 only. The report uses rounded console output for the other per-class values. Missing fields in the derived CSV are intentionally blank rather than fabricated.
- The original benchmark key `gflops_at_640` stores THOP's raw operation count divided by 1e9; the comparative table labels it GMACs. Original JSON keys are unchanged. Memory values use binary units.
- Non-COCO `predictions.json` uses **one-based** `category_id` (see Medium notebook's retained validator source); YOLO labels and per-class CSV use zero-based class IDs. Plate is label ID 6, JSON category ID 7. The report's separate Small plate diagnostic came from a later `model.predict` inspection at confidence 0.001, not the validator's prediction JSON. Those two procedures can produce different predictions. The original diagnostic notebook/output file was not included; the report retains the historical recorded observation. See [diagnostic note](../results/comparative/plate_diagnostic.md).
- One training run per scale was performed; small differences are descriptive, not a statistically established ranking. No actual Pepper deployment or robot camera evaluation was performed.

## Rebuild the report

From `report/latex/`, run `pdflatex report.tex` twice (a standard TeX Live installation with the packages listed in the source). The supplied PDF is the approved final compiled report. The included nine figure files come from the verified compilation; original exported figures are also available under `results/`.

### Optional local evaluation wrapper

For convenience, `scripts/evaluate_checkpoint.py` is a newly written wrapper around the original evaluation settings. It checks the supplied best-checkpoint hash, dataset counts and class order, and writes to a new directory without Google Drive. It requires the pinned and patched GPU environment above and has not been executed on the full datasets. Example:

```bash
python scripts/evaluate_checkpoint.py --model nano --checkpoint /path/to/yolov12-nano-household-v3-best.pt --dataset /path/to/v3 --split internal --output work/nano_internal
```

The original notebooks and exports remain the authoritative historical experiment records.
