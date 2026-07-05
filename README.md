# 🚀 CRSF to MAVLink Telemetry Bridge

A lightweight Python script that acts as a real-time telemetry bridge between a CRSF receiver (via RC Transmitter like RadioMaster Boxer) and Mission Planner. It translates CRSF telemetry packets into MAVLink UDP packets, allowing you to use Mission Planner as a Ground Control Station (GCS) for Betaflight or ArduPilot aircraft without a dedicated MAVLink radio.

## ✨ Features
* **Live GPS Tracking:** Translates Latitude, Longitude, and Altitude.
* **Attitude HUD:** Real-time Pitch, Roll, and Yaw updates.
* **Battery Monitoring:** Displays Main Flight Battery Voltage and Current draw.
* **Flight Mode Sync:** Converts Betaflight/ArduCopter flight modes to Mission Planner modes (e.g., ANGLE -> STABILIZE, ACRO -> ACRO, RESCUE -> RTL).
* **Arming State:** Accurately reflects Armed/Disarmed status.
* **CRC8 Validation:** Ensures data integrity by dropping corrupted packets.
* **Wireless Support:** Works over USB VCP or Bluetooth (Internal TX Bluetooth or external HC-05).

## 🛠️ Requirements
* Python 3.x
* `pyserial` library
* `pymavlink` library

You can install the dependencies using your terminal:
`pip install pyserial pymavlink`

## 🚀 How to Use
1. Enable **Telem Mirror** (CRSF) on your Transmitter's Hardware settings to output telemetry via USB or Bluetooth.
2. Connect your Transmitter to your PC.
3. Open the python script and edit the `COM_PORT` variable to match your setup:
   ```python
   COM_PORT = 'COM4'  # Change to your TX COM Port
   BAUD = 115200
