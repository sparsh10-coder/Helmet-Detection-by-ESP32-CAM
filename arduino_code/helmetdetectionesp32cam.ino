
#include "esp_camera.h"
#include "esp_http_server.h"
#include "img_converters.h"

#include <WiFi.h>
#include <WebServer.h>
#include <TinyGPSPlus.h>
#include <HardwareSerial.h>

// =================================================
// 1. WIFI SETTINGS
// =================================================

const char* ssid = "YOUR WIFI";
const char* password = "YOUR PASSWORD";

// =================================================
// 2. AI THINKER ESP32-CAM - GC2145 CAMERA PINS
// =================================================

#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0

#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5

#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// =================================================
// 3. GPS SETTINGS - NEO-6M
// =================================================

#define GPS_RX 13
#define GPS_TX 14

HardwareSerial GPSSerial(1);
TinyGPSPlus gps;

// =================================================
// 4. LED SETTINGS
// =================================================

#define GREEN_LED 2
#define RED_LED   15

String ledState = "OFF";

// =================================================
// 5. WEB SERVERS
// =================================================

WebServer server(80);

httpd_handle_t stream_httpd = NULL;

bool serversStarted = false;
unsigned long lastWiFiAttempt = 0;

// =================================================
// 6. CAMERA INITIALIZATION
// =================================================

bool initCamera() {

  camera_config_t config = {};

  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;

  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;

  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;

  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;

  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;

  // GC2145 camera configuration
  config.pixel_format = PIXFORMAT_RGB565;
  config.frame_size = FRAMESIZE_QVGA;

  config.jpeg_quality = 12;
  config.fb_count = 2;

  config.fb_location = CAMERA_FB_IN_PSRAM;
  config.grab_mode = CAMERA_GRAB_LATEST;

  Serial.println("Initializing GC2145 camera...");

  esp_err_t err = esp_camera_init(&config);

  if (err != ESP_OK) {
    Serial.printf("Camera init failed: 0x%x\n", err);
    return false;
  }

  Serial.println("GC2145 camera ready!");

  return true;
}

// =================================================
// 7. LED CONTROL
// =================================================

void setLED(String state) {

  digitalWrite(GREEN_LED, LOW);
  digitalWrite(RED_LED, LOW);

  if (state == "green") {
    digitalWrite(GREEN_LED, HIGH);
    ledState = "GREEN";
  }

  else if (state == "red") {
    digitalWrite(RED_LED, HIGH);
    ledState = "RED";
  }

  else {
    ledState = "OFF";
  }

  Serial.print("LED State: ");
  Serial.println(ledState);
}

// =================================================
// 8. DASHBOARD HTML
// =================================================

const char INDEX_HTML[] PROGMEM = R"rawliteral(

<!DOCTYPE html>
<html>

<head>

<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Helmet Safety Monitoring</title>

<style>

body {
  background: #101827;
  color: white;
  font-family: Arial;
  text-align: center;
  margin: 0;
  padding: 15px;
}

h1 {
  color: #38bdf8;
}

.card {
  background: #1e293b;
  padding: 18px;
  margin: 15px auto;
  border-radius: 12px;
  max-width: 650px;
}

img {
  width: 100%;
  border-radius: 10px;
}

button {
  padding: 12px 20px;
  margin: 6px;
  border: none;
  border-radius: 8px;
  color: white;
  font-size: 15px;
  cursor: pointer;
}

.green {
  background: #16a34a;
}

.red {
  background: #dc2626;
}

.off {
  background: #475569;
}

.status {
  color: #38bdf8;
}

</style>

</head>

<body>

<h1>HELMET SAFETY SYSTEM</h1>

<p>ESP32-CAM Live Monitoring Dashboard</p>

<div class="card">

<h2>Live Camera Feed</h2>

<img id="camera" src="">

<p id="cameraStatus">Connecting to camera...</p>

</div>

<div class="card">

<h2>GPS Information</h2>

<p id="gpsStatus">Waiting for GPS...</p>

<p id="latitude">Latitude: --</p>

<p id="longitude">Longitude: --</p>

<p id="satellites">Satellites: --</p>

</div>

<div class="card">

<h2>LED Testing</h2>

<button class="green" onclick="setLED('green')">
GREEN LED
</button>

<button class="red" onclick="setLED('red')">
RED LED
</button>

<button class="off" onclick="setLED('off')">
ALL OFF
</button>

<p id="ledStatus">LED: OFF</p>

