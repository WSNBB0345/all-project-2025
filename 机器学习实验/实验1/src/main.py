import os
import numpy as np
from sklearn.model_selection import train_test_split

from preprocess import load_and_preprocess
from linear_regression import MyLinearRegression
from ridge_regression import MyRidgeRegression
from models_sklearn import sklearn_models
from evaluate import mse, mae, rmse, r2


# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "abalone.csv")
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def run():
    # 1. 加载数据 + 预处理
    X, y = load_and_preprocess(DATA_PATH)
    total = len(X)

    # 2. 严格按实验要求：训练集 : 验证集 = 3 : 1
    #    验证集比例应该是 1/4 = 0.25
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.25, random_state=42
    )

    print("数据集划分：")
    print(f"  数据总量: {total}")
    print(f"  训练集数量: {len(X_train)} (占 {len(X_train)/total:.2%})")
    print(f"  验证集数量: {len(X_val)} (占 {len(X_val)/total:.2%})")
    print("  （严格符合实验要求：训练集 75%，验证集 25%）\n")

    results = {}

    # ------------------ ① 自己实现：线性回归 ------------------
    model = MyLinearRegression().fit(X_train, y_train)
    pred = model.predict(X_val)
    results["MyLinearRegression"] = {
        "MSE": mse(y_val, pred),
        "MAE": mae(y_val, pred),
        "RMSE": rmse(y_val, pred),
        "R2": r2(y_val, pred)
    }

    # ------------------ ② 自己实现：岭回归 ------------------
    model = MyRidgeRegression(alpha=1.0).fit(X_train, y_train)
    pred = model.predict(X_val)
    results["MyRidge(alpha=1.0)"] = {
        "MSE": mse(y_val, pred),
        "MAE": mae(y_val, pred),
        "RMSE": rmse(y_val, pred),
        "R2": r2(y_val, pred)
    }

    # ------------------ ③④⑤ sklearn 实现 ------------------
    for name, model in sklearn_models().items():
        model.fit(X_train, y_train)
        pred = model.predict(X_val)
        results[name] = {
            "MSE": mse(y_val, pred),
            "MAE": mae(y_val, pred),
            "RMSE": rmse(y_val, pred),
            "R2": r2(y_val, pred)
        }

    # 结果写入文件
    metrics_path = os.path.join(RESULTS_DIR, "metrics.txt")
    with open(metrics_path, "w", encoding="utf-8") as f:
        for name, m in results.items():
            line = (
                f"{name}: "
                f"MSE={m['MSE']:.4f}, "
                f"MAE={m['MAE']:.4f}, "
                f"RMSE={m['RMSE']:.4f}, "
                f"R2={m['R2']:.4f}"
            )
            print(line)
            f.write(line + "\n")

    print(f"\n✅ 模型评估完成，结果已写入：{metrics_path}")


if __name__ == "__main__":
    run()
