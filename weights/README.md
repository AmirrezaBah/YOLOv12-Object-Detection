# Trained checkpoints

The validation-selected `best.pt` checkpoints used in the reported evaluations are publicly available in the [training checkpoint release](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/tag/training-checkpoints-v1). These are the fine-tuned models, not the COCO-pretrained initialization weights.

| Model | Validation-selected checkpoint | Size |
|---|---|---:|
| Nano | [yolov12-nano-household-v3-best.pt](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/yolov12-nano-household-v3-best.pt) | 5.24 MiB |
| Small | [yolov12-small-household-v3-best.pt](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/yolov12-small-household-v3-best.pt) | 18.04 MiB |
| Medium | [yolov12-medium-household-v3-best.pt](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/yolov12-medium-household-v3-best.pt) | 38.87 MiB |

The published files match the original byte sizes and SHA-256 digests in [checksums.csv](checksums.csv). Verify the hash before evaluation. See the [reproduction guide](../docs/reproduction.md) for the original environment and evaluation protocol.

## Historical training checkpoints

The original training backups are provided separately in the same release:

| Model | Archive | Final training checkpoint |
|---|---|---|
| Nano | [nano_train_checkpoints.zip](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/nano_train_checkpoints.zip) | Included in archive |
| Small | [small_train_checkpoints.zip](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/small_train_checkpoints.zip) | [yolov12-small-last.pt](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/yolov12-small-last.pt) (separate asset) |
| Medium | [med_train_checkpoints.zip](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/med_train_checkpoints.zip) | Included in archive |

The release inventory describes the contents of the three original ZIP archives; the standalone checkpoints were uploaded separately. The [archive checksum manifest](https://github.com/AmirrezaBah/YOLOv12-Object-Detection/releases/download/training-checkpoints-v1/SHA256SUMS.txt) covers the original ZIPs. The separate Small final checkpoint has SHA-256 `fa3dbf2582c1b12c307f262ebbfb2a876f983600e2698816777eb3cc13429568`.

Use the validation-selected checkpoints for reproducing the reported evaluation rather than intermediate or final-epoch checkpoints. Only load trusted PyTorch checkpoint files, which may contain executable serialized objects. See the repository's [licensing notes](../LICENSE.md) for applicable upstream terms.
