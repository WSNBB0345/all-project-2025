"""
Predict script.

Usage:
python -m src.predict --model_path outputs/models/model.joblib --test_path data/raw/testA.csv --out_path outputs/preds/submit_testA.csv
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import load

ID_CANDIDATES = ["id", "loan_id", "user_id"]


def _infer_id_col(df: pd.DataFrame) -> str | None:
    for c in ID_CANDIDATES:
        if c in df.columns:
            return c
    return None


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_path", type=str, required=True)
    ap.add_argument("--test_path", type=str, required=True)
    ap.add_argument("--out_path", type=str, required=True)
    ap.add_argument("--max_rows", type=int, default=None)
    return ap.parse_args()


def main():
    args = parse_args()
    model_path = Path(args.model_path)
    test_path = Path(args.test_path)

    if not model_path.exists():
        raise FileNotFoundError(f"model_path not found: {model_path}")
    if not test_path.exists():
        raise FileNotFoundError(f"test_path not found: {test_path}")

    model = load(model_path)
    df = pd.read_csv(test_path, nrows=args.max_rows)
    id_col = _infer_id_col(df)

    if id_col is None:
        ids = np.arange(len(df))
        X = df
    else:
        ids = df[id_col].values
        X = df.drop(columns=[id_col])

    # Some official test sets may still contain isDefault (rare). Drop if present.
    if "isDefault" in X.columns:
        X = X.drop(columns=["isDefault"])

    pred = model.predict_proba(X)[:, 1]
    out_df = pd.DataFrame({"id": ids, "isDefault": pred})
    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_path, index=False, encoding="utf-8")

    print(f"[OK] Saved submission to: {out_path} (rows={len(out_df)})")


if __name__ == "__main__":
    main()
