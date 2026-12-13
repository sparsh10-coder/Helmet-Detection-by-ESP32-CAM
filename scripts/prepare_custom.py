
from pathlib import Path
import shutil

BASE = Path("datasets/custom_data")

SOURCES = [
    BASE / "with_helmet",
    BASE / "without_helmet"
]

LABEL_DIR = Path(
    r"D:\chrome dowload\labels_my-project-name_2026-12-12-06-02-58"
)

OUTPUT = Path("datasets/helmet_v2/train")

image_extensions = {".jpg", ".jpeg", ".png"}

copied = 0

for source in SOURCES:
    for image in source.iterdir():

        if image.suffix.lower() not in image_extensions:
            continue

        label = LABEL_DIR / (image.stem + ".txt")

        if not label.exists():
            print("MISSING LABEL:", image.name)
            continue

        # Validate YOLO annotation
        valid = True

        for line in label.read_text().splitlines():
            parts = line.split()

            if len(parts) != 5:
                valid = False
                break

            cls = int(parts[0])
            x, y, w, h = map(float, parts[1:])

            if cls not in (0, 1):
                valid = False

            if not all(0 <= v <= 1 for v in (x, y, w, h)):
                valid = False

            if w <= 0 or h <= 0:
                valid = False

        if not valid:
            print("INVALID LABEL:", image.name)
            continue

        shutil.copy2(
            image,
            OUTPUT / "images" / image.name
        )

        shutil.copy2(
            label,
            OUTPUT / "labels" / label.name
        )

        copied += 1
        print("COPIED:", image.name)

print("\nTOTAL IMAGES COPIED:", copied)
