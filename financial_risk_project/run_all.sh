#!/usr/bin/env bash
set -e
python -m src.train --train_path data/raw/train.csv --out_dir outputs/models
python -m src.predict --model_path outputs/models/model.joblib --test_path data/raw/testA.csv --out_path outputs/preds/submit_testA.csv
python -m src.feature_importance --train_path data/raw/train.csv --model_path outputs/models/model.joblib --out_dir outputs/reports
echo "[OK] Done."
