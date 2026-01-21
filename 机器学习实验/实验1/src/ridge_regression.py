import numpy as np


class MyRidgeRegression:
    """
    解析解的岭回归：
        w = (X^T X + alpha * I)^(-1) X^T y
    其中偏置项不惩罚
    """
    def __init__(self, alpha=1.0):
        self.alpha = alpha
        self.w = None

    def fit(self, X, y):
        X_ext = np.hstack([np.ones((X.shape[0], 1)), X])
        n_features = X_ext.shape[1]
        I = np.eye(n_features)
        I[0, 0] = 0  # 偏置项不加惩罚

        self.w = np.linalg.pinv(
            X_ext.T @ X_ext + self.alpha * I
        ) @ X_ext.T @ y
        return self

    def predict(self, X):
        X_ext = np.hstack([np.ones((X.shape[0], 1)), X])
        return X_ext @ self.w
