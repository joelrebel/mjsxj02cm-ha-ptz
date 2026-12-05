# Home Assistant Integration Guide: Xiaomi Mi 360 (MJSXJ02CM) PTZ

This integration connects your de-clouded, locally operated Xiaomi Mi 360° 1080p camera to Home Assistant, providing:
- Real-time RTSP video streaming (`rtsp://<camera-ip>:8554/mainstream`).
- Pan and Tilt stepper motor controls (`left`, `right`, `up`, `down`).
- Gimbal calibration and re-centering.
- Native Lovelace D-pad controls for dashboards.

---

## 1. Installation

### Method A: 1-Click via HACS (Recommended)
[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=joelrebel&repository=mjsxj02cm-ha-ptz&category=integration)

Click the button above to open this repository in your local Home Assistant instance via HACS.

### Method B: 1-Line Terminal Install
Run inside your Home Assistant SSH / Terminal add-on:
```bash
curl -sSL https://raw.githubusercontent.com/joelrebel/mjsxj02cm-ha-ptz/master/tools/install_ha_plugin.sh | bash
```

### Method C: Manual Installation
1. Copy the `custom_components/mjsxj02cm_ptz` directory into your Home Assistant `<config_dir>/custom_components/` directory:
   ```bash
   cp -r custom_components/mjsxj02cm_ptz /path/to/homeassistant/config/custom_components/
   ```
2. Restart Home Assistant.

---

## 2. Configuration via UI

1. In Home Assistant, navigate to **Settings** -> **Devices & Services** -> **Add Integration**.
2. Search for **Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ**.
3. Fill in the configuration dialog:
   - **Camera Name**: e.g. `Living Room Camera`
   - **Camera IP Address**: Local IP of your camera (e.g. `192.168.1.120`)
   - **HTTP API Port**: `8080` (default)
   - **RTSP Port**: `8554` (default)
   - **RTSP Path**: `mainstream` (default)
4. Click Submit. A new Camera entity (`camera.living_room_camera`) and Device will be created.

---

## 3. Services Reference

### Service `mjsxj02cm_ptz.ptz_move`
Move camera stepper motors by a specific direction and step count.

**Parameters:**
- `entity_id`: Target camera entity (e.g. `camera.living_room_camera`).
- `direction`: One of `left`, `right`, `up`, `down`.
- `steps`: Integer from `1` to `50` (default `5`; ~172 total horizontal range, ~40 vertical range).

**YAML Example:**
```yaml
service: mjsxj02cm_ptz.ptz_move
target:
  entity_id: camera.living_room_camera
data:
  direction: left
  steps: 10
```

### Service `mjsxj02cm_ptz.calibrate`
Sweeps Pan and Tilt to physical limits and returns to center `(86, 20)`.

**YAML Example:**
```yaml
service: mjsxj02cm_ptz.calibrate
target:
  entity_id: camera.living_room_camera
```

---

## 4. Lovelace Dashboard Setup

Add the pre-configured D-pad card from `home_assistant/lovelace_card.yaml` to your dashboard:
1. Open your Lovelace Dashboard -> Edit Dashboard -> Add Card -> **Manual**.
2. Paste the contents of `lovelace_card.yaml`.
3. Adjust the `entity_id` to match your camera entity.

---

## 5. Low Latency Video (WebRTC / go2rtc)

For ultra-low latency (<200ms) video streaming in Home Assistant:
1. Install **go2rtc** (either as an Add-on or via HACS **WebRTC Camera** integration by AlexxIT).
2. Add the stream in `go2rtc.yaml`:
   ```yaml
   streams:
     living_room_cam:
       - rtsp://192.168.1.120:8554/mainstream
   ```
3. Use the `custom:webrtc-camera` card in Lovelace for instant playback without HLS buffering delay.
