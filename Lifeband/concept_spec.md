# LifeBand — Wearable Concept & Auto-Alert Layer

*Note: Hardware architecture for the planned wearable extension of ASHOKA-108.*

## Hardware Components
- **Controller:** ESP32 (BLE + Wi-Fi)
- **Motion / Crash Sensor:** MPU6050 (impact G-force and tilt angle)
- **Vitals Sensor:** MAX30102 (pulse and SpO2, skin-side)
- **Alert & Cancel:** Buzzer for 15-second pre-alert warning; physical cancel button to stop false alarms
- **Power:** LiPo battery with USB charging

## Flow into ASHOKA-108
1. Wristband detects impact/tilt or vitals drop and starts a 15-second warning/cancel window.
2. If not cancelled, payload (GPS, injury/crash context, optional telemetry) goes to ASHOKA-108 routing.
3. Router skips nearest incapable hospitals, picks a capability-matched facility, and generates alert outputs.