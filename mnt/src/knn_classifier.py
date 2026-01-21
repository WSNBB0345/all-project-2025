# knn_classifier.py
import numpy as np
from collections import Counter

class KNN:
    def __init__(self, k=5):
        self.k = k

    def fit(self, X_train, y_train):
        self.X_train = X_train
        self.y_train = y_train

    def predict(self, X_test):
        predictions = [self._predict(x) for x in X_test]
        return np.array(predictions)

    def _predict(self, x):
        # 计算每个测试样本到训练集样本的距离
        distances = [np.linalg.norm(x - x_train) for x_train in self.X_train]
        # 获取k个最邻近的样本的索引
        k_indices = np.argsort(distances)[:self.k]
        # 强制确保k_indices中的值是整数
        k_indices = k_indices.astype(int)  # 将索引转换为整数
        # 获取k个最邻近的标签
        k_nearest_labels = [self.y_train.iloc[i] for i in k_indices]  # 使用.iloc来保证通过索引访问
        # 返回出现次数最多的标签
        most_common = Counter(k_nearest_labels).most_common(1)
        return most_common[0][0]
