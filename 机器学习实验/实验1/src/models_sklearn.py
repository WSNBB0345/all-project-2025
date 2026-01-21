from sklearn.linear_model import LinearRegression, Ridge, Lasso


def sklearn_models():
    """
    返回三个 sklearn 模型实例：
    - 线性回归
    - 岭回归
    - LASSO 回归
    """
    return {
        "sklearn_linear": LinearRegression(),
        "sklearn_ridge": Ridge(alpha=1.0, random_state=42),
        "sklearn_lasso": Lasso(alpha=0.01, max_iter=10000, random_state=42)
    }
