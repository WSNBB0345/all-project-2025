
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import load
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance

TARGET_COL = "isDefault"
ID_CANDIDATES = ["id", "loan_id", "user_id"]


def _infer_id_col(df: pd.DataFrame) -> str | None:
    for c in ID_CANDIDATES:
        if c in df.columns:
            return c
    return None


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train_path", type=str, required=True)
    ap.add_argument("--model_path", type=str, required=True)
    ap.add_argument("--out_dir", type=str, default="outputs/reports")
    ap.add_argument("--test_size", type=float, default=0.2)
    ap.add_argument("--random_state", type=int, default=42)
    ap.add_argument("--max_rows", type=int, default=None)
    ap.add_argument("--n_repeats", type=int, default=5)
    ap.add_argument("--pi_rows", type=int, default=5000)   # permutation importance sampling rows
    ap.add_argument("--pi_jobs", type=int, default=1)      # permutation importance n_jobs

    return ap.parse_args()


def main():
    args = parse_args()
    train_path = Path(args.train_path)
    model_path = Path(args.model_path)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(train_path, nrows=args.max_rows)
    if TARGET_COL not in df.columns:
        raise ValueError(f"Target column '{TARGET_COL}' not found.")

    y = df[TARGET_COL].astype(int).values
    X = df.drop(columns=[TARGET_COL])

    id_col = _infer_id_col(X)
    if id_col is not None:
        X = X.drop(columns=[id_col])

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=args.test_size, random_state=args.random_state, stratify=y
    )

    model = load(model_path)

    n_sample = min(5000, len(X_val))  # you can change 5000 -> 10000 if memory allows
    X_pi = X_val.sample(n=n_sample, random_state=args.random_state).copy()
    y_val_s = pd.Series(y_val, index=X_val.index)   # 关键：给 y_val 补上同样的 index
    y_pi = y_val_s.loc[X_pi.index].values


    # cast numeric cols to float32 (safe; categorical/object stays)
    for c in X_pi.columns:
        if pd.api.types.is_numeric_dtype(X_pi[c]):
            X_pi[c] = X_pi[c].astype(np.float32)

    r = permutation_importance(
        model, X_pi, y_pi,
        scoring="roc_auc",
        n_repeats=min(args.n_repeats, 3),  # cap repeats to reduce runtime/memory
        random_state=args.random_state,
        n_jobs=1,  # critical: avoid process copies
    )

    perm_df = pd.DataFrame({
        "feature": X_pi.columns,
        "importance_mean": r.importances_mean,
        "importance_std": r.importances_std,
    }).sort_values("importance_mean", ascending=False)
    
    perm_df = pd.DataFrame({
        "feature": X_val.columns,
        "importance_mean": r.importances_mean,
        "importance_std": r.importances_std,
    }).sort_values("importance_mean", ascending=False)
    perm_df.to_csv(out_dir / "feature_importance_permutation.csv", index=False, encoding="utf-8")

    # Model-based importance if possible (after preprocessing)
    model_imp_path = out_dir / "feature_importance_model.csv"
    try:
        pipe = model
        pre = pipe.named_steps["preprocess"]
        est = pipe.named_steps["model"]

        # Get feature names after preprocessing (sklearn 1.0+)
        feat_names = pre.get_feature_names_out()
        imp = None
        if hasattr(est, "feature_importances_"):
            imp = est.feature_importances_
        elif hasattr(est, "coef_"):
            imp = np.abs(est.coef_).ravel()

        if imp is not None and len(imp) == len(feat_names):
            df_imp = pd.DataFrame({"feature_transformed": feat_names, "importance": imp})
            df_imp = df_imp.sort_values("importance", ascending=False)
            df_imp.to_csv(model_imp_path, index=False, encoding="utf-8")
        else:
            # Write a placeholder with explanation
            pd.DataFrame({"note": ["Model does not expose native importance. Use permutation result instead."]}) \
              .to_csv(model_imp_path, index=False, encoding="utf-8")
    except Exception as e:
        pd.DataFrame({"error": [repr(e)], "note": ["Failed to compute model-based importance; use permutation result."]}) \
          .to_csv(model_imp_path, index=False, encoding="utf-8")

    print(f"[OK] Wrote: {perm_df.shape[0]} permutation importances -> {out_dir / 'feature_importance_permutation.csv'}")
    print(f"[OK] Wrote: model-based importance -> {model_imp_path}")


if __name__ == "__main__":
    main()
