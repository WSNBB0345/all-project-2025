import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge, Lasso

from preprocess import load_and_preprocess
from evaluate import mse

# 项目路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "abalone.csv")
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
PLOTS_DIR = os.path.join(RESULTS_DIR, "plots")

os.makedirs(PLOTS_DIR, exist_ok=True)


def param_alpha_study():
    X, y = load_and_preprocess(DATA_PATH)
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.25, random_state=42
    )

    # 在对数尺度上选取一系列 alpha
    alphas = np.logspace(-3, 3, 20)

    ridge_mse = []
    lasso_mse = []

    for a in alphas:
        # Ridge
        ridge = Ridge(alpha=a, random_state=42)
        ridge.fit(X_train, y_train)
        pred_ridge = ridge.predict(X_val)
        ridge_mse.append(mse(y_val, pred_ridge))

        # LASSO
        lasso = Lasso(alpha=a, max_iter=10000, random_state=42)
        lasso.fit(X_train, y_train)
        pred_lasso = lasso.predict(X_val)
        lasso_mse.append(mse(y_val, pred_lasso))

    # ---- Ridge 曲线 ----
    plt.figure()
    plt.semilogx(alphas, ridge_mse, marker="o")
    plt.xlabel("alpha (log scale)")
    plt.ylabel("MSE on validation set")
    plt.title("Ridge Regression: Effect of alpha on MSE")
    plt.grid(True)
    ridge_fig_path = os.path.join(PLOTS_DIR, "ridge_alpha_mse.png")
    plt.savefig(ridge_fig_path, dpi=300, bbox_inches="tight")

    # ---- LASSO 曲线 ----
    plt.figure()
    plt.semilogx(alphas, lasso_mse, marker="o")
    plt.xlabel("alpha (log scale)")
    plt.ylabel("MSE on validation set")
    plt.title("LASSO Regression: Effect of alpha on MSE")
    plt.grid(True)
    lasso_fig_path = os.path.join(PLOTS_DIR, "lasso_alpha_mse.png")
    plt.savefig(lasso_fig_path, dpi=300, bbox_inches="tight")

    print("✅ 参数分析完成：")
    print("  Ridge 曲线：", ridge_fig_path)
    print("  LASSO 曲线：", lasso_fig_path)


if __name__ == "__main__":
    param_alpha_study()
