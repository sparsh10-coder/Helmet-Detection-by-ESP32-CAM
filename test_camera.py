import urllib.request
import time

url = "http://10.34.214.104/capture"

for i in range(5):
    try:
        response = urllib.request.urlopen(url, timeout=8)
        image_data = response.read()

        print(
            f"Test {i+1}: SUCCESS | "
            f"HTTP {response.status} | "
            f"{len(image_data)} bytes"
        )

        response.close()

    except Exception as e:
        print(f"Test {i+1}: FAILED | {e}")

    time.sleep(1)