import argparse, os, random, time, csv
from typing import Tuple, List

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from tqdm import tqdm

import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay

from models.cnn import SmallCifarCNN

CIFAR10_CLASSES = ["airplane","automobile","bird","cat","deer","dog","frog","horse","ship","truck"]

def set_seed(seed: int = 42):
    random.seed(seed); np.random.seed(seed)
    torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

def build_loaders(data_root: str, batch_size: int, num_workers: int) -> Tuple[DataLoader, DataLoader]:
    MEAN=(0.4914,0.4822,0.4465); STD=(0.2023,0.1994,0.2010)
    train_tf = transforms.Compose([
        transforms.RandomCrop(32, padding=4),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])
    test_tf = transforms.Compose([transforms.ToTensor(), transforms.Normalize(MEAN, STD)])
    train_set = datasets.CIFAR10(root=data_root, train=True, download=True, transform=train_tf)
    test_set  = datasets.CIFAR10(root=data_root, train=False, download=True, transform=test_tf)
    train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True,  num_workers=num_workers, pin_memory=True)
    test_loader  = DataLoader(test_set,  batch_size=batch_size, shuffle=False, num_workers=num_workers, pin_memory=True)
    return train_loader, test_loader

@torch.no_grad()
def evaluate_basic(model, loader, device):
    model.eval()
    correct, total = 0, 0
    num_classes = 10
    cls_correct = [0]*num_classes
    cls_total = [0]*num_classes
    all_preds, all_labels = [], []

    for images, labels in loader:
        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        logits = model(images)
        preds = logits.argmax(dim=1)
        correct += (preds == labels).sum().item(); total += labels.size(0)
        for i in range(labels.size(0)):
            cls_total[labels[i].item()] += 1
            if preds[i].item() == labels[i].item():
                cls_correct[labels[i].item()] += 1
        all_preds.extend(preds.cpu().tolist())
        all_labels.extend(labels.cpu().tolist())

    acc = correct / total * 100.0
    per_class = [ (c / t * 100.0 if t>0 else 0.0) for c, t in zip(cls_correct, cls_total) ]
    return acc, per_class, np.array(all_labels), np.array(all_preds)

