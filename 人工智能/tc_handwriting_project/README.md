
# TC Handwriting Recognition (PyTorch)

可直接运行的中文手写体识别工程。数据集采用**文件夹即类别**的通用布局：

```
datasets/
  your_dataset/
    字A/
      img001.png
      img002.png
      ...
    字B/
      ...
```

> 已内置参数：IMG_SIZE=50, BATCH_SIZE=256, EPOCHS=80, LR=1e-3, VAL_RATIO=0.2, NUM_WORKERS=4, SEED=42。可在 `config.json` 修改。

## 1. 环境准备
```bash
conda create -n tc_handwriting python=3.10 -y
conda activate tc_handwriting
pip install -r requirements.txt
```

若需**正确显示繁体字并消除 Matplotlib 字体警告**，请安装并配置字体（方案A，推荐其一）：  
- Windows：安装 *微软正黑体*（Microsoft JhengHei）；  
- 跨平台：安装 *思源黑体*（Noto Sans CJK / Source Han Sans）。

## 2. 数据准备
将你的数据集放到 `datasets/your_dataset`，并在 `config.json` 将 `dataset_root` 改为该路径。图像可以是 PNG/JPG，程序会统一转为灰度和 50×50。
若你使用 GitHub 的 `Traditional-Chinese-Handwriting-Dataset`，把类别文件夹按其标签名放进来即可。

## 3. 训练
```bash
python src/train.py --config config.json
```
- 模型 checkpoint 保存在 `models/best.pt`。  
- 训练日志（loss/acc）保存在 `logs/train_log.csv` 并自动绘图到 `logs/curves.png`。

## 4. 推理（单张图片）
```bash
python src/predict.py --config config.json --img /path/to/your_image.png
```
输出：预测类别（字符）与对应 softmax 概率。

## 5. 速度为何较快？
- 输入尺寸小（50×50）+ 简洁 CNN（约几十万参数）；
- DataLoader 顺序/缓存与较大的 batch size（256）；
- 若使用 GPU（CUDA），吞吐更高。你可通过 `--device cpu` 切到 CPU 对比。

## 6. 常见问题
- **FileNotFoundError**：请确认传入 `--img` 的绝对/相对路径存在。  
- **类别少/样本少导致过拟合**：增加数据增强（已内置）、使用 `--weight_decay 1e-4`。  
- **显存不足**：降低 `batch_size`，如 `64`。

## 7. LICENSE
仅用于教学与研究目的。


## 数据整理（ImageFolder）
如原始数据是平铺的一层图片（例如 `data/cleaned_data(50_50)`），先运行：
```bash
# 复制整理（保留原始）
python -m src.tools.organize_dataset --src "你的原始图片目录" --out "data/cleaned_data_imgfolder"
# 或移动整理
python -m src.tools.organize_dataset --src "你的原始图片目录" --out "data/cleaned_data_imgfolder" --move
```
若不传 `--src/--out`，脚本默认从项目根目录的 `data/cleaned_data(50_50)` 读取，输出到 `data/cleaned_data_imgfolder`。  
整理后，`config.json` 的 `dataset_root` 已默认指向 `data/cleaned_data_imgfolder`，可直接训练：
```bash
python src/train.py --config config.json
```
