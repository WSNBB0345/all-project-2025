# K-Means 聚类实验工程（可直接运行）

本工程用于完成《聚类分析》实验：对 `kmeans.csv`（两维特征 x,y）实现 **K-Means（自行编程）**，并提供 **簇数 k 的确定方法**，以及与第三方库结果的对比（可选）。实验要求来自《实验指导书3-聚类》。 

## 1. 环境要求
- Python 3.9+（推荐 3.10/3.11）
- 依赖见 `requirements.txt`

安装依赖：
```bash
pip install -r requirements.txt
```

## 2. 一键运行（自动选 k）
在项目根目录执行：
```bash
python -m src.main --data data/kmeans.csv --k auto --k-min 2 --k-max 10 --select silhouette --init kmeans++ --n-init 10
```

运行完成后会在 `outputs/` 生成：
- `summary.json`：包含选出的 k、SSE、轮廓系数等
- `elbow.png`：k-SSE 曲线（肘部图）
- `clusters.png`：聚类散点图

## 3. 指定 k 运行
例如 k=3：
```bash
python -m src.main --data data/kmeans.csv --k 3 --init random --seed 42
```

## 4. 选择 k 的方法
- `--select silhouette`：最大化平均轮廓系数（默认推荐）
- `--select elbow`：肘部法（用“端点连线最大偏距”自动找拐点）

示例（肘部法）：
```bash
python -m src.main --data data/kmeans.csv --k auto --k-min 2 --k-max 12 --select elbow
```

## 5. 与 sklearn 对比（可选）
如需对比第三方库（不影响你“自行实现”的要求），先安装：
```bash
pip install scikit-learn
```
然后：
```bash
python -m src.main --data data/kmeans.csv --k 3 --compare-sklearn
```

## 6. 工程结构
```
kmeans_cluster_project/
  data/                 # 数据集
  src/                  # 代码（自实现 K-Means + 指标 + 选k）
  outputs/              # 运行输出（图片+json）
  report/               # 实验报告写作提纲（可直接复制）
```

## 7. 常见问题
- **结果每次不一样**：K-Means 对初始质心敏感；可设置 `--seed` 或增大 `--n-init`。
- **k 选取差异**：肘部法和轮廓系数法对不同数据分布的偏好不同，可在报告中对比讨论。