def save_training_curves(runs_dir: str, epochs: List[int], train_losses: List[float], test_accs: List[float], lrs: List[float]):
    os.makedirs(runs_dir, exist_ok=True)
    # CSV
    with open(os.path.join(runs_dir, "training_metrics.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["epoch","train_loss","test_acc","lr"])
        for e, l, a, lr in zip(epochs, train_losses, test_accs, lrs):
            w.writerow([e, l, a, lr])
    # Loss plot
    plt.figure(); plt.plot(epochs, train_losses, marker="o")
    plt.title("Training Loss"); plt.xlabel("Epoch"); plt.ylabel("Loss"); plt.grid(True, linestyle="--", alpha=0.4)
    plt.savefig(os.path.join(runs_dir, "loss_curve.png"), dpi=160, bbox_inches="tight"); plt.close()
    # Acc plot
    plt.figure(); plt.plot(epochs, test_accs, marker="o")
    plt.title("Test Accuracy (%)"); plt.xlabel("Epoch"); plt.ylabel("Accuracy (%)"); plt.grid(True, linestyle="--", alpha=0.4)
    plt.savefig(os.path.join(runs_dir, "accuracy_curve.png"), dpi=160, bbox_inches="tight"); plt.close()
    # LR plot
    plt.figure(); plt.plot(epochs, lrs, marker="o")
    plt.title("Learning Rate"); plt.xlabel("Epoch"); plt.ylabel("LR"); plt.grid(True, linestyle="--", alpha=0.4)
    plt.savefig(os.path.join(runs_dir, "lr_curve.png"), dpi=160, bbox_inches="tight"); plt.close()

def save_confusion_and_report(runs_dir: str, labels: np.ndarray, preds: np.ndarray):
    os.makedirs(runs_dir, exist_ok=True)
    # Report
    report = classification_report(labels, preds, target_names=CIFAR10_CLASSES, digits=4)
    with open(os.path.join(runs_dir, "classification_report.txt"), "w", encoding="utf-8") as f:
        f.write(report)
    print("== Classification Report ==\n" + report)
    # Confusion matrix
    cm = confusion_matrix(labels, preds, labels=list(range(10)))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=CIFAR10_CLASSES)
    fig, ax = plt.subplots(figsize=(8,8))
    disp.plot(ax=ax, xticks_rotation=45, values_format="d", colorbar=False)
    ax.set_title("CIFAR-10 Confusion Matrix")
    fig.tight_layout()
    fig.savefig(os.path.join(runs_dir, "confusion_matrix.png"), dpi=200)
    plt.close(fig)

def save_topk_mistakes_grid(runs_dir: str, loader: DataLoader, model: nn.Module, device, k: int = 36):
    import math, torch
    MEAN=torch.tensor([0.4914,0.4822,0.4465]).view(3,1,1); STD=torch.tensor([0.2023,0.1994,0.2010]).view(3,1,1)
    def denorm(img): return torch.clamp(img*STD + MEAN, 0, 1)

    mistakes = []
    model.eval()
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device, non_blocking=True)
            logits = model(x)
            pred = logits.argmax(1).cpu()
            wrong = pred.ne(y)
            for i in torch.nonzero(wrong).squeeze(1).tolist():
                mistakes.append((x.cpu()[i], int(y[i]), int(pred[i])))
            if len(mistakes) >= k:
                break
    k = min(k, len(mistakes))
    if k == 0: return
    cols = int(math.sqrt(k)); rows = int(math.ceil(k/cols))

    fig, axes = plt.subplots(rows, cols, figsize=(cols*2, rows*2))
    axes = np.array(axes).reshape(rows, cols)
    for idx in range(rows*cols):
        ax = axes[idx//cols, idx%cols]; ax.axis("off")
        if idx < k:
            img, gt, pd = mistakes[idx]
            ax.imshow(denorm(img).permute(1,2,0))
            ax.set_title(f"GT:{CIFAR10_CLASSES[gt]}  PD:{CIFAR10_CLASSES[pd]}", fontsize=8)
    fig.suptitle("Top-K Misclassifications", y=0.98)
    fig.tight_layout()
    os.makedirs(runs_dir, exist_ok=True)
    fig.savefig(os.path.join(runs_dir, "top_k_mistakes.png"), dpi=200)
    plt.close(fig)

def train_one_epoch(model, loader, criterion, optimizer, device, scaler=None):
    model.train(); running_loss = 0.0
    for images, labels in tqdm(loader, desc="Train", leave=False):
        images = images.to(device, non_blocking=True); labels = labels.to(device, non_blocking=True)
        optimizer.zero_grad(set_to_none=True)
        if scaler is not None:
            with torch.autocast(device_type=device.type, dtype=torch.float16):
                logits = model(images); loss = criterion(logits, labels)
            scaler.scale(loss).backward(); scaler.step(optimizer); scaler.update()
        else:
            logits = model(images); loss = criterion(logits, labels)
            loss.backward(); optimizer.step()
        running_loss += loss.item() * labels.size(0)
    return running_loss / len(loader.dataset)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=str, default="./data")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=0.1)
    parser.add_argument("--weight-decay", type=float, default=5e-4)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--mixed-precision", action="store_true")
    parser.add_argument("--eval", action="store_true")
    parser.add_argument("--ckpt", type=str, default="runs/best.pt")
    parser.add_argument("--plot-curves", action="store_true", help="save loss/acc/lr curves and CSV")
    parser.add_argument("--save-mistakes", type=int, default=0, help="save a grid of top-K misclassified images during eval (0=off)")
    args = parser.parse_args()

    os.makedirs("runs", exist_ok=True)
    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"🔧 Using device: {device}")

    train_loader, test_loader = build_loaders(args.data_root, args.batch_size, args.num_workers)

    model = SmallCifarCNN(num_classes=10).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.SGD(model.parameters(), lr=args.lr, momentum=0.9, weight_decay=args.weight_decay, nesterov=True)
    scheduler = CosineAnnealingLR(optimizer, T_max=args.epochs)
    scaler = torch.cuda.amp.GradScaler(enabled=args.mixed_precision)

    if args.eval and os.path.isfile(args.ckpt):
        model.load_state_dict(torch.load(args.ckpt, map_location=device))
        acc, per_class, labels, preds = evaluate_basic(model, test_loader, device)
        print(f"[Eval] Accuracy: {acc:.2f}%")
        for i, a in enumerate(per_class):
            print(f"  {i:02d}-{CIFAR10_CLASSES[i]}: {a:.2f}%")
        save_confusion_and_report("runs", labels, preds)
        if args.save_mistakes > 0:
            save_topk_mistakes_grid("runs", test_loader, model, device, k=args.save_mistakes)
        return

    epochs = []; train_losses = []; test_accs = []; lrs = []
    best_acc = -1.0; start_time = time.time()

    for epoch in range(1, args.epochs+1):
        train_loss = train_one_epoch(model, train_loader, criterion, optimizer, device, scaler)
        acc, _, _, _ = evaluate_basic(model, test_loader, device)
        scheduler.step()

        epochs.append(epoch); train_losses.append(train_loss); test_accs.append(acc); lrs.append(scheduler.get_last_lr()[0])
        print(f"Epoch {epoch:02d}/{args.epochs} | TrainLoss {train_loss:.4f} | TestAcc {acc:.2f}% | LR {lrs[-1]:.5f}")

        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), args.ckpt)

    elapsed = (time.time() - start_time) / 60.0
    print(f"✅ Done. BestAcc: {best_acc:.2f}% | time: {elapsed:.1f} min | ckpt: {args.ckpt}")

    if args.plot_curves:
        save_training_curves("runs", epochs, train_losses, test_accs, lrs)


if __name__ == "__main__":1
main()
  