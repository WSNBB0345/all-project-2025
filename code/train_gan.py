import os
# Windows/Conda OpenMP duplicate runtime workaround
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import argparse
from pathlib import Path

import torch
import torch.nn as nn
from torch.optim import Adam
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from tqdm import tqdm

from models import GeneratorCIFAR10, DiscriminatorCIFAR10, weights_init_dcgan
from utils import ensure_dir, save_samples_grid, save_loss_curve, save_checkpoint, get_device

def parse_args():
    ap = argparse.ArgumentParser(description="DCGAN on CIFAR-10 (PyTorch)")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--batch_size", type=int, default=128)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--betas", type=float, nargs=2, default=(0.5, 0.999))
    ap.add_argument("--z_dim", type=int, default=100)
    ap.add_argument("--ngf", type=int, default=64)
    ap.add_argument("--ndf", type=int, default=64)
    ap.add_argument("--data_dir", type=str, default="./data")
    ap.add_argument("--out_dir", type=str, default="./outputs")
    ap.add_argument("--sample_every", type=int, default=1)
    ap.add_argument("--num_workers", type=int, default=2)
    ap.add_argument("--device", type=str, default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--seed", type=int, default=42)
    return ap.parse_args()

def set_seed(seed: int):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.deterministic = False

def main():
    args = parse_args()
    set_seed(args.seed)

    device = get_device(args.device)
    print(f"[Info] Using device: {device}")

    out_dir = Path(args.out_dir)
    samples_dir = out_dir / "samples"
    ckpt_dir = out_dir / "checkpoints"
    curves_dir = out_dir / "curves"
    ensure_dir(str(samples_dir))
    ensure_dir(str(ckpt_dir))
    ensure_dir(str(curves_dir))

    tfm = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
    ])
    train_ds = datasets.CIFAR10(root=args.data_dir, train=True, download=True, transform=tfm)
    train_loader = DataLoader(
        train_ds,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=args.num_workers,
        pin_memory=(device.type == "cuda"),
        drop_last=True
    )

    G = GeneratorCIFAR10(z_dim=args.z_dim, ngf=args.ngf).to(device)
    D = DiscriminatorCIFAR10(ndf=args.ndf).to(device)
    G.apply(weights_init_dcgan)
    D.apply(weights_init_dcgan)

    criterion = nn.BCEWithLogitsLoss()
    opt_G = Adam(G.parameters(), lr=args.lr, betas=tuple(args.betas))
    opt_D = Adam(D.parameters(), lr=args.lr, betas=tuple(args.betas))

    fixed_z = torch.randn(64, args.z_dim, device=device)
    loss_hist = {"D": [], "G": []}

    for epoch in range(1, args.epochs + 1):
        pbar = tqdm(train_loader, desc=f"Epoch {epoch}/{args.epochs}", ncols=100)
        for real, _ in pbar:
            real = real.to(device, non_blocking=True)
            bsz = real.size(0)

            real_y = torch.ones((bsz, 1), device=device)
            fake_y = torch.zeros((bsz, 1), device=device)

            # Train D
            opt_D.zero_grad(set_to_none=True)
            loss_real = criterion(D(real), real_y)

            z = torch.randn(bsz, args.z_dim, device=device)
            fake = G(z).detach()
            loss_fake = criterion(D(fake), fake_y)

            loss_D = loss_real + loss_fake
            loss_D.backward()
            opt_D.step()

            # Train G
            opt_G.zero_grad(set_to_none=True)
            z = torch.randn(bsz, args.z_dim, device=device)
            fake = G(z)
            loss_G = criterion(D(fake), real_y)
            loss_G.backward()
            opt_G.step()

            loss_hist["D"].append(loss_D.item())
            loss_hist["G"].append(loss_G.item())

            pbar.set_postfix({"loss_D": f"{loss_D.item():.4f}", "loss_G": f"{loss_G.item():.4f}"})

        if epoch % args.sample_every == 0:
            save_samples_grid(G, fixed_z, str(samples_dir / f"samples_epoch_{epoch:03d}.png"), nrow=8)

        save_checkpoint({
            "epoch": epoch,
            "G_state": G.state_dict(),
            "D_state": D.state_dict(),
            "opt_G": opt_G.state_dict(),
            "opt_D": opt_D.state_dict(),
            "args": vars(args),
        }, str(ckpt_dir / f"dcgan_cifar10_epoch_{epoch:03d}.pth"))

        save_loss_curve(loss_hist, str(curves_dir / "loss_curve.png"))

    print("\n[Done] Training finished.")
    print(f"Samples:     {samples_dir}")
    print(f"Curves:      {curves_dir}")
    print(f"Checkpoints: {ckpt_dir}")

if __name__ == "__main__":
    main()