</div>

<div class="card">

<h2>System Status</h2>

<p>Camera: <span class="status">Initialized</span></p>

<p>Wi-Fi: <span class="status">Connected</span></p>

<p>Helmet AI: <span class="status">Model not connected</span></p>

</div>

<script>

const host = window.location.hostname;

document.getElementById("camera").src =
  "http://" + host + ":81/stream";

function setLED(state) {

  fetch("/led?status=" + state)
  .then(response => response.text())
  .then(data => {
    document.getElementById("ledStatus").innerText = data;
  })
  .catch(error => console.log(error));

}

function updateStatus() {

  fetch("/status")
  .then(response => response.json())
  .then(data => {

    document.getElementById("gpsStatus").innerText =
      data.gps_valid ? "GPS FIX AVAILABLE" : "Waiting for GPS FIX";

    document.getElementById("latitude").innerText =
      "Latitude: " + data.latitude;

    document.getElementById("longitude").innerText =
      "Longitude: " + data.longitude;

    document.getElementById("satellites").innerText =
      "Satellites: " + data.satellites;

  })
  .catch(error => console.log(error));

}

setInterval(updateStatus, 2000);

updateStatus();

</script>

</body>
</html>

)rawliteral";

// =================================================
// 9. DASHBOARD ROUTES
// =================================================

void handleRoot() {

  server.send_P(
    200,
    "text/html",
    INDEX_HTML
  );

}

// =================================================
// 10. CAMERA CAPTURE
// =================================================

void handleCapture() {

  camera_fb_t *fb = esp_camera_fb_get();

  if (!fb) {
    server.send(500, "text/plain", "Camera capture failed");
    return;
  }

  uint8_t *jpg_buf = NULL;
  size_t jpg_len = 0;

  bool converted = frame2jpg(fb, 70, &jpg_buf, &jpg_len);

  esp_camera_fb_return(fb);

  if (!converted) {
    server.send(500, "text/plain", "JPEG conversion failed");
    return;
  }

  server.setContentLength(jpg_len);
  server.send(200, "image/jpeg", "");

  server.sendContent(
    (const char*)jpg_buf,
    jpg_len
  );

  free(jpg_buf);

}

// =================================================
// 11. GPS STATUS API
// =================================================

void handleStatus() {

  String json = "{";

  json += "\"gps_valid\":";
  json += gps.location.isValid() ? "true" : "false";

  json += ",\"latitude\":\"";

  if (gps.location.isValid()) {
    json += String(gps.location.lat(), 6);
  } else {
    json += "--";
  }

  json += "\",\"longitude\":\"";

  if (gps.location.isValid()) {
    json += String(gps.location.lng(), 6);
  } else {
    json += "--";
  }

  json += "\",\"satellites\":";

  json += String(gps.satellites.value());

  json += ",\"led\":\"";
  json += ledState;
  json += "\"";

  json += "}";

  server.send(200, "application/json", json);

}

// =================================================
// 12. LED API
// =================================================

void handleLED() {

  String state = server.arg("status");

  state.toLowerCase();

  if (
    state != "green" &&
    state != "red" &&
    state != "off"
  ) {
    server.send(400, "text/plain", "Invalid LED command");
    return;
  }

  setLED(state);

  server.send(
    200,
    "text/plain",
    "LED: " + ledState
  );

}

// =================================================
// 13. CAMERA LIVE STREAM
// =================================================

static esp_err_t stream_handler(httpd_req_t *req) {

  camera_fb_t *fb = NULL;

  uint8_t *jpg_buf = NULL;

  size_t jpg_len = 0;

  char part_buf[64];

  esp_err_t res = ESP_OK;

  res = httpd_resp_set_type(
    req,
    "multipart/x-mixed-replace;boundary=frame"
  );

  if (res != ESP_OK) {
    return res;
  }

  httpd_resp_set_hdr(
    req,
    "Access-Control-Allow-Origin",
    "*"
  );

  while (true) {

    fb = esp_camera_fb_get();

    if (!fb) {
      Serial.println("Camera frame failed");
      res = ESP_FAIL;
      break;
    }

    bool converted = frame2jpg(
      fb,
      70,
      &jpg_buf,
      &jpg_len
    );

    esp_camera_fb_return(fb);
    fb = NULL;

    if (!converted) {
      Serial.println("JPEG conversion failed");
      res = ESP_FAIL;
      break;
    }

    size_t hlen = snprintf(
      part_buf,
      sizeof(part_buf),
      "--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n",
      (unsigned int)jpg_len
    );

    res = httpd_resp_send_chunk(
      req,
      part_buf,
      hlen
    );

    if (res == ESP_OK) {
      res = httpd_resp_send_chunk(
        req,
        (const char*)jpg_buf,
        jpg_len
      );
    }

    if (res == ESP_OK) {
      res = httpd_resp_send_chunk(
        req,
        "\r\n",
        2
      );
    }

    free(jpg_buf);
    jpg_buf = NULL;

    if (res != ESP_OK) {
      break;
    }

    delay(50);

  }

  if (jpg_buf) {
    free(jpg_buf);
  }

  return res;
}

