from pathlib import Path
from collections import Counter

folder = Path("datasets/helmet_public/valid/labels")
counts = Counter()

for file in folder.glob("*.txt"):
    classes = set()

    for line in file.read_text().splitlines():
        if line.strip():
            classes.add(line.split()[0])

    counts.update(classes)

print("Validation images containing each class:")
print("With Helmet (0):", counts["0"])
print("Without Helmet (1):", counts["1"])