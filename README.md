# AI Helmet Detection System Using ESP32-CAM

An AI-powered real-time helmet detection system using **ESP32-CAM, a custom-trained YOLO model, Python, OpenCV, and Flask**. The system identifies whether a person is wearing a helmet and provides visual LED alerts to support road safety monitoring.

## 🚀 Features

- Real-time image capture using ESP32-CAM over Wi-Fi.
- Custom-trained YOLO object detection model.
- Two detection classes:
  - With Helmet
  - Without Helmet
- Bounding boxes and confidence scores.
- Green LED indication for helmet detection.
- Red LED indication for no-helmet detection.
- Flask-based web monitoring dashboard.
- Python and OpenCV-based image processing.
- Modular scripts for image collection and dataset utilities.

## 🛠️ Hardware Requirements

- ESP32-CAM module
- USB-to-TTL programmer (for programming)
- Green LED
- Red LED
- Appropriate current-limiting resistors
- Wi-Fi network
- Computer or laptop for running YOLO inference

## 💻 Software Requirements

- Python 3.10 or compatible version
- Arduino IDE
- Ultralytics YOLO
- OpenCV
- NumPy
- Flask

## 📁 Project Structure

```text
Helmet-Detection-by-ESP32-CAM/
│
├── assets/
│   └── bus.jpg
│
├── models/
│   └── best.pt
│
├── scripts/
│   ├── check_annotations.py
│   ├── check_duplicates.py
│   ├── check_val_classes.py
│   ├── count_classes.py
│   ├── prepare_custom.py
│   ├── prepare_v2.py
│   ├── test_camera.py
│   └── view_labels.py
│
├── app.py
├── live_helmet.py
├── collect_images.py
├── start_dashboard.bat
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/sparsh10-coder/Helmet-Detection-by-ESP32-CAM.git
```

### 2. Navigate to the project directory

```bash
cd Helmet-Detection-by-ESP32-CAM
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## 📷 ESP32-CAM Configuration

1. Upload the compatible camera firmware to the ESP32-CAM using Arduino IDE.
2. Connect the ESP32-CAM and computer to the same Wi-Fi network.
3. Find the ESP32-CAM IP address using the Arduino Serial Monitor.
4. Update the ESP32 IP configuration in `app.py` and `live_helmet.py` if required.

The default example IP in the Python configuration is:

```python
ESP32_IP = "10.34.214.104"
```

**Note:** This is a local network example. Your ESP32-CAM may receive a different IP address.

## ▶️ Run the Project

### Option 1: Live Helmet Detection

Activate the virtual environment and run:

```bash
python live_helmet.py
```

This starts the live camera detection process.

### Option 2: Web Dashboard

Run:

```bash
python app.py
```

Or use the Windows launcher:

```bash
start_dashboard.bat
```

Open the local dashboard URL displayed in your terminal, usually:

```text
http://127.0.0.1:5000
```

## 🧠 Model Information

The project uses a custom-trained YOLO model with two detection classes:

| Class ID | Class Name |
|---|---|
| 0 | With Helmet |
| 1 | Without Helmet |

The trained model file is named `best.pt`.

Expected model location:

```text
models/best.pt
```

## 🔄 Working Principle

1. ESP32-CAM captures an image.
2. The image is transferred to the computer over Wi-Fi.
3. Python receives and processes the image.
4. The custom YOLO model detects helmet status.
5. Bounding boxes and confidence scores are generated.
6. The system sends the corresponding LED alert.
7. Detection information can be monitored through the web dashboard.

## 🏙️ Applications

- Smart traffic monitoring prototypes
- Road safety awareness systems
- Helmet compliance monitoring demonstrations
- AI and IoT educational projects

## 🔧 Technologies Used

- Python
- YOLO
- OpenCV
- Flask
- ESP32-CAM
- Arduino IDE
- Computer Vision
- Deep Learning
- Internet of Things (IoT)

## ⚠️ Disclaimer

This project is an educational prototype developed for learning and demonstration purposes. It is not a certified traffic enforcement system and should not be used as the sole basis for real-world safety decisions.

## 👨‍💻 Author

**Sparsh Singh**

GitHub: [@sparsh10-coder](https://github.com/sparsh10-coder)

Project Repository: [AI Helmet Detection Using ESP32-CAM](https://github.com/sparsh10-coder/Helmet-Detection-by-ESP32-CAM)

---

⭐ If you find this project interesting, consider starring the repository!
