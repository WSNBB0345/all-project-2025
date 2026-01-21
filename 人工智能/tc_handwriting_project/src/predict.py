
import argparse, json, os
import torch
from PIL import Image
from torchvision import transforms
from model import SmallCNN

import sys
from pathlib import Path

def _sanitize_omp_path():
    prefix = os.environ.get("CONDA_PREFIX", "")
    if not prefix:
        return
    libbin = str(Path(prefix) / "Library" / "bin").lower()

    # Remove conda Library\bin from PATH to avoid loading its libiomp5md.dll
    path_items = os.environ.get("PATH", "").split(";")
    new_items = [p for p in path_items if p and p.lower() != libbin]
    os.environ["PATH"] = ";".join(new_items)

_sanitize_omp_path()

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=str, default="config.json")
    ap.add_argument("--img", type=str, required=True, help="path to image file")
    ap.add_argument("--device", type=str, default=None)
    return ap.parse_args()

def main():
    args = parse_args()
    cfg = json.load(open(args.config, "r", encoding="utf-8"))
    if args.device: cfg["device"] = args.device

    ckpt_path = os.path.join(cfg["model_dir"], "best.pt")
    assert os.path.exists(ckpt_path), f"未找到模型: {ckpt_path}，请先训练。"

    checkpoint = torch.load(ckpt_path, map_location="cpu")
    classes = checkpoint["classes"]
    num_classes = len(classes)

    model = SmallCNN(num_classes)
    model.load_state_dict(checkpoint["model"], strict=True)

    device = torch.device(cfg["device"] if torch.cuda.is_available() and cfg["device"]=="cuda" else "cpu")
    model.to(device).eval()

    assert os.path.exists(args.img), f"图片不存在：{args.img}"
    tf = transforms.Compose([
        transforms.Grayscale(),
        transforms.Resize((cfg["img_size"], cfg["img_size"])),
        transforms.ToTensor(),
        transforms.Normalize([0.5],[0.5])
    ])
    img = Image.open(args.img).convert("L")
    x = tf(img).unsqueeze(0).to(device)

    with torch.no_grad():
        logits = model(x)
        prob = torch.softmax(logits, dim=1)[0]
        pred_idx = int(prob.argmax().item())
        pred_char = classes[pred_idx]
        pred_prob = float(prob[pred_idx].item())

    print(f"预测字符: {pred_char} | 置信度: {pred_prob:.4f}")

if __name__ == "__main__":
    main()
