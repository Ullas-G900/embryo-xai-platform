import os
import glob
from PIL import Image
import torch
from torch.utils.data import Dataset
import torchvision.transforms as transforms

def get_transforms():
    return transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

class EmbryoSequenceDataset(Dataset):
    def __init__(self, root_dir, seq_len=5, transform=None):
        self.root_dir = root_dir
        self.seq_len = seq_len
        self.transform = transform or get_transforms()
        self.classes = sorted([d for d in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, d))])
        self.class_to_idx = {cls_name: i for i, cls_name in enumerate(self.classes)}
        self.samples = []

        for cls_name in self.classes:
            cls_dir = os.path.join(root_dir, cls_name)
            for seq_folder in sorted(os.listdir(cls_dir)):
                seq_path = os.path.join(cls_dir, seq_folder)
                if os.path.isdir(seq_path):
                    frames = sorted(glob.glob(os.path.join(seq_path, "*.*")))
                    if len(frames) >= seq_len:
                        self.samples.append((frames[:seq_len], self.class_to_idx[cls_name]))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        frame_paths, label = self.samples[idx]
        tensors = [self.transform(Image.open(fp).convert("RGB")) for fp in frame_paths]
        return torch.stack(tensors, dim=0), label
