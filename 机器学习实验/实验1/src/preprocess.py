import pandas as pd
import numpy as np
from sklearn.preprocessing import OneHotEncoder


def load_and_preprocess(csv_path):
    """
    加载 abalone 数据集并完成预处理：
    1）Sex 离散特征 -> One-Hot 连续特征
    2）NaN 填充为该列均值
    3）用 3σ 原则截断异常值
    返回：
        X: 特征矩阵 (前 8 个特征经过编码后的结果)
        y: 标签 Rings
    """
    df = pd.read_csv(csv_path)

    # ---- 1. 离散特征 Sex -> One-Hot 编码 ----
    # 原始特征是：Sex, Length, Diameter, Height, Whole weight,
    #            Shucked weight, Viscera weight, Shell weight, Rings
    # 这里把 Sex 编码成 3 维，然后再拼回去
    encoder = OneHotEncoder(sparse_output=False)
    sex_encoded = encoder.fit_transform(df[['Sex']])
    sex_df = pd.DataFrame(sex_encoded,
                          columns=[f"Sex_{c}" for c in encoder.categories_[0]])

    # 丢掉原始 Sex 列，拼接 One-Hot 后的连续特征
    df = pd.concat([sex_df, df.drop(columns=['Sex'])], axis=1)

    # ---- 2. NaN 处理：用均值填充数值列 ----
    # 一般 abalone 数据集没有 NaN，但我们按要求做一遍
    numeric_cols = df.columns  # 现在全是数值列
    df[numeric_cols] = df[numeric_cols].apply(
        lambda col: col.fillna(col.mean())
    )

    # ---- 3. 异常值处理：用 3σ 原则做 clip ----
    for col in numeric_cols:
        mean = df[col].mean()
        std = df[col].std()
        df[col] = df[col].clip(mean - 3 * std, mean + 3 * std)

    # ---- 4. 拆分特征与标签 ----
    X = df.drop(columns=['Rings']).values   # 前 8 个特征（经过编码）
    y = df['Rings'].values

    return X, y
