# Before publishing

1. Confirm with the supervising professors that public dissemination is appropriate and that no confidential lab material is included. This package contains the author's report and recorded experiment artifacts, not Pepper hardware or camera data.
2. Check that the two Kaggle dataset pages are accessible to intended readers and identify their exact versions. If they remain private, describe the access conditions rather than claiming unrestricted access.
3. Review the [licensing notes](../LICENSE.md), including the pinned YOLOv12 licence and source-data attribution. Choose a licence for author-owned code only after checking compatibility. Do not upload checkpoint assets or optional image montages before confirming redistribution rights.
4. Create an empty GitHub repository named `yolov12-household-object-detection` (initially private if permission is pending). Upload the **contents** of the repository folder, not the outer ZIP. The README is the landing page. Keep the optional image archive outside the Git working tree.
5. From the extracted repository root, using Git installed locally:

```bash
git init
git add .
git commit -m "Archive YOLOv12 household-object detection study"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/yolov12-household-object-detection.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your actual GitHub username. Do not run these commands against an existing repository without checking its history. GitHub web upload is also possible, but Git is more reliable for preserving nested folders.

6. After permission is confirmed, create a release `v1.0`, attach the three separate `best.pt` release files (not the ZIP unless preferred), and add the real release URL to `weights/README.md`. Verify the SHA-256 values against `weights/checksums.csv`.
7. Check the README, notebook rendering, report download, relative links and citation information on GitHub. Make public only when the rights and privacy review is complete. Optionally archive the final release through Zenodo and add the resulting DOI to the citation metadata; no DOI exists in this package.
