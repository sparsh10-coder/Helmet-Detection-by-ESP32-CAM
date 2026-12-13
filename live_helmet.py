
import cv2
import urllib.request
import urllib.parse
import numpy as np
import time
from ultralytics import YOLO

# =====================================
# ESP32-CAM SETTINGS
# =====================================

import os

ESP32_IP = os.getenv("ESP32_IP", "10.34.214.104")
CAMERA_URL = f"http://{ESP32_IP}/capture"
LED_URL = f"http://{ESP32_IP}/led"

# =====================================
# YOLO MODEL
# =====================================

MODEL_PATH = "models/best.pt"

print("Loading YOLO model...")
model = YOLO(MODEL_PATH)
print("Model loaded!")

# Class mapping
NAMES = model.names

print("Class names:", NAMES)
print("Starting live detection...")

last_led = None
last_led_time = 0

# =====================================
# LED CONTROL FUNCTION
# =====================================

def control_led(state):

    global last_led

    if state == last_led:
        return

    try:
        url = LED_URL + "?status=" + urllib.parse.quote(state)

        with urllib.request.urlopen(url, timeout=3) as response:
            print("LED:", response.read().decode())

        last_led = state

    except Exception as e:
        print("LED control error:", e)

# =====================================
# LIVE DETECTION
# =====================================

try:

    while True:

        try:

            request = urllib.request.Request(
                CAMERA_URL,
                headers={"Cache-Control": "no-cache"}
            )

            with urllib.request.urlopen(request, timeout=20) as response:
                image_bytes = response.read()

            frame = cv2.imdecode(
                np.frombuffer(image_bytes, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            if frame is None:
                print("Invalid frame")
                control_led("off")
                time.sleep(0.5)
                continue

            # YOLO inference
            results = model.predict(
                frame,
                conf=0.50,
                imgsz=640,
                device=0,
                verbose=False
            )

            result = results[0]

            detected_classes = set(
                int(cls) for cls in result.boxes.cls.tolist()
            ) if result.boxes is not None else set()

            # =================================
            # AUTOMATIC LED DECISION
            # =================================

            if detected_classes == {0}:
                status = "WITH HELMET"
                control_led("green")

            elif detected_classes == {1}:
                status = "WITHOUT HELMET"
                control_led("red")

            elif len(detected_classes) == 0:
                status = "NO DETECTION"
                control_led("off")

            else:
                status = "MIXED / AMBIGUOUS"
                control_led("off")

            # Display status
            output = result.plot()

            cv2.putText(
                output,
                status,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )

            cv2.imshow("LIVE HELMET DETECTION", output)

            print("Detection:", status)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            time.sleep(1)

        except Exception as e:

            print("Camera error:", e)
            control_led("off")
            time.sleep(2)

finally:

    try:
        control_led("off")
    except Exception:
        pass

    cv2.destroyAllWindows()
    print("System stopped. LEDs OFF.")
