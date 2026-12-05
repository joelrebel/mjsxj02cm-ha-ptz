# Xiaomi Mi 360° 1080p (MJSXJ02CM) Local PTZ & Home Assistant Integration

Transform your end-of-life **Xiaomi Mijia 360° 1080p** camera into a 100% local, de-clouded IP camera with native RTSP video streaming, Pan/Tilt (PTZ) motor control, and Home Assistant support.

Runs entirely from a microSD card — the camera's internal flash is untouched. Ejecting the card returns the camera to factory firmware.

---

## What It Provides

- **100% Local / De-Clouded**: Shuts down all Xiaomi telemetry and cloud services (`miio_*`) on boot while keeping the hardware video encoder and stepper motor drivers active.
- **1080p RTSP Stream**: Low-latency H.264 video stream on port 8554 (`rtsp://<camera-ip>:8554/mainstream`).
- **Interactive Web UI**: Built-in responsive dashboard on port 8080 (`http://<camera-ip>:8080/`) with directional D-pad controls, keyboard shortcuts, and live memory status.
- **Security-Hardened REST API**: Fast CGI endpoint (`/cgi-bin/motor`) with strict character whitelisting and physical limit clamping.
- **Home Assistant Custom Component**: Drop-in integration under `custom_components/mjsxj02cm_ptz/` with live video streaming, `camera.ptz_move` & `camera.calibrate` actions, and a pre-configured Lovelace D-pad card.
- **Memory Leak Protection**: Built-in 6-hour auto-reboot cron toggle and 1-click RTSP stream recycler.
- **SSH Access**: Dropbear SSH daemon enabled on port 22 for debugging and management.

---

## Requirements

1. **Hardware**: Xiaomi Mijia 360° 1080p (Model **MJSXJ02CM**, IPC009).
2. **Firmware**: Version `3.4.2_0062` (vulnerable to SD boot hook). If currently on `3.4.2_0077`, downgrade using the official `tf_recovery.img`.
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

### 1. Web Control Panel (Browser)
Open your browser to:
```
http://<camera-ip>:8080/
```
- **D-Pad Controls**: Click directional buttons or use your keyboard **Arrow Keys** (Left/Right/Up/Down) to steer, and **Space / C** to center.
- **Step Size Slider**: Adjust step pulses from 1 to 50 (fine to fast).
- **RTSP Stream Launcher**: 1-click launch in VLC / MPV, or copy stream URL.
- **Memory & Auto-Reboot**: Live free RAM display and a toggle for the 6-hour auto-reboot cron.

### 2. Video Stream (RTSP)
Open the stream in VLC, MPV, Frigate, or go2rtc:
```
rtsp://<camera-ip>:8554/mainstream
```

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

# Check Status (0 = normal, 1 = limit reached; returns free memory & auto_reboot state)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=status"

# Recycle RTSP Stream (clears memory buffers without rebooting)
curl "http://<camera-ip>:8080/cgi-bin/motor?action=restart_stream"

# Enable / Disable 6-Hour Scheduled Auto-Reboot
curl "http://<camera-ip>:8080/cgi-bin/motor?action=auto_reboot&state=on"
curl "http://<camera-ip>:8080/cgi-bin/motor?action=auto_reboot&state=off"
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
*(Default credentials are set in `sdcard/hacks/ssh-server/config/config.json`).*

---

## Memory Management & Stream Stability

The camera has **64 MB of RAM and no swap**. In early community builds, the Live555-based `rtspserver` was known to accumulate packet buffers over continuous hours of streaming or upon abrupt client disconnects, eventually leading to stream freezes or out-of-memory lockups.

This project implements three safeguards:
1. **Unused Encoders Disabled**: The secondary `substream` encoder has been stopped by default, halving buffer memory consumption.
2. **6-Hour Scheduled Auto-Reboot**: Can be toggled on/off in the Web UI or via API (`?action=auto_reboot&state=on`). When enabled, a lightweight `crond` job cleanly reboots the camera every 6 hours (`0 */6 * * * /sbin/reboot`), resetting kernel memory and named pipes.
3. **On-Demand Stream Recycling**: If the stream ever drops frames, click **Restart Stream** in the Web UI or call `?action=restart_stream` to instantly restart `rtspserver` in <1 second without rebooting the camera.

---

## Security Considerations

- **Strict Input Whitelisting**: The `/cgi-bin/motor` CGI handler strips all shell metacharacters (`tr -cd 'a-zA-Z0-9=&_'`) and matches actions strictly against hardcoded literals. No raw user input is ever passed to subshells or file writes, preventing command injection and remote code execution.
- **Network Segmentation**: It is strongly recommended to place the camera on an isolated IoT VLAN without WAN egress.
- **Change Default SSH Password**: Update the password hash in `sdcard/hacks/ssh-server/config/config.json` before deploying on untrusted networks.
- **No WAN Port Forwarding**: Never expose ports 8080 (HTTP) or 8554 (RTSP) directly to the public internet. Access your camera remotely through Home Assistant or a secure VPN (WireGuard, Tailscale).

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
