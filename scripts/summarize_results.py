"""Check and display the six archived overall evaluations; no GPU needed."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'results'
with (ROOT/'comparative/overall_metrics.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 6
for row in rows:
    model, split = row['model'], row['split']
    original = json.loads((ROOT/model/'evaluation'/split/f'{split}_metrics.json').read_text())
    for key in ('precision','recall','mAP50','mAP75','mAP50_95'):
        assert float(row[key]) == original[key], (model, split, key)
    print(f"{model:6s} {split:13s} P={float(row['precision']):.2%} R={float(row['recall']):.2%} mAP50={float(row['mAP50']):.2%} mAP50-95={float(row['mAP50_95']):.2%}")
