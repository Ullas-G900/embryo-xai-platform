import os
import glob
import random
import shutil
import pandas as pd
from PIL import Image, ImageFile

# Allow Pillow to load slightly truncated microscopy JPEGs without crashing
ImageFile.LOAD_TRUNCATED_IMAGES = True

# Paths
RAW_IMG_DIR = "raw_zenodo/embryo_dataset"
RAW_ANN_DIR = "raw_zenodo/embryo_dataset_annotations"
OUTPUT_DIR = "data"
SEQ_LEN = 5
MAX_EMBRYOS = 120  # Limit to 120 embryos (~15-20 mins training on laptop); set to None for all 704

# Map clinical IVF phases to 3 major stages
PHASE_MAP = {
    "t2": "Cleavage_Stage",
    "t3": "Cleavage_Stage",
    "t4": "Cleavage_Stage",
    "t5": "Cleavage_Stage",
    "t8": "Cleavage_Stage",
    "tM": "Morula_Stage",
    "tSB": "Blastocyst_Stage",
    "tB": "Blastocyst_Stage",
    "tEB": "Blastocyst_Stage",
}

def center_crop_and_resize(img, size=(224, 224)):
    """Crops 10% outer petri-dish border and resizes to 224x224."""
    w, h = img.size
    margin_w, margin_h = int(w * 0.1), int(h * 0.1)
    cropped = img.crop((margin_w, margin_h, w - margin_w, h - margin_h))
    return cropped.resize(size, Image.Resampling.LANCZOS)

def build_dataset():
    ann_files = sorted(glob.glob(os.path.join(RAW_ANN_DIR, "*.csv")))
    if not ann_files:
        print(f"No CSV files found in {RAW_ANN_DIR}. Check extraction path!")
        return

    random.seed(42)
    random.shuffle(ann_files)
    if MAX_EMBRYOS:
        ann_files = ann_files[:MAX_EMBRYOS]

    split_idx = int(len(ann_files) * 0.8)
    splits = {"train": ann_files[:split_idx], "val": ann_files[split_idx:]}

    counts = {"train": 0, "val": 0}

    for split_name, files in splits.items():
        for csv_path in files:
            filename = os.path.basename(csv_path)
            embryo_id = filename.replace("_phases.csv", "").replace(".csv", "")
            embryo_img_folder = os.path.join(RAW_IMG_DIR, embryo_id)

            if not os.path.isdir(embryo_img_folder):
                continue

            all_frames = sorted(glob.glob(os.path.join(embryo_img_folder, "*.*")))
            if len(all_frames) < SEQ_LEN:
                continue

            try:
                df = pd.read_csv(csv_path, sep=None, engine="python", header=None)
            except Exception:
                continue

            for _, row in df.iterrows():
                phase = str(row[0]).strip()
                if phase not in PHASE_MAP:
                    continue

                stage_label = PHASE_MAP[phase]
                try:
                    start_f = max(0, int(row[1]) - 1)
                    end_f = min(len(all_frames) - 1, int(row[2]) - 1)
                except ValueError:
                    continue

                if (end_f - start_f + 1) < SEQ_LEN:
                    continue

                step = (end_f - start_f) / (SEQ_LEN - 1)
                selected_indices = [int(round(start_f + i * step)) for i in range(SEQ_LEN)]

                out_folder = os.path.join(OUTPUT_DIR, split_name, stage_label, f"{embryo_id}_{phase}")
                os.makedirs(out_folder, exist_ok=True)

                try:
                    for i, frame_idx in enumerate(selected_indices):
                        with Image.open(all_frames[frame_idx]) as img:
                            img_rgb = img.convert("RGB")
                            img_processed = center_crop_and_resize(img_rgb)
                            img_processed.save(os.path.join(out_folder, f"frame_{i+1:02d}.jpg"), quality=95)
                    counts[split_name] += 1
                except Exception as e:
                    # Clean up incomplete sequence folder if an image is unreadable
                    shutil.rmtree(out_folder, ignore_errors=True)
                    continue

    print(f"Done! Created {counts['train']} training sequences and {counts['val']} validation sequences.")

if __name__ == "__main__":
    build_dataset()
