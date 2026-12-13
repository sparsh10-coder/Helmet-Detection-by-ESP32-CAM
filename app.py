
import cv2
import urllib.request
import urllib.error
import numpy as np
import json
import time
import threading
from datetime import datetime
from flask import Flask, Response, jsonify, render_template_string
from ultralytics import YOLO

# ---------------- CONFIGURATION ----------------

import os
ESP32_IP = os.getenv("ESP32_IP", "10.34.214.104")

CAMERA_URL = f"http://{ESP32_IP}/capture"
GPS_URL = f"http://{ESP32_IP}/status"
LED_URL = f"http://{ESP32_IP}/led"

MODEL_PATH = "models/best.pt"
CONFIDENCE = 0.50
DEVICE = 0

# ---------------- INITIALIZATION ----------------

app = Flask(__name__)

print("Loading YOLO model...")
model = YOLO(MODEL_PATH)
print("YOLO model loaded successfully!")

lock = threading.Lock()

latest_jpeg = None
worker_started = False

state = {
    "camera_connected": False,
    "gps_valid": False,
    "latitude": "--",
    "longitude": "--",
    "satellites": 0,
    "helmet_status": "STARTING",
    "led": "OFF",
    "with_helmet_events": 0,
    "without_helmet_events": 0,
    "last_detection_time": "--",
    "last_error": "",
    "history": []
}

previous_status = None
previous_led = None
last_gps_poll = 0


# ---------------- ESP32 FUNCTIONS ----------------

def send_led(status):
    global previous_led

    if status == previous_led:
        return

    try:
        url = f"{LED_URL}?status={status.lower()}"

        with urllib.request.urlopen(url, timeout=3) as response:
            response.read()

        previous_led = status

        with lock:
            state["led"] = status.upper()

    except Exception as e:
        print("LED error:", e)


def get_gps():
    global last_gps_poll

    if time.time() - last_gps_poll < 2:
        return

    last_gps_poll = time.time()

    try:
        request = urllib.request.Request(
            GPS_URL,
            headers={"Cache-Control": "no-cache"}
        )

        with urllib.request.urlopen(request, timeout=3) as response:
            gps = json.loads(response.read().decode("utf-8"))

        with lock:
            state["gps_valid"] = bool(gps.get("gps_valid", False))
            state["latitude"] = gps.get("latitude", "--")
            state["longitude"] = gps.get("longitude", "--")
            state["satellites"] = gps.get("satellites", 0)

    except Exception as e:
        with lock:
            state["gps_valid"] = False

        print("GPS error:", e)


# ---------------- DETECTION HISTORY ----------------

def update_detection(status):
    global previous_status

    if status == previous_status:
        return

    previous_status = status

    if status not in ["WITH HELMET", "WITHOUT HELMET"]:
        return

    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    with lock:
        if status == "WITH HELMET":
            state["with_helmet_events"] += 1
        else:
            state["without_helmet_events"] += 1

        state["last_detection_time"] = now

        state["history"].insert(0, {
            "time": now,
            "status": status
        })

        state["history"] = state["history"][:20]


# ---------------- YOLO WORKER ----------------

def detection_worker():
    global latest_jpeg

    print("Starting dashboard detection worker...")

    while True:
        try:
            request = urllib.request.Request(
                CAMERA_URL,
                headers={"Cache-Control": "no-cache"}
            )

            with urllib.request.urlopen(request, timeout=15) as response:
                image_bytes = response.read()

            frame = cv2.imdecode(
                np.frombuffer(image_bytes, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            if frame is None:
                raise ValueError("Invalid camera frame")

            results = model.predict(
                frame,
                conf=CONFIDENCE,
                imgsz=640,
                device=DEVICE,
                verbose=False
            )

            result = results[0]

            detected_classes = set()

            if result.boxes is not None and len(result.boxes) > 0:
                detected_classes = set(
                    int(x) for x in result.boxes.cls.tolist()
                )

            # Determine detection status

            if detected_classes == {0}:
                helmet_status = "WITH HELMET"
                led_status = "GREEN"

            elif detected_classes == {1}:
                helmet_status = "WITHOUT HELMET"
                led_status = "RED"

            elif detected_classes == {0, 1}:
                helmet_status = "MIXED DETECTION"
                led_status = "OFF"

            else:
                helmet_status = "NO DETECTION"
                led_status = "OFF"

            send_led(led_status)
            update_detection(helmet_status)
            get_gps()

            with lock:
                state["camera_connected"] = True
                state["helmet_status"] = helmet_status
                state["last_error"] = ""

            # Draw YOLO bounding boxes

            output = result.plot()

            cv2.putText(
                output,
                helmet_status,
                (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0) if led_status == "GREEN"
                else (0, 0, 255) if led_status == "RED"
                else (255, 255, 0),
                2
            )

            success, buffer = cv2.imencode(".jpg", output)

            if success:
                with lock:
                    latest_jpeg = buffer.tobytes()

            time.sleep(0.5)

        except Exception as e:
            print("Camera/Detection error:", e)

            send_led("OFF")

            with lock:
                state["camera_connected"] = False
                state["helmet_status"] = "CAMERA ERROR"
                state["last_error"] = str(e)

            time.sleep(2)


# ---------------- VIDEO STREAM ----------------

def generate_frames():
    while True:
        with lock:
            frame = latest_jpeg

        if frame is not None:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame
                + b"\r\n"
            )

        time.sleep(0.05)


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ---------------- STATUS API ----------------

@app.route("/api/status")
def api_status():
    with lock:
        data = dict(state)
        data["history"] = list(state["history"])

    if data["gps_valid"]:
        try:
            lat = float(data["latitude"])
            lon = float(data["longitude"])

            data["map_url"] = (
                f"https://www.google.com/maps?q={lat},{lon}"
            )
        except (ValueError, TypeError):
            data["map_url"] = None
    else:
        data["map_url"] = None

    return jsonify(data)


# ---------------- DASHBOARD HTML ----------------

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Helmet Detection | AI Dashboard</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #08111f;
    color: #e8eef8;
}

