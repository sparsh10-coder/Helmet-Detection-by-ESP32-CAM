from pathlib import Path
import shutil

root = Path("datasets")
original = root / "helmet_public"
custom = root / "helmet_v2"
staging = root / "custom_data"

# Copy original train and validation data
for split in ["train", "valid"]:
    for kind in ["images", "labels"]:
        src = original / split / kind
        dst = custom / split / kind
        dst.mkdir(parents=True, exist_ok=True)

        for file in src.iterdir():
            if file.is_file():
                target = dst / file.name
                if not target.exists():
                    shutil.copy2(file, target)

# Add custom data
label_source = Path(
    r"D:\chrome dowload\labels_my-project-name_2026-12-12-06-02-58"
)

for folder in ["with_helmet", "without_helmet"]:
    for image in (staging / folder).iterdir():

        if image.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue

        label = label_source / (image.stem + ".txt")

        if not label.exists():
            raise FileNotFoundError(f"Missing label: {label}")

        image_target = custom / "train" / "images" / image.name
        label_target = custom / "train" / "labels" / label.name

        if not image_target.exists():
            shutil.copy2(image, image_target)

        shutil.copy2(label, label_target)

# Create YAML
(custom / "data.yaml").write_text(
    "path: datasets/helmet_v2\n"
    "train: train/images\n"
    "val: valid/images\n"
    "nc: 2\n"
    "names: ['With Helmet', 'Without Helmet']\n",
    encoding="utf-8"
)

print("\nDataset preparation complete!")
print("Train images:", len(list((custom / "train/images").glob("*"))))
print("Train labels:", len(list((custom / "train/labels").glob("*.txt"))))
print("Validation images:", len(list((custom / "valid/images").glob("*"))))
print("Validation labels:", len(list((custom / "valid/labels").glob("*.txt"))))