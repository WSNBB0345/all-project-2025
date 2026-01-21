
import random, os
import numpy as np
import torch
from matplotlib import pyplot as plt
from matplotlib import font_manager as fm

def set_seed(seed:int=42):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)

def ensure_chinese_font():
    """
    方案A：优先设置 微软正黑体 / 思源黑体，彻底消除中文告警并正确显示。
    """
    preferred = [
        "Microsoft JhengHei",     # 微软正黑体，Windows
        "Microsoft JhengHei UI",
        "Noto Sans CJK SC",       # 思源黑体（简中）
        "Noto Sans CJK TC",       # 思源黑体（繁中）
        "Source Han Sans CN",     # 思源黑体
        "Source Han Sans TC",
        "SimHei", "MS Gothic"
    ]
    installed = {f.name for f in fm.fontManager.ttflist}
    chosen = None
    for name in preferred:
        if name in installed:
            chosen = name; break
    if chosen:
        plt.rcParams["font.sans-serif"] = [chosen]
        plt.rcParams["axes.unicode_minus"] = False
    return chosen

def save_curves(csv_path:str, out_png:str):
    if not os.path.exists(csv_path):
        return
    import csv
    epoch, train_loss, train_acc, val_acc = [], [], [], []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            epoch.append(int(r["epoch"]))
            train_loss.append(float(r["train_loss"]))
            train_acc.append(float(r["train_acc"]))
            val_acc.append(float(r["val_acc"]))
    ensure_chinese_font()
    import matplotlib.pyplot as plt
    plt.figure(figsize=(14,5))
    # loss
    plt.subplot(1,2,1)
    plt.plot(epoch, train_loss, marker="o", label="Train Loss")
    plt.title("Training Loss"); plt.legend()
    # acc
    plt.subplot(1,2,2)
    plt.plot(epoch, train_acc, marker="o", label="Train Acc")
    plt.plot(epoch, val_acc, marker="s", label="Val Acc")
    plt.title("Accuracy"); plt.legend()
    plt.tight_layout(); plt.savefig(out_png, dpi=180)
