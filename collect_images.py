
import urllib.request
from pathlib import Path
from datetime import datetime
import time

CAMERA_URL = "http://10.34.214.104/capture"

print("ESP32-CAM Image Collector")
print("Press ENTER to capture an image.")
print("Type q and ENTER to quit.")

while True:
    command = input("\nCapture image? ")

    if command.lower() == "q":
        break

    try:
        folder = Path("datasets/real_world/images")
        folder.mkdir(parents=True, exist_ok=True)

        request = urllib.request.Request(
            CAMERA_URL,
            headers={"Cache-Control": "no-cache"}
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            image_data = response.read()

        filename = datetime.now().strftime(
            "capture_%Y%m%d_%H%M%S.jpg"
        )

        filepath = folder / filename
        filepath.write_bytes(image_data)

        print("SUCCESS:", filepath)
        print("Image size:", len(image_data), "bytes")

    except Exception as error:
        print("Capture failed:", error)
