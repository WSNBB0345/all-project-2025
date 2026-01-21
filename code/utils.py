from pathlib import Path
from typing import Dict, List

import torch
import matplotlib.pyplot as plt
from torchvision.utils import make_grid, save_image

def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)

@torch.no_grad()
def save_samples_grid(G, fixed_z: torch.Tensor, out_path: str, nrow: int = 8) -> None:
    G.eval()
    fake = G(fixed_z)
    fake = (fake + 1.0) / 2.0
    grid = make_grid(fake, nrow=nrow, padding=2, normalize=False)
    save_image(grid, out_path)

def save_loss_curve(loss_history: Dict[str, List[float]], out_path: str) -> None:
    plt.figure()
    if "D" in loss_history:
        plt.plot(loss_history["D"], label="D loss")
    if "G" in loss_history:
        plt.plot(loss_history["G"], label="G loss")
    plt.xlabel("Iteration")
    plt.ylabel("Loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()

def save_checkpoint(state: dict, out_path: str) -> None:
    torch.save(state, out_path)

def get_device(user_device: str = "auto") -> torch.device:
    if user_device == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(user_device)
