# Trained checkpoints

The three validation-selected `best.pt` checkpoints from the supplied experiment archives are packaged separately as release assets. Their original bytes are unchanged. See [checksums.csv](checksums.csv) for SHA-256 and exact sizes. These are fine-tuned checkpoints, not the COCO-pretrained initialization weights whose hashes appear in telemetry.

After confirming redistribution rights, attach these files to a GitHub Release (e.g. `v1.0`) and add the actual release link here. No release URL is invented before publication. Download the matching checkpoint and verify its SHA-256 before evaluation. Only load checkpoints from a trusted source; PyTorch checkpoint loading can execute serialized code.

`last.pt` and intermediate epoch checkpoints are not included; retain the original private backups for archival or resumption purposes.
