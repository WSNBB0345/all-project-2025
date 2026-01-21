@echo off
setlocal enabledelayedexpansion
python -m src.train --train_path data/raw/train.csv --out_dir outputs/models
if errorlevel 1 goto :err
python -m src.predict --model_path outputs/models/model.joblib --test_path data/raw/testA.csv --out_path outputs/preds/submit_testA.csv
if errorlevel 1 goto :err
python -m src.feature_importance --train_path data/raw/train.csv --model_path outputs/models/model.joblib --out_dir outputs/reports
if errorlevel 1 goto :err
echo [OK] Done.
exit /b 0
:err
echo [ERR] Failed.
exit /b 1