// =================================================
// 14. START STREAM SERVER
// =================================================

void startStreamServer() {

  httpd_config_t config = HTTPD_DEFAULT_CONFIG();

  config.server_port = 81;
  config.ctrl_port = 32769;

  config.max_uri_handlers = 4;
  config.lru_purge_enable = true;

  httpd_uri_t stream_uri = {};

  stream_uri.uri = "/stream";
  stream_uri.method = HTTP_GET;
  stream_uri.handler = stream_handler;
  stream_uri.user_ctx = NULL;

  if (httpd_start(&stream_httpd, &config) == ESP_OK) {

    httpd_register_uri_handler(
      stream_httpd,
      &stream_uri
    );

    Serial.println("Camera stream server started!");
    Serial.println("Stream port: 81");

  } else {

    Serial.println("Stream server failed!");

  }

}

// =================================================
// 15. START DASHBOARD
// =================================================

void startDashboard() {

  server.on("/", handleRoot);

  server.on("/capture", handleCapture);

  server.on("/status", handleStatus);

  server.on("/led", handleLED);

  server.begin();

  Serial.println("Dashboard server started!");
  Serial.println("Dashboard port: 80");

}

// =================================================
// 16. WIFI CONNECTION
// =================================================

void connectWiFi() {

  WiFi.mode(WIFI_STA);

  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);

  Serial.println("Connecting to OPPO hotspot...");

  WiFi.begin(ssid, password);

  unsigned long startTime = millis();

  while (
    WiFi.status() != WL_CONNECTED &&
    millis() - startTime < 20000
  ) {

    delay(500);
    Serial.print(".");

  }

  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {

    Serial.println("WIFI CONNECTED!");

    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());

    Serial.print("Signal: ");
    Serial.println(WiFi.RSSI());

  } else {

    Serial.print("WiFi connection failed. Status: ");
    Serial.println(WiFi.status());

  }

}

// =================================================
// 17. SETUP
// =================================================

void setup() {

  Serial.begin(115200);

  delay(2000);

  Serial.println();
  Serial.println("================================");
  Serial.println("HELMET SAFETY MONITORING SYSTEM");
  Serial.println("================================");

  // LED setup

  pinMode(GREEN_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);

  setLED("off");

  // GPS setup

  GPSSerial.begin(
    9600,
    SERIAL_8N1,
    GPS_RX,
    GPS_TX
  );

  Serial.println("GPS UART initialized!");

  // Camera setup

  if (!initCamera()) {

    Serial.println("Camera initialization failed!");

    while (true) {
      delay(1000);
    }

  }

  // WiFi setup

  connectWiFi();

  if (WiFi.status() == WL_CONNECTED) {

    startDashboard();

    startStreamServer();

    serversStarted = true;

  }

  Serial.println("System setup completed!");

}

// =================================================
// 18. MAIN LOOP
// =================================================

void loop() {

  // Read GPS data

  while (GPSSerial.available()) {

    gps.encode(GPSSerial.read());

  }

  // WiFi reconnection

  if (WiFi.status() != WL_CONNECTED) {

    if (millis() - lastWiFiAttempt > 15000) {

      lastWiFiAttempt = millis();

      Serial.println("WiFi disconnected. Reconnecting...");

      WiFi.disconnect();
      WiFi.begin(ssid, password);

    }

  }

  // Start dashboard after reconnection

  if (
    WiFi.status() == WL_CONNECTED &&
    !serversStarted
  ) {

    Serial.println("WiFi reconnected!");

    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());

    startDashboard();

    startStreamServer();

    serversStarted = true;

  }

  // Handle dashboard requests

  if (serversStarted) {

    server.handleClient();

  }

  delay(2);

}
