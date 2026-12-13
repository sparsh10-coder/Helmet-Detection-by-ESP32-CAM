from pathlib import Path
import cv2

root = Path("datasets/helmet_v2/train")
labels = root / "labels"

custom_names = [
    "WIN_20261212_14_37_18_Pro",
    "WIN_20261212_14_37_31_Pro",
    "WIN_20261212_14_37_57_Pro",
    "WIN_20261212_14_38_02_Pro",
    "WhatsApp Image 2026-12-12 at 2.40.53 PM",
    "WhatsApp Image 2026-12-12 at 2.40.54 PM",
    "WhatsApp Image 2026-12-12 at 2.40.55 PM",
    "WhatsApp Image 2026-12-12 at 2.40.56 PM",
    "WIN_20261212_14_36_34_Pro",
    "WIN_20261212_14_37_25_Pro",
    "WIN_20261212_14_37_36_Pro"
]

for name in custom_names:
    label = labels / (name + ".txt")

    image_path = None
    for ext in [".jpg", ".jpeg", ".png"]:
        candidate = root / "images" / (name + ext)
        if candidate.exists():
            image_path = candidate
            break

    if not label.exists() or image_path is None:
        print("Missing:", name)
        continue

    img = cv2.imread(str(image_path))
    h, w = img.shape[:2]

    for line in label.read_text().splitlines():
        cls, xc, yc, bw, bh = map(float, line.split())

        x1, y1 = int((xc-bw/2)*w), int((yc-bh/2)*h)
        x2, y2 = int((xc+bw/2)*w), int((yc+bh/2)*h)

        class_name = "With Helmet" if int(cls) == 0 else "Without Helmet"

        cv2.rectangle(img, (x1,y1), (x2,y2), (0,255,0), 2)
        cv2.putText(img, class_name, (x1,max(20,y1-8)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

    cv2.imshow(name, img)
    print("Checking:", name)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

print("All 11 custom images checked!")