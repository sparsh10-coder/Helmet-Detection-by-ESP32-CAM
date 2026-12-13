from pathlib import Path
from collections import defaultdict
import hashlib

folder = Path("datasets/helmet_public/train/images")
hashes = defaultdict(list)

for img in folder.iterdir():
    if img.is_file():
        digest = hashlib.sha256(img.read_bytes()).hexdigest()
        hashes[digest].append(img.name)

duplicates = [files for files in hashes.values() if len(files) > 1]

print("Total images:", sum(1 for f in folder.iterdir() if f.is_file()))
print("Duplicate groups:", len(duplicates))

for group in duplicates:
    print("Duplicate:", group)