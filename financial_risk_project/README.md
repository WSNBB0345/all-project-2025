# 综合实验：金融风险预测（天池 531830）

本工程用于完成《机器学习与数据挖掘》综合实验：基于贷款申请人信息预测是否违约（金融风险预测）。
你需要先从天池比赛页面下载数据集（train、testA、testB 等），放入 `data/raw/` 目录。

## 1. 环境要求
- Python 3.9+（建议 3.10/3.11）
- 依赖：见 `requirements.txt`

安装：
```bash
pip install -r requirements.txt
```

## 2. 数据准备（你手动下载）
将下载得到的 CSV 放到 `data/raw/`：
- `train.csv`（包含标签列 `isDefault`）
- `testA.csv`（无标签）
- （可选）`testB.csv`（无标签）

> 数据来源（实验指导书）：https://tianchi.aliyun.com/competition/entrance/531830/information

## 3. 一键训练与预测
### 3.1 训练（并自动保存模型）
```bash
python -m src.train --train_path data/raw/train.csv --out_dir outputs/models
```

训练完成会输出：
- `outputs/models/model.joblib`：模型文件
- `outputs/reports/metrics.json`：AUC 等指标
- `outputs/reports/feature_columns.json`：最终特征列

### 3.2 对测试集预测并生成提交文件
```bash
python -m src.predict --model_path outputs/models/model.joblib --test_path data/raw/testA.csv --out_path outputs/preds/submit_testA.csv
```

生成的 `submit_testA.csv` 默认格式：
- `id`：样本 id（若数据中存在 `id` 列则复用；否则自动生成 0..N-1）
- `isDefault`：违约概率（0~1）

如需预测 testB：
```bash
python -m src.predict --model_path outputs/models/model.joblib --test_path data/raw/testB.csv --out_path outputs/preds/submit_testB.csv
```

## 4. 特征重要性分析
提供两种：
1) **Permutation Importance**（通用、可解释性更强）  
2) **模型自身重要性**（若模型支持）

运行：
```bash
python -m src.feature_importance --train_path data/raw/train.csv --model_path outputs/models/model.joblib --out_dir outputs/reports
```

输出：
- `outputs/reports/feature_importance_permutation.csv`
- `outputs/reports/feature_importance_model.csv`（若可用）

## 5. 目录结构
```
financial_risk_project/
  data/
    raw/                 # 你下载的原始数据
    processed/           # 预处理后的缓存（可选）
  outputs/
    models/              # 训练出的模型
    preds/               # 预测与提交文件
    reports/             # 指标、重要性分析等
  src/
    train.py
    predict.py
    feature_importance.py
    utils.py
  requirements.txt
  README.md
```

## 6. 常见问题
- **报错：找不到 `isDefault`**：请确认 `train.csv` 是训练集且包含标签列。
- **内存不足**：可在训练命令中增加 `--sample_frac 0.3` 先用 30% 数据跑通流程；或使用 `--max_rows` 读取前 N 行。
- **训练慢**：默认使用 `HistGradientBoostingClassifier`（sklearn 原生的梯度提升树）；如你想用 LightGBM，可参考 `src/train.py` 顶部的可选开关。

