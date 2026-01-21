
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import dump
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import HistGradientBoostingClassifier

from .utils import ensure_dir, save_json

TARGET_COL = "isDefault"
ID_CANDIDATES = ["id", "loan_id", "user_id"]


def _make_onehot_dense() -> OneHotEncoder:
    """Create a OneHotEncoder that outputs dense arrays.

    HistGradientBoostingClassifier (and several other tree models) require dense
    input. Newer scikit-learn uses `sparse_output`; older versions use `sparse`.
    """
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        # scikit-learn < 1.2
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def _infer_id_col(df: pd.DataFrame) -> str | None:
    for c in ID_CANDIDATES:
        if c in df.columns:
            return c
    return None


def build_pipeline(cat_cols, num_cols, random_state: int = 42):
    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            # IMPORTANT: keep dense output to satisfy HistGradientBoostingClassifier
            ("onehot", _make_onehot_dense()),
        ]
    )

    pre = ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, num_cols),
            ("cat", categorical_pipe, cat_cols),
        ],
        remainder="drop",
        # With dense one-hot, the transformer will output dense.
        sparse_threshold=0.0,
    )

    # Strong baseline; handles non-linearities well.
    clf = HistGradientBoostingClassifier(
        learning_rate=0.06,
        max_depth=None,
        max_iter=250,
        random_state=random_state,
        early_stopping=True,
        validation_fraction=0.1,
    )

    pipe = Pipeline(steps=[("preprocess", pre), ("model", clf)])
    return pipe


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train_path", type=str, required=True, help="Path to train.csv containing isDefault.")
    ap.add_argument("--out_dir", type=str, default="outputs/models", help="Output dir for model.joblib.")
    ap.add_argument("--test_size", type=float, default=0.2)
    ap.add_argument("--random_state", type=int, default=42)
    ap.add_argument("--sample_frac", type=float, default=1.0, help="Use a fraction of rows to speed up.")
    ap.add_argument("--max_rows", type=int, default=None, help="Read only first N rows (debug).")
    return ap.parse_args()


def main():
    args = parse_args()
    train_path = Path(args.train_path)
    if not train_path.exists():
        raise FileNotFoundError(f"train_path not found: {train_path}")

    df = pd.read_csv(train_path, nrows=args.max_rows)
    if args.sample_frac < 1.0:
        df = df.sample(frac=args.sample_frac, random_state=args.random_state).reset_index(drop=True)

    if TARGET_COL not in df.columns:
        raise ValueError(f"Target column '{TARGET_COL}' not found. Please use the official training set.")

    id_col = _infer_id_col(df)

    y = df[TARGET_COL].astype(int).values
    X = df.drop(columns=[TARGET_COL])

    # Drop obvious leakage / identifiers from features if present
    drop_cols = []
    if id_col is not None:
        drop_cols.append(id_col)
    if drop_cols:
        X = X.drop(columns=[c for c in drop_cols if c in X.columns])

    # Identify categorical vs numeric
    cat_cols = [c for c in X.columns if X[c].dtype == "object"]
    num_cols = [c for c in X.columns if c not in cat_cols]

    X_train, X_val, y_train, y_val = train_test_split(
        X, y,
        test_size=args.test_size,
        random_state=args.random_state,
        stratify=y,
    )

    pipe = build_pipeline(cat_cols, num_cols, random_state=args.random_state)
    pipe.fit(X_train, y_train)

    val_pred = pipe.predict_proba(X_val)[:, 1]
    auc = roc_auc_score(y_val, val_pred)

    out_dir = ensure_dir(args.out_dir)
    model_path = out_dir / "model.joblib"
    dump(pipe, model_path)

    reports_dir = ensure_dir("outputs/reports")
    save_json({"val_auc": float(auc), "n_train": int(len(X_train)), "n_val": int(len(X_val))},
              reports_dir / "metrics.json")
    save_json({"num_cols": num_cols, "cat_cols": cat_cols, "dropped_cols": drop_cols},
              reports_dir / "feature_columns.json")

    print(f"[OK] Saved model to: {model_path}")
    print(f"[OK] Validation AUC: {auc:.6f}")


if __name__ == "__main__":
    main()
