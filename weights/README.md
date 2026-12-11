# Trained checkpoints

The three validation-selected `best.pt` checkpoints from the supplied experiment archives are packaged separately as release assets. Their original bytes are unchanged. See [checksums.csv](checksums.csv) for SHA-256 and exact sizes. These are fine-tuned checkpoints, not the COCO-pretrained initialization weights whose hashes appear in telemetry.

After confirming redistribution rights, attach these files to a GitHub Release (e.g. `v1.0`) and add the actual release link here. Download the matching checkpoint and verify its SHA-256 before evaluation. Only load checkpoints from a trusted source; PyTorch checkpoint loading can execute serialized code.

The standalone `best.pt` package does not include `last.pt` or intermediate checkpoints. Historical training backups are provided separately below.

## Historical training checkpoints

[Download the Nano, Small and Medium training checkpoint archives](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/tag/training-checkpoints-v1). The release includes the original ZIP archives and a SHA-256 manifest. The release description records which archives contain `best.pt` and `last.pt`. The checksums in `checksums.csv` describe the separately retained validation-selected checkpoints, not the ZIP archives. Retain private backups for archival or resumption purposes.
