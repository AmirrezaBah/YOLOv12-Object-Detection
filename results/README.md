# Experimental results

Each model directory preserves the original numerical exports, plots, training history, configuration, provenance, telemetry, TensorBoard event log and hardware benchmark. The folder names mirror the supplied experiment backups. Original bytes are recorded in [the artifact manifest](../docs/artifact_manifest.csv). Image montages are supplied separately for rights review, and `best.pt` files are separate release assets. The three `last.pt` files were omitted. The original archives remain the private master copies.

`comparative/` contains derived tables: overall metrics, per-class metrics, category generalization gaps, and hardware costs. Metric fractions are in [0,1] except the explicitly named percentage-point gap. Medium's missing per-class fields are blank. Medium internal instance count (1,279) is supplied from the report because its original JSON omits that field. Differences computed from unrounded exports may differ slightly from the report's rounded arithmetic.

Validation per-class exports are preserved as supplied; the Medium file is from the training validator and Nano's from a separate validation pass. They are not substituted for internal or external test metrics. The Small export is retained but its standalone generation cell is absent from the supplied notebook.
