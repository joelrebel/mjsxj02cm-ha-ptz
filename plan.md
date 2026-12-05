# Master Execution Plan: MJSXJ02CM Local Control & Home Assistant Integration

This document is the living execution plan for converting the **Xiaomi Smart Camera 360° 1080p (MJSXJ02CM / IPC009)** to a local-only camera featuring RTSP streaming, PTZ motor control, and Home Assistant integration.

> **AGENT MANDATE:** Keep this file updated as phases progress, tasks are completed, or requirements evolve.

---

## 1. Phase Status Matrix

| Phase | Description | Status | Deliverables |
|---|---|---|---|
| **Phase 1** | Repository Setup & Tooling Foundation | `completed` | Standalone git repo, reusable tools (`sync_sdcard.sh`, `ptz_client.py`, `test_stream.sh`), governance docs |
| **Phase 2** | SD Card Assembly & De-clouding Configuration | `completed` | Reproducible `sdcard/` tree, `motord` activation, `manu.sh` cloud kill script |
| **Phase 3** | Physical SD Card Sync & Verification | `completed` | Sync payload onto physical microSD, verified layout and permissions, cleanly unmounted |
| **Phase 4** | Live Camera Boot & Motor Verification | `completed` | Camera online at 192.168.1.118, SSH active, live pan/tilt/calibrate verified |
| **Phase 5** | Camera HTTP REST API for PTZ | `completed` | `/cgi-bin/motor` REST handler + busybox `httpd` on port 8080 hot-deployed and verified |
| **Phase 6** | Home Assistant Custom Component & UI | `completed` | `custom_components/mjsxj02cm_ptz` with RTSP stream, PTZ services, and Lovelace D-pad card |
| **Phase 7** | System Hardening & Reboot Recovery | `in_progress` | 1080p RTSP stream verified, cloud services terminated, RAM leak checks verified |

---

## 2. Detailed Task Breakdown

### Phase 1: Repository Setup & Tooling Foundation
- [x] Create standalone git repository `mjsxj02cm-ha-ptz`.
- [x] Establish `AGENTS.md` with agent rules, hardware specs, and rollback mandates.
- [x] Create `plan.md` living task tracker.
- [x] Create `WORKLOG.md` work log.
- [x] Create `tools/sync_sdcard.sh` to safely synchronize SD card payloads to target SD card.
- [x] Create `tools/ptz_client.py` for testing motor commands over SSH or HTTP.
- [x] Create `tools/test_stream.sh` for testing the RTSP video stream.

### Phase 2: SD Card Assembly & De-clouding Configuration
- [x] Assemble master `sdcard/` structure inside `mjsxj02cm-ha-ptz/`:
  - `manu_test/manu.sh`: Boot entry script with cloud de-clouding commands.
  - `manu_test/configure_services.sh`: Service installer for `runit`.
  - `hacks/motor-control/`: `motord` ARMv7 binary + runit service launcher + `.enable`.
  - `hacks/rtsp-server/`: `rtspserver` ARMv7 binary + config + service launcher + `.enable`.
  - `hacks/framegrabber/`: `framegrabber` ARMv7 binary for IPC009.
  - `hacks/runit/`: Process supervisor binaries (`runsvdir`, `runsv`, `sv`, `chpst`).
  - `hacks/ssh-server/`: `dropbear` SSH daemon + service launcher + `.enable`.
- [x] Configure `manu.sh` de-clouding sequence:
  ```sh
  perpctl -b /etc/perp down miio_cloud miio_agent miio_client miio_miss miio_nas miio_algo miio_record
  echo "127.0.0.1 de.ot.io.mi.com gm.iotcplatform.com api.io.mi.com ot.io.mi.com" >> /etc/hosts
  ```
- [x] Disable memory-heavy unnecessary services (`websocket-stream-server`, `web-config-server`) to conserve RAM.

### Phase 3: Physical SD Card Sync & Verification
- [x] Execute `tools/sync_sdcard.sh` to copy the payload to the mounted SD card.
- [x] Verify file presence, execute bits, and line endings (`LF`).
- [x] Perform clean unmount (`udisksctl unmount`).

### Phase 4: Live Camera Boot & Motor Verification
- [x] Insert SD card into camera and power on.
- [x] Verify camera connects to Wi-Fi and obtains IP address (discovered on `192.168.1.118`).
- [x] Connect via SSH: `ssh admin@192.168.1.118` (credentials `admin:deadbeef`).
- [x] Verify `motord` is running in process table: `ps | grep motord` (confirmed running).
- [x] Test motor calibration:
  ```sh
  python3 tools/ptz_client.py --host 192.168.1.118 calibrate
  ```
- [x] Test directional moves:
  ```sh
  python3 tools/ptz_client.py --host 192.168.1.118 left 30
  python3 tools/ptz_client.py --host 192.168.1.118 right 30
  python3 tools/ptz_client.py --host 192.168.1.118 up 10
  python3 tools/ptz_client.py --host 192.168.1.118 down 10
  ```
- [x] Verify RTSP stream via `tools/test_stream.sh`:
  `rtsp://192.168.1.118:8554/mainstream` (H.264 1920x1088 @ 25fps verified).

### Phase 5: Camera HTTP REST API for PTZ
- [x] Deploy lightweight BusyBox HTTPD CGI script `/cgi-bin/motor` on camera:
  - `GET /cgi-bin/motor?action=left&steps=10`
  - `GET /cgi-bin/motor?action=right&steps=10`
  - `GET /cgi-bin/motor?action=up&steps=5`
  - `GET /cgi-bin/motor?action=down&steps=5`
  - `GET /cgi-bin/motor?action=calibrate`
  - `GET /cgi-bin/motor?action=status`
- [x] Ensure API writes to `/mnt/sdcard/hacks/motor-control/bin/event` and reads `status`.
- [x] Added `httpd` service launcher under `sdcard/hacks/motor-control/meta/service/httpd`.

### Phase 6: Home Assistant Custom Component & UI
- [x] Create `custom_components/mjsxj02cm_ptz/`:
  - `manifest.json`: Home Assistant integration metadata.
  - `config_flow.py`: UI setup flow (Host IP, RTSP port, API port, credentials).
  - `camera.py`: Camera platform with RTSP stream and PTZ service handling.
  - `services.yaml`: Service definitions (`mjsxj02cm_ptz.ptz_move`, `mjsxj02cm_ptz.calibrate`).
  - `strings.json`: UI configuration strings.
- [x] Provide ready-to-import Lovelace dashboard card with video overlay and D-pad controls (`home_assistant/lovelace_card.yaml`).
- [x] Document setup in `home_assistant/README.md`.

### Phase 7: System Hardening & Reboot Recovery
- [ ] Confirm free RAM remains above 5 MB during 24h continuous RTSP streaming and PTZ movement.
- [ ] Power cycle camera to verify unattended reboot and re-connection without cloud dependencies.

---

## 3. Emergency Recovery Reference

- **Quick Reset (Level 1):** Remove SD card and reboot. Reverts to 100% stock firmware instantly.
- **Factory Flash (Level 2):** Put `tf_recovery.img` on FAT32 SD card, boot camera, wait for yellow LED to complete.
- **UART Flash (Level 3):** 115200 8N1 -> stop at `MStar #` -> `fatload` + `sf erase` + `sf write` `tf_recovery.img`.
- **SPI Clip (Level 4):** Flashrom with CH341A programmer on W25Q128 chip.
