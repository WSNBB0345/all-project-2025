
# Diabetes Classification

## 项目概述
本项目通过机器学习算法对糖尿病数据集进行分类，并比较不同分类算法的效果。包含KNN（自己实现与sklearn实现）、决策树、支持向量机、朴素贝叶斯和神经网络等多种分类算法。

## 项目结构
- `data/`: 存放数据文件（`diabetes.csv`）。
- `src/`: 包含所有Python代码。
  - `preprocess.py`: 数据预处理（加载、分割、标准化）。
  - `knn_classifier.py`: 自定义KNN分类器。
  - `comparison_classifiers.py`: 使用sklearn实现并比较不同分类器。
- `requirements.txt`: 项目依赖库。
- `README.md`: 项目说明。

## 安装依赖
使用以下命令安装所需的依赖：
```bash
pip install -r requirements.txt
```

## 运行代码
运行`comparison_classifiers.py`文件来进行实验并查看结果：
```bash
python src/comparison_classifiers.py
```
