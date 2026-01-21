
from torch.utils.data import Dataset
from torchvision import transforms
from PIL import Image
import os, glob
from typing import List, Tuple

class FolderChars(Dataset):
    """
    通用中文手写体数据集：文件夹名为类别（字符），文件为图片。
    """
    def __init__(self, root:str, img_size:int=50, train:bool=True):
        self.root = root
        # 扫描类别
        self.classes = sorted([d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))])
        self.class_to_idx = {c:i for i,c in enumerate(self.classes)}
        # 收集所有文件
        self.samples:List[Tuple[str,int]] = []
        for c in self.classes:
            for fp in glob.glob(os.path.join(root, c, "*")):
                if os.path.isfile(fp):
                    self.samples.append((fp, self.class_to_idx[c]))
        # 变换
        aug = [
            transforms.Grayscale(),
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5], std=[0.5]),
        ]
        if train:
            aug.insert(2, transforms.RandomAffine(degrees=10, translate=(0.05,0.05), scale=(0.9,1.1)))
        self.tf = transforms.Compose(aug)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        fp, label = self.samples[idx]
        img = Image.open(fp).convert("L")
        img = self.tf(img)
        return img, label
