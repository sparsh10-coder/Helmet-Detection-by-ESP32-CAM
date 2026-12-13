\# AI-Based Helmet Detection System Using ESP32-CAM



An AI-powered real-time helmet detection system integrating ESP32-CAM, a custom-trained YOLO model, Python, OpenCV, and an LED alert mechanism to promote road safety.



\## Features



\- Real-time image capture using ESP32-CAM over Wi-Fi.

\- Custom-trained YOLO model for helmet detection.

\- Two detection classes:

&#x20; - With Helmet

&#x20; - Without Helmet

\- Bounding boxes and confidence scores.

\- Green LED indication for helmet detection.

\- Red LED indication for no-helmet detection.

\- Web-based monitoring dashboard.

\- Python-based computer vision processing.



\## Hardware Requirements



\- ESP32-CAM

\- USB-to-TTL programmer (for programming)

\- Green LED

\- Red LED

\- Appropriate current-limiting resistors

\- Wi-Fi network

\- Computer for running the YOLO detection application



\## Software Requirements



\- Python 3.10 or compatible version

\- OpenCV

\- NumPy

\- Flask

\- Ultralytics YOLO

\- Arduino IDE



\## Project Structure



```text

Helmet-Detection-ESP32-CAM/

├── app.py

├── live\_helmet.py

├── collect\_images.py

├── start\_dashboard.bat

├── requirements.txt

├── models/

│   └── best.pt

├── scripts/

├── assets/

├── README.md

└── .gitignore

```



\## Installation



1\. Clone the repository:



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

```



2\. Open the project directory:



```bash

cd Helmet-Detection-ESP32-CAM

```



3\. Create a virtual environment:



```bash

python -m venv venv

```



4\. Activate it:



Windows:



```bash

venv\\Scripts\\activate

```



5\. Install dependencies:



```bash

pip install -r requirements.txt

```



\## Configuration



Set the ESP32-CAM IP address according to your local Wi-Fi network.



Default example:



```text

10.34.214.104

```



Make sure the ESP32-CAM and computer are connected to the same accessible network.



\## Run the Dashboard



```bash

python app.py

```



Alternatively, run:



```text

start\_dashboard.bat

```



Open the local dashboard address displayed in the terminal.



\## Model Information



The project uses a custom-trained YOLO model with two classes:



\- With Helmet

\- Without Helmet



The trained model is stored in `models/best.pt`.



\## Applications



\- Smart traffic monitoring

\- Road safety awareness

\- Helmet compliance monitoring

\- AI and IoT-based safety systems



\## Technologies Used



Python | YOLO | OpenCV | Flask | ESP32-CAM | IoT | Computer Vision | Deep Learning



\## Disclaimer



This is an educational prototype. Its detection results should not be treated as a replacement for certified traffic enforcement or safety systems.



\## Author



Sparsh Singh