header {
    background: #101d31;
    padding: 20px 30px;
    border-bottom: 1px solid #253650;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
}

header h1 {
    margin: 0;
    font-size: 23px;
}

header p {
    color: #8da2bd;
    margin: 7px 0 0;
    font-size: 13px;
}

.container {
    max-width: 1450px;
    margin: auto;
    padding: 24px;
}

.grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 20px;
}

.card {
    background: #111f34;
    border: 1px solid #263852;
    border-radius: 12px;
    padding: 20px;
}

.card h3 {
    margin: 0 0 12px;
    font-size: 13px;
    color: #91a6c2;
    font-weight: normal;
}

.number {
    font-size: 30px;
    font-weight: bold;
}

.green {
    color: #2ee59d;
}

.red {
    color: #ff6575;
}

.yellow {
    color: #ffd166;
}

.blue {
    color: #69aaff;
}

.main-grid {
    display: grid;
    grid-template-columns: 1.6fr 1fr;
    gap: 18px;
}

.camera {
    width: 100%;
    border-radius: 8px;
    background: #020617;
    display: block;
    min-height: 250px;
    object-fit: contain;
}

.section-title {
    margin-top: 0;
    font-size: 17px;
}

.status-line {
    display: flex;
    justify-content: space-between;
    padding: 13px 0;
    border-bottom: 1px solid #27374e;
    gap: 10px;
}

.status-line span:first-child {
    color: #9aacc4;
}

button, .map-link {
    background: #1768d1;
    color: white;
    padding: 11px 15px;
    border: 0;
    border-radius: 7px;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
    margin-top: 12px;
}

.history-item {
    padding: 12px;
    border-bottom: 1px solid #263852;
    display: flex;
    justify-content: space-between;
    gap: 10px;
    font-size: 13px;
}

.badge {
    padding: 5px 8px;
    border-radius: 5px;
    background: #253650;
    font-size: 11px;
}

.footer {
    text-align: center;
    color: #8295af;
    font-size: 12px;
    margin-top: 28px;
}

@media(max-width: 900px) {
    .grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .main-grid {
        grid-template-columns: 1fr;
    }
}

@media(max-width: 500px) {
    .grid {
        grid-template-columns: 1fr 1fr;
    }

    .container {
        padding: 12px;
    }

    header {
        padding: 16px;
    }
}
</style>
</head>

<body>

<header>
    <div>
        <h1>🪖 AI Helmet Detection System</h1>
        <p>YOLOv11 • ESP32-CAM • GPS Monitoring</p>
    </div>

    <div>
        <span class="badge" id="cameraBadge">CONNECTING</span>
        <span class="badge">LIVE SYSTEM</span>
    </div>
</header>

