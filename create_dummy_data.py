import os
import numpy as np
from PIL import Image, ImageDraw

# Creates synthetic embryo-like circular cell images for pipeline testing
stages = {
    "Cleavage_Stage": 4,    # 4 distinct cells
    "Morula_Stage": 16,     # Dense cluster of cells
    "Blastocyst_Stage": 1   # Large outer ring + inner cell mass
}

for split in ["train", "val"]:
    num_embryos = 4 if split == "train" else 2
    for stage, cell_count in stages.items():
        for emb_idx in range(num_embryos):
            folder = f"data/{split}/{stage}/embryo_{emb_idx:02d}"
            os.makedirs(folder, exist_ok=True)
            
            for frame in range(5):
                # Dark microscope background
                img = Image.new("RGB", (224, 224), color=(25, 25, 30))
                draw = ImageDraw.Draw(img)
                
                # Outer Zona Pellucida ring
                draw.ellipse([32, 32, 192, 192], outline=(160, 160, 170), width=4)
                
                # Draw synthetic cells changing slightly across time-lapse frames
                np.random.seed(emb_idx * 10 + frame)
                for _ in range(cell_count):
                    cx = np.random.randint(75, 149)
                    cy = np.random.randint(75, 149)
                    r = 22 if stage == "Cleavage_Stage" else 12
                    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(130, 130, 145), outline=(200, 200, 210))
                
                img.save(f"{folder}/frame_{frame+1:02d}.jpg")

print("Synthetic time-lapse dataset created in data/train and data/val!")
