# Xiaomi Mi 360° 1080p (MJSXJ02CM) Local PTZ & Home Assistant Integration

Transform your end-of-life **Xiaomi Mijia 360° 1080p** camera into a 100% local, de-clouded IP camera with native RTSP video streaming, Pan/Tilt (PTZ) motor control, and Home Assistant support.

Runs entirely from a microSD card — the camera's internal flash is untouched. Ejecting the card returns the camera to factory firmware.

---

## Prerequisites

Before flashing the microSD card, verify your hardware meets these requirements:

1. **Camera Model**: Xiaomi Mijia 360° 1080p (Model **`MJSXJ02CM`**, IPC009 / `chuangmi.camera.ipc009`).
   - *Check the physical sticker on the bottom of the camera base to confirm the model name.*
2. **Firmware Version**:
   - Supported: `3.4.2_0062` (vulnerable to SD boot hook) or `3.4.2_0077` (downgradable via `tf_recovery.img`).
   - ⚠️ **Firmware 4.0.9+ Warning**: Versions `4.0.9_0409` and above enforce cryptographic RSA signatures via libsodium in U-Boot and ignore unsigned SD recovery images. If your camera is already on `4.0.9+`, flashing requires hardware UART access or an SPI clip.
3. **MicroSD Card**:
   - 32 GB or smaller capacity (SDHC).
   - Formatted strictly as **FAT32** (single MBR partition; exFAT is unsupported).
