# TextCNN Sentiment Classification (ChnSentiCorp)

一个完整可运行的 **TextCNN** 中文情感分类工程，使用公开数据集 **ChnSentiCorp**（HuggingFace Datasets）。
- 任务：二分类（0=负面，1=正面）
- 框架：TensorFlow Keras
- 特点：字符级向量化（免中文分词）、训练快速、可生成训练曲线与混淆矩阵

## 环境准备
```bash
pip install -r requirements.txt
```

> 如需指定国内镜像，可自行配置 `pip` 源。首次运行时会自动从 HuggingFace 下载数据。

## 一键训练
```bash
python -m src.train --config configs/config.yaml
```
训练过程会自动：
- 加载并切分数据（如原数据无验证集则按 9:1 划分）
- 适配 `TextVectorization`（字符级）
- 训练 TextCNN，并在 `outputs/` 下保存：
  - `textcnn_best.keras`：验证集最优权重（供后续评估）
  - `textvec_savedmodel/`：**可直接对原始中文句子预测**的完整模型（包含向量化层）
  - `train_accuracy.png`, `train_loss.png`：训练曲线
  - `history.json`：训练日志（loss/acc）

## 评估（测试集）
```bash
python -m src.evaluate --config configs/config.yaml --ckpt outputs/textcnn_best.keras
```
输出分类报告与混淆矩阵，并在 `outputs/` 下保存：
- `report.txt`
- `confusion_matrix.png`

## 预测（单句/多句）
使用**完整管线模型**（含 TextVectorization）：
```bash
python -m src.predict --ckpt outputs/textvec_savedmodel "服务很好，体验不错" "隔音太差了"
```

也可以从文件逐行读取（UTF-8，每行一句），示例：
```bash
python -m src.predict --ckpt outputs/textvec_savedmodel --file examples.txt
```

## 目录结构
```
textcnn_chnsenticorp/
├─ configs/
│  └─ config.yaml
├─ outputs/                  # 训练/评估输出目录
├─ scripts/
│  └─ run_train.sh
├─ src/
│  ├─ data/
│  │  └─ loader.py
│  ├─ models/
│  │  └─ textcnn.py
│  ├─ utils/
│  │  └─ common.py
│  ├─ train.py
│  ├─ evaluate.py
│  └─ predict.py
├─ requirements.txt
└─ README.md
```

## 可调整的关键超参数（见 `configs/config.yaml`）
- `dataset_name`: `lansinuote/ChnSentiCorp`（或 `seamew/ChnSentiCorp`）
- `vocab_size`: 词表规模（字符级）
- `max_len`: 序列最大长度
- `emb_dim`: Embedding 维度
- `filters`: TextCNN 卷积通道数
- `kernel_sizes`: TextCNN 卷积核大小列表
- `dropout`: Dropout 比例
- `dense_units`: 全连接维度
- `lr`: 学习率
- `batch_size`: 批大小
- `epochs`: 训练轮数
- `patience`: 早停耐心

---

如需改为 **BiGRU/DPCNN/BERT 微调**，在当前工程基础上非常容易拓展。
