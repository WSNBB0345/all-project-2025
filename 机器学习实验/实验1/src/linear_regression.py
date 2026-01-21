import numpy as np


class MyLinearRegression:
    """
    解析解的普通最小二乘线性回归：
        w = (X^T X)^(-1) X^T y
    """
    def __init__(self):
        self.w = None

    def fit(self, X, y):
        # 添加偏置列
        X_ext = np.hstack([np.ones((X.shape[0], 1)), X])
        # 解析解（用 pinv 防止奇异矩阵）
        self.w = np.linalg.pinv(X_ext.T @ X_ext) @ X_ext.T @ y
        return self

    def predict(self, X):
        X_ext = np.hstack([np.ones((X.shape[0], 1)), X])
        return X_ext @ self.w