<div class="container">

    <div class="grid">

        <div class="card">
            <h3>WITH HELMET EVENTS</h3>
            <div class="number green" id="withCount">0</div>
        </div>

        <div class="card">
            <h3>WITHOUT HELMET EVENTS</h3>
            <div class="number red" id="withoutCount">0</div>
        </div>

        <div class="card">
            <h3>CURRENT DETECTION</h3>
            <div class="number yellow" id="detection">STARTING</div>
        </div>

        <div class="card">
            <h3>LED STATUS</h3>
            <div class="number blue" id="led">OFF</div>
        </div>

    </div>

    <div class="main-grid">

        <div class="card">
            <h2 class="section-title">📹 Live Camera Detection</h2>

            <img class="camera"
                 src="/video_feed"
                 alt="Live ESP32 camera feed">

            <div class="status-line">
                <span>Camera connection</span>
                <strong id="cameraStatus">Connecting...</strong>
            </div>

            <div class="status-line">
                <span>YOLO Model</span>
                <strong class="green">LOADED</strong>
            </div>

            <div class="status-line">
                <span>Last detection</span>
                <strong id="lastDetection">--</strong>
            </div>
        </div>

        <div class="card">
            <h2 class="section-title">📍 GPS Location</h2>

            <div class="status-line">
                <span>GPS Status</span>
                <strong id="gpsStatus">Waiting...</strong>
            </div>

            <div class="status-line">
                <span>Latitude</span>
                <strong id="latitude">--</strong>
            </div>

            <div class="status-line">
                <span>Longitude</span>
                <strong id="longitude">--</strong>
            </div>

            <div class="status-line">
                <span>Satellites</span>
                <strong id="satellites">0</strong>
            </div>

            <a id="mapLink"
               class="map-link"
               href="#"
               target="_blank"
               style="display:none">
               Open Google Maps
            </a>

            <p id="gpsMessage" style="color:#91a6c2">
                Waiting for GPS fix...
            </p>
        </div>

    </div>

    <div class="card" style="margin-top:18px">
        <h2 class="section-title">📋 Detection History</h2>
        <div id="history">
            <p style="color:#91a6c2">No detection events yet.</p>
        </div>
    </div>

    <div class="card" style="margin-top:18px">
        <h2 class="section-title">⚙ System Information</h2>

        <div class="status-line">
            <span>ESP32-CAM IP</span>
            <strong>""" + ESP32_IP + r"""</strong>
        </div>

        <div class="status-line">
            <span>Detection Confidence</span>
            <strong>50%</strong>
        </div>

        <div class="status-line">
            <span>Detection Engine</span>
            <strong>YOLOv11</strong>
        </div>

        <div class="status-line">
            <span>Dashboard Server</span>
            <strong class="green">RUNNING</strong>
        </div>
    </div>

    <div class="footer">
        Experimental AI prototype • Detection results may be incorrect.
        Not intended for automatic traffic enforcement.
    </div>

</div>

<script>

async function updateDashboard() {

    try {

        const response = await fetch("/api/status");
        const data = await response.json();

        document.getElementById("withCount").innerText =
            data.with_helmet_events;

        document.getElementById("withoutCount").innerText =
            data.without_helmet_events;

        document.getElementById("detection").innerText =
            data.helmet_status;

        document.getElementById("led").innerText =
            data.led;

        document.getElementById("cameraStatus").innerText =
            data.camera_connected ? "CONNECTED" : "DISCONNECTED";

        document.getElementById("cameraBadge").innerText =
            data.camera_connected ? "CAMERA ONLINE" : "CAMERA OFFLINE";

        document.getElementById("cameraBadge").style.color =
            data.camera_connected ? "#2ee59d" : "#ff6575";

        document.getElementById("lastDetection").innerText =
            data.last_detection_time;

        document.getElementById("latitude").innerText =
            data.latitude;

        document.getElementById("longitude").innerText =
            data.longitude;

        document.getElementById("satellites").innerText =
            data.satellites;

        document.getElementById("gpsStatus").innerText =
            data.gps_valid ? "GPS FIX AVAILABLE" : "NO GPS FIX";

        const mapLink = document.getElementById("mapLink");

        if (data.map_url) {
            mapLink.href = data.map_url;
            mapLink.style.display = "inline-block";
            document.getElementById("gpsMessage").innerText =
                "GPS coordinates received successfully.";
        } else {
            mapLink.style.display = "none";
            document.getElementById("gpsMessage").innerText =
                "Waiting for GPS satellite fix...";
        }

        const history = document.getElementById("history");

        if (data.history.length > 0) {

            history.innerHTML = data.history.map(item => {

                const color = item.status === "WITH HELMET"
                    ? "#2ee59d" : "#ff6575";

                return `
                    <div class="history-item">
                        <span>${item.time}</span>
                        <strong style="color:${color}">
                            ${item.status}
                        </strong>
                    </div>
                `;

            }).join("");

        } else {
            history.innerHTML =
                '<p style="color:#91a6c2">No detection events yet.</p>';
        }

    } catch (error) {
        console.log("Dashboard update error:", error);
    }
}

updateDashboard();
setInterval(updateDashboard, 2000);

</script>

</body>
</html>
"""


@app.route("/")
def dashboard():
    return render_template_string(HTML)


# ---------------- START SERVER ----------------

if __name__ == "__main__":

    if not worker_started:
        worker_started = True

        thread = threading.Thread(
            target=detection_worker,
            daemon=True
        )

        thread.start()

    print("\n====================================")
    print(" HELMET DETECTION DASHBOARD")
    print("====================================")
    print("Open: http://127.0.0.1:5000")
    print("====================================\n")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        threaded=True,
        use_reloader=False
    )
