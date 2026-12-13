
import cv2
from pathlib import Path

BASE = Path("datasets/helmet_public/train")
IMAGE_DIR = BASE / "images"
LABEL_DIR = BASE / "labels"

class_names = {
    0: "With Helmet",
    1: "Without Helmet"
}

labels = sorted([
    p for p in LABEL_DIR.glob("*.txt")
    if any(
        line.strip() and line.split()[0] == "1"
        for line in p.read_text().splitlines()
    )
])[:10]

for label_file in labels[:10]:
    image_path = None

    for ext in [".jpg", ".jpeg", ".png", ".webp"]:
        candidate = IMAGE_DIR / (label_file.stem + ext)
        if candidate.exists():
            image_path = candidate
            break

    if image_path is None:
        continue

    img = cv2.imread(str(image_path))
    if img is None:
        continue

    h, w = img.shape[:2]

    for line in label_file.read_text().splitlines():
        values = line.split()
        if len(values) != 5:
            continue

        cls, xc, yc, bw, bh = map(float, values)

        x1 = int((xc - bw / 2) * w)
        y1 = int((yc - bh / 2) * h)
        x2 = int((xc + bw / 2) * w)
        y2 = int((yc + bh / 2) * h)

        name = class_names.get(int(cls), "Unknown")

        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            img, name, (x1, max(20, y1 - 5)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5,
            (0, 255, 0), 2
        )

    cv2.imshow("Original Dataset Labels", img)
    print("Showing:", image_path.name)

    key = cv2.waitKey(0)
    if key == 27:
        break

cv2.destroyAllWindows()
