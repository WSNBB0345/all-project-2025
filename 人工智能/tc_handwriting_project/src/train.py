import argparse, os, json, csv
from pathlib import Path

import torch
torch.backends.cudnn.benchmark = True
from torch.utils.data import DataLoader, random_split
from torch import nn
from torch.optim import AdamW
from tqdm import tqdm

from dataset import FolderChars
from model import SmallCNN
from utils import set_seed, save_curves, ensure_chinese_font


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
    ap.add_argument("--dataset_root", type=str, default=None)
    ap.add_argument("--device", type=str, default=None, help="cuda or cpu (override config)")

    # 关键：resume
    ap.add_argument("--resume", type=str, default=None, help="path to checkpoint (best.pt/last.pt)")
    ap.add_argument("--resume_best", action="store_true", help="resume from {model_dir}/best.pt")
    ap.add_argument("--resume_last", action="store_true", help="resume from {model_dir}/last.pt")
    return ap.parse_args()


def _ensure_parent(path: str):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def _load_ckpt(path: str, device: torch.device):
    ckpt = torch.load(path, map_location=device)
    if not isinstance(ckpt, dict):
        raise RuntimeError(f"Checkpoint 不是 dict，无法 resume: {path}")
    return ckpt


def main():
    args = parse_args()
    cfg = json.load(open(args.config, "r", encoding="utf-8"))
    if args.dataset_root:
        cfg["dataset_root"] = args.dataset_root
    if args.device:
        cfg["device"] = args.device

    # 目录创建
    _ensure_parent(cfg["log_csv"])
    os.makedirs(cfg["model_dir"], exist_ok=True)

    set_seed(cfg["seed"])

    # 数据集
    full = FolderChars(cfg["dataset_root"], img_size=cfg["img_size"], train=True)
    num_val = max(1, int(len(full) * cfg["val_ratio"]))
    num_train = len(full) - num_val
    train_set, val_set = random_split(
        full, [num_train, num_val],
        generator=torch.Generator().manual_seed(cfg["seed"])
    )

    train_loader = DataLoader(
        train_set,
        batch_size=cfg["batch_size"],
        shuffle=True,
        num_workers=cfg["num_workers"],
        pin_memory=True,
        persistent_workers=True,
        prefetch_factor=4,
    )
    val_loader = DataLoader(
        val_set,
        batch_size=cfg["batch_size"],
        shuffle=False,
        num_workers=cfg["num_workers"],
        pin_memory=True
    )

    num_classes = len(full.classes)
    model = SmallCNN(num_classes)

    device = torch.device(cfg["device"] if torch.cuda.is_available() and cfg["device"] == "cuda" else "cpu")
    model.to(device)

    criterion = nn.CrossEntropyLoss()
    optim = AdamW(model.parameters(), lr=cfg["lr"], weight_decay=cfg["weight_decay"])

    # =========================
    # Resume 逻辑
    # =========================
    resume_path = None
    if args.resume:
        resume_path = args.resume
    elif args.resume_best:
        resume_path = os.path.join(cfg["model_dir"], "best.pt")
    elif args.resume_last:
        resume_path = os.path.join(cfg["model_dir"], "last.pt")

    start_epoch = 1
    best_val = 0.0

    if resume_path:
        if not os.path.exists(resume_path):
            raise FileNotFoundError(f"找不到 resume 文件: {resume_path}")

        ckpt = _load_ckpt(resume_path, device=device)

        # 1) model
        if "model" in ckpt:
            model.load_state_dict(ckpt["model"])
        else:
            # 兼容老的只存 state_dict 的情况
            model.load_state_dict(ckpt)

        # 2) optimizer + epoch + best_val（若存在）
        if "optimizer" in ckpt:
            try:
                optim.load_state_dict(ckpt["optimizer"])
            except Exception as e:
                print(f"[WARN] optimizer 状态恢复失败，将使用新 optimizer。原因: {e}")

        if "epoch" in ckpt:
            start_epoch = int(ckpt["epoch"]) + 1

        if "best_val" in ckpt:
            best_val = float(ckpt["best_val"])

        # 3) classes 一致性检查（非常重要）
        if "classes" in ckpt:
            saved_classes = ckpt["classes"]
            if saved_classes != full.classes:
                print("[WARN] 检测到 classes 不一致！这会导致预测标签映射错误。")
                print("       建议：确保 dataset_root 不变且数据类别顺序一致。")
                # 这里不强行覆盖 full.classes，因为 FolderChars 可能依赖它
                # 但我们会把最新的 full.classes 继续保存进 ckpt

        print(f"[RESUME] 从 {resume_path} 恢复训练：start_epoch={start_epoch}, best_val={best_val:.6f}")

    # =========================
    # Log：append 模式（避免覆盖）
    # =========================
    log_exists = os.path.exists(cfg["log_csv"])
    log_mode = "a" if log_exists and start_epoch > 1 else "w"
    with open(cfg["log_csv"], log_mode, newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if log_mode == "w":
            writer.writerow(["epoch", "train_loss", "train_acc", "val_acc"])

        for epoch in range(start_epoch, cfg["epochs"] + 1):
            model.train()
            total_loss, total_correct, total = 0.0, 0, 0
            pbar = tqdm(train_loader, desc=f"Epoch {epoch}/{cfg['epochs']}")

            for x, y in pbar:
                x = x.to(device, non_blocking=True)
                y = y.to(device, non_blocking=True)

                logits = model(x)
                loss = criterion(logits, y)

                optim.zero_grad(set_to_none=True)
                loss.backward()
                optim.step()

                total_loss += loss.item() * x.size(0)
                pred = logits.argmax(dim=1)
                total_correct += (pred == y).sum().item()
                total += x.size(0)
                pbar.set_postfix(loss=total_loss / total, acc=total_correct / total)

            train_loss = total_loss / total
            train_acc = total_correct / total

            # validate
            model.eval()
            val_correct, val_total = 0, 0
            with torch.no_grad():
                for x, y in val_loader:
                    x = x.to(device, non_blocking=True)
                    y = y.to(device, non_blocking=True)
                    pred = model(x).argmax(dim=1)
                    val_correct += (pred == y).sum().item()
                    val_total += x.size(0)
            val_acc = val_correct / val_total if val_total else 0.0

            writer.writerow([epoch, f"{train_loss:.6f}", f"{train_acc:.6f}", f"{val_acc:.6f}"])
            f.flush()

            # 每个 epoch 都保存 last.pt（断点续训用）
            last_path = os.path.join(cfg["model_dir"], "last.pt")
            torch.save(
                {
                    "epoch": epoch,
                    "best_val": best_val,
                    "model": model.state_dict(),
                    "optimizer": optim.state_dict(),
                    "classes": full.classes
                },
                last_path
            )

            # save best
            if val_acc >= best_val:
                best_val = val_acc
                best_path = os.path.join(cfg["model_dir"], "best.pt")
                torch.save(
                    {
                        "epoch": epoch,
                        "best_val": best_val,
                        "model": model.state_dict(),
                        "optimizer": optim.state_dict(),
                        "classes": full.classes
                    },
                    best_path
                )

    save_curves(cfg["log_csv"], os.path.join("logs", "curves.png"))
    ensure_chinese_font()
    print(f"训练完成。最佳验证精度: {best_val:.4f}，best.pt 已保存至 {os.path.join(cfg['model_dir'], 'best.pt')}")


if __name__ == "__main__":
    main()