4. **Power & Network**:
   - Standard 5V 1A / 2A micro-USB power adapter.
   - 2.4 GHz Wi-Fi network (5 GHz is not supported by the camera's MT7601U radio).

---

## What It Provides

- **100% Local / De-Clouded**: Terminates Xiaomi telemetry and cloud daemons (`miio_*`) on boot while keeping the hardware video encoder and stepper motor drivers active.
- **Dual Quality RTSP Streams**:
  - **High Definition (1080p)**: `rtsp://<camera-ip>:8554/mainstream` (1920x1088 @ 25fps)
  - **Standard Definition (360p)**: `rtsp://<camera-ip>:8554/substream` (640x360 @ 25fps)
- **Interactive Web Dashboard**: Accessible at `http://<camera-ip>:8080/` with live status, D-pad steering, keyboard shortcuts, video quality selector, and memory diagnostics.
- **On-Board SD Recording Toggle**: Enable or disable continuous loop recording (`miio_record`) to the microSD card directly from the web controls.
- **Configurable Auto-Reboot Cron**: Set scheduled automatic restarts (1h, 3h, 6h, 12h, 24h) to prevent Live555 buffer accumulation on the 64 MB RAM device.
- **Security-Hardened REST API**: Fast `/cgi-bin/motor` endpoint with strict character whitelisting and range clamping.
- **1-Click Home Assistant Integration**: Complete integration component with live video streaming, PTZ services, and Lovelace D-pad controls.
- **SSH Access**: Dropbear SSH server enabled on port 22.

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

### 1. Web Control Panel (Browser)
Open your browser to:
```
http://<camera-ip>:8080/
```

<p align="center">
  <img src="images/dashboard_preview.png" width="420" alt="Web Control Panel" />
</p>

- **Live Stream Selector**: Switch between 1080p Full HD and 360p Low Bandwidth with 1-click launch in VLC / player. Defaults to 360p for low network footprint.
- **D-Pad Controls**: Click directional buttons or use your keyboard **Arrow Keys** (Left/Right/Up/Down) to steer, and **Space / C** to center.
- **Step Size Slider**: Adjust step pulses from 1 to 50 (fine to fast).
- **Scheduled Auto-Reboot**: Pick an interval (1h, 3h, 6h, 12h, 24h) to keep memory fresh.
- **SD Card Recording**: Toggle local loop recording on or off with a single click.

### 2. Video Stream (RTSP)
Open the stream in VLC, MPV, Frigate, or go2rtc:
- **1080p HD**: `rtsp://<camera-ip>:8554/mainstream`
- **360p SD**: `rtsp://<camera-ip>:8554/substream`

### 3. PTZ Motor Control (REST API)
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

# Toggle Scheduled Auto-Reboot (interval: 1, 3, 6, 12, 24 hours)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=auto_reboot&state=on&interval=6"
curl "http://<camera-ip>:8080/cgi-bin/motor?action=auto_reboot&state=off"

# Toggle On-Board SD Card Loop Recording
curl "http://<camera-ip>:8080/cgi-bin/motor?action=recording&state=on"
curl "http://<camera-ip>:8080/cgi-bin/motor?action=recording&state=off"

# Check Status (returns motor limit status, free RAM, auto_reboot, and recording states)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=status"

# Recycle RTSP Stream (clears memory buffers without rebooting)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=restart_stream"
```

You can also use the included CLI tool:
```bash
python3 tools/ptz_client.py --host <camera-ip> left 20
python3 tools/ptz_client.py --host <camera-ip> calibrate
```

### 4. SSH Console
```bash
ssh admin@<camera-ip>
```
*(Default credentials are configured in `sdcard/hacks/ssh-server/config/config.json`).*

---

## Home Assistant Integration

### 1-Click Install via HACS
[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=joelrebel&repository=mjsxj02cm-ha-ptz&category=integration)

Click the button above to open this repository directly in your Home Assistant instance via HACS!

### Alternative: 1-Line Terminal Install
Run inside your Home Assistant SSH / Terminal add-on:
```bash
curl -sSL https://raw.githubusercontent.com/joelrebel/mjsxj02cm-ha-ptz/master/tools/install_ha_plugin.sh | bash
```

### Alternative: Manual Setup
1. Copy `custom_components/mjsxj02cm_ptz` into your Home Assistant `<config>/custom_components/` directory.
2. Restart Home Assistant.
3. In Home Assistant, go to **Settings** -> **Devices & Services** -> **Add Integration** -> Search for **Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ**.
4. Enter the camera IP address and select your desired video stream quality (defaults to `substream` 360p for low network load; or `mainstream` for 1080p Full HD).

---

### On-Screen Video Controls Overlay (Recommended Dashboard Card)

> **Why are buttons not inside the default pop-up dialog?**  
> When you click on a camera in Home Assistant, it opens the default "More Info" pop-up modal (`ha-more-info-camera`). By Home Assistant core design, this pop-up only displays the video feed. Integrations are not permitted by core Home Assistant to inject custom buttons into this default pop-up.

To get glowing, semi-transparent PTZ directional buttons placed **directly on top of the live camera stream** (like in commercial PTZ/CCTV software), add the **On-Screen Video Controls Card** to your dashboard:

1. In Home Assistant, open your dashboard (e.g. *Living Room*).
2. Click the three dots (or pencil icon) in the top-right corner -> **Edit Dashboard**.
3. Click **Add Card** -> scroll down to the bottom and select **Manual**.
4. Paste the following YAML (replace `camera.mi_360_camera` with your entity name):

```yaml
type: picture-elements
camera_image: camera.mi_360_camera
camera_view: live
elements:
  # Translucent background circle
  - type: icon
    icon: mdi:circle
    style:
      top: 50%
      left: 50%
      color: rgba(15, 23, 42, 0.45)
      transform: translate(-50%, -50%) scale(6)
      pointer-events: none

  # Tilt Up (Top)
  - type: icon
    icon: mdi:chevron-up-circle
    title: Tilt Up
    style:
      top: 25%
      left: 50%
      color: rgba(255, 255, 255, 0.85)
      transform: translate(-50%, -50%) scale(2.2)
      cursor: pointer
    tap_action:
      action: call-service
      service: button.press
      target:
        entity_id: button.mi_360_camera_tilt_up

  # Tilt Down (Bottom)
  - type: icon
    icon: mdi:chevron-down-circle
    title: Tilt Down
    style:
      top: 75%
      left: 50%
      color: rgba(255, 255, 255, 0.85)
      transform: translate(-50%, -50%) scale(2.2)
      cursor: pointer
    tap_action:
      action: call-service
      service: button.press
      target:
        entity_id: button.mi_360_camera_tilt_down

  # Pan Left (Left)
  - type: icon
    icon: mdi:chevron-left-circle
    title: Pan Left
    style:
      top: 50%
      left: 25%
      color: rgba(255, 255, 255, 0.85)
      transform: translate(-50%, -50%) scale(2.2)
      cursor: pointer
    tap_action:
      action: call-service
      service: button.press
      target:
        entity_id: button.mi_360_camera_pan_left

  # Pan Right (Right)
  - type: icon
    icon: mdi:chevron-right-circle
    title: Pan Right
    style:
      top: 50%
      left: 75%
      color: rgba(255, 255, 255, 0.85)
      transform: translate(-50%, -50%) scale(2.2)
      cursor: pointer
    tap_action:
      action: call-service
      service: button.press
      target:
        entity_id: button.mi_360_camera_pan_right

  # Center & Calibrate (Center Target)
  - type: icon
    icon: mdi:crosshairs-gps
    title: Calibrate & Center
    style:
      top: 50%
      left: 50%
      color: rgba(56, 189, 248, 0.95)
      transform: translate(-50%, -50%) scale(1.6)
      cursor: pointer
    tap_action:
      action: call-service
      service: button.press
      target:
        entity_id: button.mi_360_camera_calibrate_center
```

5. Click **Save**. You now have interactive on-screen PTZ buttons directly on the live camera view!

Full integration documentation is available in [`home_assistant/README.md`](home_assistant/README.md).

---

## Memory Management & Stream Stability

The camera has **64 MB of RAM and no swap**. In early community builds, the Live555-based `rtspserver` was known to accumulate packet buffers over continuous hours of streaming or upon abrupt client disconnects, eventually leading to stream freezes or out-of-memory lockups.

This project implements three safeguards:
1. **Configurable Scheduled Auto-Reboot**: Can be toggled on/off in the Web UI or via API with intervals of 1h, 3h, 6h, 12h, or 24h. When active, `crond` cleanly reboots the camera (`/sbin/reboot`), resetting kernel buffers and named pipes.
2. **On-Demand Stream Recycling**: If the stream ever drops frames, click **Restart Stream** in the Web UI or call `?action=restart_stream` to instantly restart `rtspserver` in <1 second without rebooting the camera.
3. **Optional SD Loop Recording**: Keep `miio_record` disabled unless needed to save ~2.5 MB of RAM and reduce SD card write fatigue.

---

## Security Considerations

- **Strict Input Whitelisting**: The `/cgi-bin/motor` CGI handler strips all shell metacharacters (`tr -cd 'a-zA-Z0-9=&_'`) and matches actions strictly against hardcoded literals. No raw user input is ever passed to subshells or file writes, preventing command injection and remote code execution.
- **Network Segmentation**: It is strongly recommended to place the camera on an isolated IoT VLAN without WAN egress.
- **Change Default SSH Password**: Update the password hash in `sdcard/hacks/ssh-server/config/config.json` before deploying on untrusted networks.
- **No WAN Port Forwarding**: Never expose ports 8080 (HTTP) or 8554 (RTSP) directly to the public internet. Access your camera remotely through Home Assistant or a secure VPN (WireGuard, Tailscale).

---

## Instant Revert / Factory Reset

To restore the camera to stock condition, simply remove the microSD card and power cycle. The camera will boot into standard factory firmware.

---

## Credits & Acknowledgements

This project builds on pioneering research and engineering from the open-source embedded camera community:

- **[telmomarques](https://github.com/telmomarques)**: Original author of `xiaomi-360-1080p-hacks`, establishing the SD-card factory mode exploit and runit service architecture.
- **[thewh1teagle](https://github.com/thewh1teagle)**: Reverse engineered `/mnt/data/lib/libdevice_kit.so` and developed the original `motord` C daemon for stepper motor control.
- **[aslafy-z](https://github.com/aslafy-z)**: Developed the Rust-based `control` tool, PTZ step tracking models, and motor calibration logic.
- **[tsunglung](https://github.com/tsunglung)**: Discovered UART pad pinouts, developed U-Boot flashing procedures, and preserved the compiled `ipc009_hack.zip` binary toolchain.
- **[666dsa666](https://github.com/666dsa666/mjsxj02cm-hacks)**: Authored comprehensive documentation on MStar MSC000A partition mapping, memory budgeting, and ONVIF integration.
- **[crckmc](https://github.com/crckmc)**: Author of `mija-framegrabber` for capturing encoded frames from the MStar hardware pipeline.
- **[Sungur Labs](https://sungurlabs.github.io/2021/07/14/Xiaomi-Smart-Camera-Recovering-Firmware-and-Backdooring.html)**: Published foundational research on recovering camera firmware and SPI flash dumping.

---

## License

MIT License. Upstream vendor libraries and compiled binaries remain the property of their respective authors.
