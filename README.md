# Xiaomi Mi 360° 1080p (MJSXJ02CM) Local PTZ & Home Assistant Integration

Transform your end-of-life **Xiaomi Mijia 360° 1080p** camera into a 100% local, de-clouded IP camera with native RTSP video streaming, Pan/Tilt (PTZ) motor control, and Home Assistant support.

Runs entirely from a microSD card — the camera's internal flash is untouched. Ejecting the card returns the camera to stock firmware.

---

## What It Provides

- **100% Local / De-Clouded**: Shuts down all Xiaomi telemetry and cloud services (`miio_*`) on boot while keeping the hardware video encoder and stepper motor drivers active.
- **1080p RTSP Stream**: Low-latency H.264 video stream on port 8554 (`rtsp://<camera-ip>:8554/mainstream`).
- **Pan / Tilt Motor Control**: Security-hardened HTTP REST API on port 8080 (`/cgi-bin/motor`) with physical limit protection.
- **Home Assistant Custom Component**: Plug-and-play integration under `custom_components/mjsxj02cm_ptz/` with live video stream, `camera.ptz_move` & `camera.calibrate` service actions, and a pre-configured Lovelace D-pad card.
- **SSH Access**: Dropbear SSH daemon enabled on port 22 for debugging and management.

---

## Requirements

1. **Hardware**: Xiaomi Mijia 360° 1080p (Model **MJSXJ02CM**, IPC009).
2. **Firmware**: Version `3.4.2_0062` (factory vulnerable to SD boot hook). If on `3.4.2_0077`, downgrade using the official `tf_recovery.img`.
3. **Storage**: MicroSD card (32 GB or smaller), formatted as FAT32 (MBR single partition).

---

## Quick Setup

### 1. Flash the SD Card
Clone this repository and copy the contents of `sdcard/` to the root of your FAT32 microSD card:

```bash
git clone https://github.com/joelrebel/mjsxj02cm-ha-ptz.git
cd mjsxj02cm-ha-ptz

# Sync repository payload to your mounted SD card:
./tools/sync_sdcard.sh /path/to/sdcard/mount
```

*(Alternatively, copy `sdcard/manu_test` and `sdcard/hacks` directly to the SD card root).*

### 2. Boot the Camera
1. Power off the camera, insert the microSD card, and power on.
2. The camera boots, terminates cloud services, and starts RTSP, SSH, and the motor daemon.
3. Identify the camera's IP address on your local network (via your router's DHCP list or `arp -a`).

---

## How to Access

### 1. Video Stream (RTSP)
Open the stream in VLC, MPV, Frigate, or go2rtc:
```
rtsp://<camera-ip>:8554/mainstream
```

### 2. PTZ Motor Control (REST API)
Send HTTP GET requests to control the stepper motors:
```bash
# Pan Left / Right (steps: 1-50)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=left&steps=20"
curl "http://<camera-ip>:8080/cgi-bin/motor?action=right&steps=20"

# Tilt Up / Down
curl "http://<camera-ip>:8080/cgi-bin/motor?action=up&steps=10"
curl "http://<camera-ip>:8080/cgi-bin/motor?action=down&steps=10"

# Calibrate & Re-center
curl "http://<camera-ip>:8080/cgi-bin/motor?action=calibrate"

# Check Motor Boundary Status (0 = normal, 1 = limit reached)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=status"
```

You can also use the included CLI tool:
```bash
python3 tools/ptz_client.py --host <camera-ip> left 20
python3 tools/ptz_client.py --host <camera-ip> calibrate
```

### 3. SSH Console
```bash
ssh admin@<camera-ip>
```
*(Default credentials are set in `sdcard/hacks/ssh-server/config/config.json`).*

---

## Home Assistant Integration

1. Copy `custom_components/mjsxj02cm_ptz` into your Home Assistant `<config>/custom_components/` directory.
2. Restart Home Assistant.
3. In Home Assistant, go to **Settings** -> **Devices & Services** -> **Add Integration** -> Search for **Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ**.
4. Enter the camera IP address.
5. Add the ready-to-use D-pad controller card from `home_assistant/lovelace_card.yaml` to your dashboard.

Full integration documentation is available in [`home_assistant/README.md`](home_assistant/README.md).

---

## Instant Revert / Factory Reset

To restore the camera to stock condition, simply remove the microSD card and power cycle. The camera will boot into standard factory firmware.

---

## License

MIT License. See individual binary directories for upstream vendor library licenses.
