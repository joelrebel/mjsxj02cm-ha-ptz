# Master Execution Plan: MJSXJ02CM Local Control & Home Assistant Integration

This document is the living execution plan for converting the **Xiaomi Smart Camera 360° 1080p (MJSXJ02CM / IPC009)** to a local-only camera featuring RTSP streaming, PTZ motor control, and Home Assistant integration.

> **AGENT MANDATE:** Keep this file updated as phases progress, tasks are completed, or requirements evolve.

---

## 1. Phase Status Matrix

| Phase | Description | Status | Deliverables |
|---|---|---|---|
| **Phase 1** | Repository Setup & Tooling Foundation | `in_progress` | Standalone git repo, reusable tools (`sync_sdcard.sh`, `ptz_client.py`), governance docs |
| **Phase 2** | SD Card Assembly & De-clouding Configuration | `pending` | Reproducible `sdcard/` tree, `motord` activation, `manu.sh` cloud kill script |
| **Phase 3** | Physical SD Card Sync & Verification | `pending` | Sync payload onto `/mnt/usb1`, verify directory layout and permissions |
| **Phase 4** | Live Camera Boot & Motor Verification | `pending` | Camera boot on local LAN, SSH connectivity, live pan/tilt test via `motord` |
| **Phase 5** | Camera HTTP REST API for PTZ | `pending` | Lightweight CGI/HTTP daemon on camera translating web requests to motor movements |
| **Phase 6** | Home Assistant Custom Component & UI | `pending` | `custom_components/mjsxj02cm_ptz` with RTSP stream, PTZ service, and Lovelace card |
| **Phase 7** | System Hardening & Reboot Recovery | `pending` | 24h streaming stability, 64MB RAM leak checks, auto-recovery on power cycle |

---

## 2. Detailed Task Breakdown

### Phase 1: Repository Setup & Tooling Foundation
- [x] Create standalone git repository `mjsxj02cm-ha-ptz`.
- [x] Establish `AGENTS.md` with agent rules, hardware specs, and rollback mandates.
- [x] Create `plan.md` living task tracker.
- [x] Create `WORKLOG.md` work log.
- [ ] Create `tools/sync_sdcard.sh` to safely synchronize SD card payloads to `/mnt/usb1`.
- [ ] Create `tools/ptz_client.py` for testing motor commands over SSH or HTTP.
- [ ] Create `tools/test_stream.sh` for testing the RTSP video stream.

### Phase 2: SD Card Assembly & De-clouding Configuration
- [ ] Assemble master `sdcard/` structure inside `mjsxj02cm-ha-ptz/`:
  - `manu_test/manu.sh`: Boot entry script with cloud de-clouding commands.
  - `manu_test/configure_services.sh`: Service installer for `runit`.
  - `hacks/motor-control/`: `motord` ARMv7 binary + runit service launcher + `.enable`.
  - `hacks/rtsp-server/`: `rtspserver` ARMv7 binary + config + service launcher + `.enable`.
  - `hacks/framegrabber/`: `framegrabber` ARMv7 binary for IPC009.
  - `hacks/runit/`: Process supervisor binaries (`runsvdir`, `runsv`, `sv`, `chpst`).
  - `hacks/ssh-server/`: `dropbear` SSH daemon + service launcher + `.enable`.
- [ ] Configure `manu.sh` de-clouding sequence:
  ```sh
  perpctl -b /etc/perp down miio_cloud miio_agent miio_client miio_miss miio_nas miio_algo miio_record
  echo "127.0.0.1 de.ot.io.mi.com gm.iotcplatform.com api.io.mi.com ot.io.mi.com" >> /etc/hosts
  ```
- [ ] Disable memory-heavy unnecessary services (`websocket-stream-server`, `web-config-server`) to conserve RAM.

### Phase 3: Physical SD Card Sync & Verification
- [ ] Execute `tools/sync_sdcard.sh` to copy the payload to the mounted SD card (`/mnt/usb1`).
- [ ] Verify file presence, execute bits (`+x`), and line endings (`LF`).
- [ ] Perform clean unmount (`sync && sudo umount /mnt/usb1` or instruct user).

### Phase 4: Live Camera Boot & Motor Verification
- [ ] Insert SD card into camera and power on.
- [ ] Verify camera connects to Wi-Fi and obtains IP address (check DHCP/ARP).
- [ ] Connect via SSH: `ssh admin@<camera-ip>` or `root`.
- [ ] Verify `motord` is running in process table: `ps | grep motord`.
- [ ] Test motor calibration:
  ```sh
  echo "calibrate" > /mnt/sdcard/hacks/motor-control/bin/event
  ```
- [ ] Test directional moves:
  ```sh
  echo "pan forward 10" > /mnt/sdcard/hacks/motor-control/bin/event
  echo "tilt forward 5" > /mnt/sdcard/hacks/motor-control/bin/event
  ```
- [ ] Verify RTSP stream via `ffplay` or `tools/test_stream.sh`:
  `rtsp://<camera-ip>:8554/mainstream`

### Phase 5: Camera HTTP REST API for PTZ
- [ ] Deploy lightweight HTTP server or BusyBox HTTPD CGI script on camera to accept web requests:
  - `GET /api/motor/pan/forward/<steps>`
  - `GET /api/motor/pan/reverse/<steps>`
  - `GET /api/motor/tilt/forward/<steps>`
  - `GET /api/motor/tilt/reverse/<steps>`
  - `GET /api/motor/calibrate`
- [ ] Ensure API writes to `/mnt/sdcard/hacks/motor-control/bin/event` and reads `status`.

### Phase 6: Home Assistant Custom Component & UI
- [ ] Create `custom_components/mjsxj02cm_ptz/`:
  - `manifest.json`: Home Assistant integration metadata.
  - `config_flow.py`: UI setup flow (Host IP, RTSP port, API port, credentials).
  - `camera.py`: Camera platform with RTSP stream and PTZ service handling.
  - `services.yaml`: Service definitions (`mjsxj02cm_ptz.move`, `mjsxj02cm_ptz.calibrate`).
- [ ] Provide ready-to-import Lovelace dashboard card with video overlay and D-pad controls.
- [ ] Document setup in `home_assistant/README.md`.

### Phase 7: System Hardening & Reboot Recovery
- [ ] Confirm free RAM remains above 5 MB during 24h continuous RTSP streaming and PTZ movement.
- [ ] Power cycle camera to verify unattended reboot and re-connection without cloud dependencies.

---

## 3. Emergency Recovery Reference

- **Quick Reset (Level 1):** Remove SD card and reboot. Reverts to 100% stock firmware instantly.
- **Factory Flash (Level 2):** Put `tf_recovery.img` on FAT32 SD card, boot camera, wait for yellow LED to complete.
- **UART Flash (Level 3):** 115200 8N1 -> stop at `MStar #` -> `fatload` + `sf erase` + `sf write` `tf_recovery.img`.
- **SPI Clip (Level 4):** Flashrom with CH341A programmer on W25Q128 chip.
