# Xiaomi Mi 360° 1080p (MJSXJ02CM) Local Control & Home Assistant Integration

This repository contains the standalone firmware tooling, de-clouding scripts, Pan/Tilt (PTZ) motor control daemon, and Home Assistant custom integration for the **Xiaomi Mijia 360° 1080p Smart Camera** (Model `MJSXJ02CM`, IPC009 / `chuangmi.camera.ipc009`).

---

## Key Features

- **100% Local Operation**: Completely severs Xiaomi/Mijia cloud services (`miio_cloud`, `miio_agent`, telemetry) without breaking video hardware encoding.
- **PTZ Motor Control**: Restores direct Pan and Tilt stepper motor control via local CLI, HTTP REST API, and Home Assistant service calls.
- **High-Definition RTSP Streaming**: Streams H.264/H.265 video locally (`rtsp://<camera-ip>:8554/mainstream`) with low latency.
- **Home Assistant Custom Component**: Plug-and-play integration providing real-time camera stream, D-pad directional controls, step-size tuning, and calibration presets.
- **Zero-Risk SD-Card Architecture**: The camera's internal flash is not modified; ejecting the SD card instantly returns the camera to stock firmware.

---

## Hardware Specification

| Parameter | Value |
|---|---|
| **Model** | Xiaomi Mijia 360° 1080p (**MJSXJ02CM** / IPC009) |
| **SoC** | MStar **MSC000A** (`INFINITY3 MSC000A-S03A-64M`), ARMv7 Cortex-A7 |
| **RAM** | 64 MB DDR (No swap — lightweight footprint is essential) |
| **Flash** | 16 MB SPI NOR Flash (Winbond W25Q128) |
| **Exploit Target** | Firmware `3.4.2_0062` (Auto-runs `/mnt/sdcard/manu_test/manu.sh`) |
| **UART Port** | 115200 8N1, 3.3V logic (Pads: `TXO`, `RXO`, `GND`) |

---

## Repository Structure

```
mjsxj02cm-ha-ptz/
├── AGENTS.md               # Guidelines & operating mandates for AI agents
├── plan.md                 # Living master plan and phase checklist
├── WORKLOG.md              # Historical activity log of all attempts & findings
├── README.md               # Project documentation
├── tools/                  # Reusable host scripts
│   ├── sync_sdcard.sh      # Syncs repository payload onto mounted SD card
│   ├── ptz_client.py       # CLI tool to control Pan/Tilt/Calibrate
│   └── test_stream.sh      # RTSP video stream verification tool
├── sdcard/                 # Master reproducible SD card payload
│   ├── manu_test/          # Boot entry point (manu.sh) & service installer
│   └── hacks/              # motor-control, rtsp-server, framegrabber, runit, ssh-server
└── custom_components/      # Home Assistant integration
    └── mjsxj02cm_ptz/      # Custom component exposing video stream & PTZ controls
```

---

## Quick Start

### 1. Preparing the SD Card
1. Format a microSD card (<= 32 GB) to FAT32.
2. If your camera is on firmware `3.4.2_0077`, copy `tf_recovery.img` to the card, boot the camera to downgrade to `3.4.2_0062`, then delete `tf_recovery.img`.
3. Use the sync tool to install the hack payload:
   ```bash
   ./tools/sync_sdcard.sh /mnt/usb1
   ```

### 2. Booting the Camera
1. Insert the microSD card into the camera and power on.
2. The camera will execute `manu_test/manu.sh`, terminate Xiaomi cloud services, start RTSP streaming on port 8554, and start the motor control daemon.
3. Access via SSH:
   ```bash
   ssh root@<camera-ip>
   ```

### 3. Testing Motor Movement
Run the included python test client:
```bash
python3 tools/ptz_client.py --host <camera-ip> calibrate
python3 tools/ptz_client.py --host <camera-ip> left 10
python3 tools/ptz_client.py --host <camera-ip> up 5
```

---

## Emergency Recovery

- **Level 1 (Quick Reset)**: Remove the SD card and power cycle. The camera boots into 100% clean factory firmware.
- **Level 2 (SD Re-flash)**: Put `tf_recovery.img` on a FAT32 SD card, boot up, and wait for the solid yellow LED sequence to finish (3-5 minutes).
- **Level 3 (UART Console)**: Connect at 115200 8N1, stop autoboot, and write `tf_recovery.img` via U-Boot SPI flash commands.
