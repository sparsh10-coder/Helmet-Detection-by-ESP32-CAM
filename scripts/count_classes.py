
from pathlib import Path
from collections import Counter

root = Path("datasets/helmet_public")

for split in ["train", "valid", "test"]:
    label_path = root / split / "labels"
    counts = Counter()

    for file in label_path.glob("*.txt"):
        for line in file.read_text().splitlines():
            if line.strip():
                class_id = line.split()[0]
                counts[class_id] += 1

    print(f"\n{split.upper()} DATASET")
    print("With Helmet (0):", counts["0"])
    print("Without Helmet (1):", counts["1"])
    print("Total:", counts["0"] + counts["1"])
