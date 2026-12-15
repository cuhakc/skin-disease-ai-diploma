"""Dataset and transforms. Evaluation preprocessing must equal the backend's OnnxEngine.preprocess."""

from pathlib import Path

import pandas as pd
import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms

from .config import CLASSES, IMAGENET_MEAN, IMAGENET_STD


def eval_transform(size: int):
    # Plain square resize of the whole image, bilinear: identical to the server path.
    return transforms.Compose([
        transforms.Resize((size, size), interpolation=transforms.InterpolationMode.BILINEAR),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


def train_transform(size: int):
    return transforms.Compose([
        transforms.RandomResizedCrop(size, scale=(0.6, 1.0), ratio=(0.75, 1.333)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(30),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.15, hue=0.02),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


class SkinDataset(Dataset):
    def __init__(self, split_csv: Path, image_dir: Path, transform):
        self.df = pd.read_csv(split_csv)
        self.image_dir = Path(image_dir)
        self.transform = transform
        self.targets = [CLASSES.index(lbl) for lbl in self.df["label"]]

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, i: int):
        img = Image.open(self.image_dir / f"{self.df.iloc[i]['image_id']}.jpg").convert("RGB")
        return self.transform(img), torch.tensor(self.targets[i])
