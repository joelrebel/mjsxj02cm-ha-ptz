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
   - **RTSP Path**: `substream` (default 360p low bandwidth; or select `mainstream` for 1080p Full HD)
4. Click Submit. A new Camera entity (`camera.living_room_camera`), controls, and Device will be created.

---

## 3. Native App Entities & Controls

When added, the integration automatically creates native Home Assistant controls visible in the **Home Assistant Companion Mobile App** and web UI:

| Entity Type | Entity Name | Description |
|---|---|---|
| **Camera** | `camera.<name>` | Live video stream (defaults to 360p substream). |
| **Button** | `button.<name>_pan_left` | Pan camera left. |
| **Button** | `button.<name>_pan_right` | Pan camera right. |
| **Button** | `button.<name>_tilt_up` | Tilt camera up. |
| **Button** | `button.<name>_tilt_down` | Tilt camera down. |
| **Button** | `button.<name>_calibrate_center` | Sweep motors and re-center. |
| **Button** | `button.<name>_restart_video_stream` | Recycle RTSP process without rebooting. |
| **Number** | `number.<name>_ptz_step_size` | Slider to adjust movement step size (1 to 50, default 15). |
| **Switch** | `switch.<name>_scheduled_auto_reboot` | Toggle 6-hour automatic reboot cron. |
| **Switch** | `switch.<name>_sd_card_recording` | Toggle on-board SD card loop recording. |

> **Note on Zoom**: The Xiaomi MJSXJ02CM hardware has a **fixed-focal-length prime lens** with only two physical stepper motors (Pan and Tilt). There is no motorized optical zoom assembly. Digital zoom is supported natively in the Home Assistant companion app (pinch-to-zoom on the live camera stream).

---

## 4. Services Reference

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

## 5. Lovelace Dashboard Setup: On-Screen Controls Overlay

Home Assistant's pop-up "More Info" dialog only renders the raw camera stream. To get touch-friendly PTZ controls placed **directly on top of the live camera feed** (as shown in CCTV / PTZ viewer software), add the **On-Screen Video Controls Card** to your dashboard:

1. In Home Assistant, open your dashboard view (e.g. *Living Room*).
2. Click the three dots (or pencil icon) in the top-right corner -> **Edit Dashboard**.
3. Click **Add Card** -> scroll to the bottom and select **Manual**.
4. Paste the YAML from [`home_assistant/lovelace_card.yaml`](lovelace_card.yaml) (Option 1: On-Screen Overlay).
5. Adjust `camera.mi_360_camera` and button entity IDs to match your device.
6. Click **Save**. You will now have glowing directional controls layered directly on top of the live video view!

---

## 6. Low Latency Video (WebRTC / go2rtc)

For ultra-low latency (<200ms) video streaming in Home Assistant:
1. Install **go2rtc** (either as an Add-on or via HACS **WebRTC Camera** integration by AlexxIT).
2. Add the stream in `go2rtc.yaml`:
   ```yaml
   streams:
     living_room_cam:
       - rtsp://192.168.1.120:8554/mainstream
   ```
3. Use the `custom:webrtc-camera` card in Lovelace for instant playback without HLS buffering delay.
