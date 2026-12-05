# WORKLOG.md — Engineering Activity Log

This document records all engineering activities, attempts, successes, failures, and items in progress for the MJSXJ02CM camera local control and Home Assistant integration effort.

---

## [2026-12-05] Worklog Entry 3: Live Camera Verification, Parameter Parsing Fix & RTSP Stream Validation

### Objective
Connect to physical camera online at `192.168.1.118`, diagnose initial CGI query parsing error, verify SSH access with `admin:deadbeef`, test live Pan/Tilt/Calibrate motor movements, and validate the RTSP video stream.

### Actions Attempted & Results
1. **Initial Issue Diagnosis**:
   - `ptz_client.py --host 192.168.1.118 calibrate` returned:
     `{"result":"error","message":"Invalid parameters..."}`
   - **Root Cause**: Busybox `httpd` sets `QUERY_STRING` without a leading `?` (e.g. `action=calibrate&steps=5`). The regex in `get_param` looked for `.*[?&]$1=\([^&]*\).*`, which required a delimiter before the parameter name. The first parameter was therefore returning empty.
2. **Fixed Query Parser & Hot-Deployed to Camera**:
   - Updated `get_param` regex to `echo "&$QUERY_STRING&" | sed -n "s/.*[?&]$1=\([^&]*\)&.*/\1/p"`.
   - Used SSH credentials `admin:deadbeef` to connect via Python Pexpect.
   - Updated `/mnt/sdcard/hacks/motor-control/www/cgi-bin/motor` directly on the camera.
   - Updated `ptz_client.py` and Home Assistant `camera.py` to ensure robust request formatting.
3. **Live Motor Verification**:
   - Executed: `python3 tools/ptz_client.py --host 192.168.1.118 left 30` -> `{"result":"ok","cmd":"pan","dir":"forward","steps":30,"overflow":0}` (motor turned left).
   - Executed: `python3 tools/ptz_client.py --host 192.168.1.118 right 30` -> `{"result":"ok","cmd":"pan","dir":"reverse","steps":30,"overflow":0}` (motor turned right).
   - Executed: `python3 tools/ptz_client.py --host 192.168.1.118 up 10` -> `{"result":"ok","cmd":"tilt","dir":"forward","steps":10,"overflow":0}` (motor tilted up).
   - Executed: `python3 tools/ptz_client.py --host 192.168.1.118 down 10` -> `{"result":"ok","cmd":"tilt","dir":"reverse","steps":10,"overflow":0}` (motor tilted down).
   - Executed: `python3 tools/ptz_client.py --host 192.168.1.118 calibrate` -> `{"result":"ok","command":"calibrate"}` (camera swept to limits and centered).
4. **Live RTSP Stream Verification**:
   - Executed: `tools/test_stream.sh 192.168.1.118`.
   - Result:
     - TCP Port 8554: OPEN.
     - Codec: H.264
     - Resolution: 1920x1088
     - Frame Rate: 25 fps
     - Stream analysis: 100% SUCCESS.
5. **De-Clouding & Memory Optimization**:
   - Verified `fetch_av` runs uninterrupted as required for CMOS sensor and motor PWM drivers.
   - Verified `miio_*` cloud services are killed via `perpctl down`.
   - Added delayed supervisor loop to `manu.sh` so cloud daemons remain shut down after cold boot.
   - Measured free buffers/cache memory on camera: ~17.7 MB.

### Status of Tasks
- [x] Initial hardware boot and network discovery on `192.168.1.118`.
- [x] Fix query string parsing in `/cgi-bin/motor`.
- [x] SSH verification with `admin:deadbeef`.
- [x] Live Pan, Tilt, Calibrate motor validation.
- [x] Live 1080p RTSP video stream verification.
- [ ] Connect Home Assistant to `custom_components/mjsxj02cm_ptz` and test Lovelace D-pad controls.

---

## [2026-12-05] Worklog Entry 2: Payload Assembly, Tools, SD Card Sync & Home Assistant Component

### Objective
Assemble the complete reproducible SD card payload, create reusable host tooling, sync the physical microSD card, implement the HTTP PTZ REST endpoint, and build the custom Home Assistant component.

### Actions Attempted & Results
1. **Assembled `sdcard/` Master Payload**:
   - Pulled `motord` (ARMv7 ELF) and runit service into `sdcard/hacks/motor-control/`.
   - Included `rtspserver`, `framegrabber`, `dropbear`, and `runit` binaries.
   - Built custom `manu_test/manu.sh` with automatic de-clouding:
     - Kills `miio_cloud`, `miio_agent`, `miio_client`, `miio_miss`, `miio_nas`, `miio_algo`, `miio_record`.
     - Preserves `fetch_av` for sensor & stepper motor driver access.
     - Adds `/etc/hosts` blackhole for Xiaomi telemetry endpoints.
2. **Created Lightweight HTTP PTZ REST Handler**:
   - Implemented `sdcard/hacks/motor-control/www/cgi-bin/motor` (POSIX shell CGI script).
   - Translates `?action=left|right|up|down|calibrate&steps=N` directly to `motord`'s `event` file.
   - Added `sdcard/hacks/motor-control/meta/service/httpd` runit launcher to run BusyBox `httpd` on port 8080.
3. **Built Reusable Host Tooling (`tools/`)**:
   - `tools/sync_sdcard.sh`: Safe synchronization tool from repo to microSD mount.
   - `tools/ptz_client.py`: Python CLI test client communicating via HTTP REST (port 8080) with SSH fallback.
   - `tools/test_stream.sh`: RTSP probe tool for stream codec and latency verification.
4. **Physical MicroSD Card Update**:
   - **Challenge**: `/mnt/usb1` was originally mounted with root-only write permissions.
   - **Solution**: Used `udisksctl unmount` followed by `udisksctl mount` to mount `/dev/mmcblk0p1` at `/run/media/joel/8765-4321` with user write ownership.
   - **Sync**: Executed `tools/sync_sdcard.sh /run/media/joel/8765-4321`.
   - **RAM Optimization**: Removed `.enable` from `websocket-stream-server` and `web-config` on the physical SD card, saving ~30 MB of RAM on the 64 MB device.
   - **Clean Unmount**: Ran `sync && udisksctl unmount -b /dev/mmcblk0p1`.
5. **Built Home Assistant Custom Component**:
   - Created `custom_components/mjsxj02cm_ptz/`:
     - `manifest.json`: Component metadata, local polling, zero extra dependencies.
     - `const.py`: Domain, ports, and direction constants.
     - `__init__.py`: Registered global services `mjsxj02cm_ptz.ptz_move` and `mjsxj02cm_ptz.calibrate`.
     - `camera.py`: Camera entity providing native RTSP stream (`rtsp://<host>:8554/mainstream`) and PTZ methods.
     - `config_flow.py`: UI setup flow in Home Assistant (host, ports, path).
     - `services.yaml`: Detailed parameter descriptions for Home Assistant UI & automations.
     - `strings.json`: UI localization strings.
   - Designed complete Lovelace D-pad dashboard card (`home_assistant/lovelace_card.yaml`).
   - Documented setup guide and go2rtc low-latency streaming in `home_assistant/README.md`.

### Status of Tasks
- [x] Create standalone git repository `mjsxj02cm-ha-ptz`.
- [x] Assemble reproducible `sdcard/` tree with `motord` and de-clouding scripts.
- [x] Create reusable tools (`sync_sdcard.sh`, `ptz_client.py`, `test_stream.sh`).
- [x] Deploy and sync `motor-control` and de-clouding hooks to physical microSD card.
- [x] Build Home Assistant custom component and Lovelace card.
- [ ] Connect physical camera with synced SD card, verify IP, and test live motor movement.

### Next Immediate Action
Insert the microSD card into the camera, power on the device, detect its IP on `192.168.1.0/24`, and run `tools/ptz_client.py` to verify live Pan/Tilt motor movement.

---

## [2026-12-05] Worklog Entry 1: Project Initialization & SD Card Audit

### Objective
Inspect existing files, audit mounted SD card, initialize dedicated Git repository `mjsxj02cm-ha-ptz`, and structure master plan and recovery procedures.

### Key Discoveries
- `tf_recovery.img` verified to be factory `3.4.2_0062` firmware.
- Mounted SD card had all streaming and supervisor binaries, but `motor-control` was missing.
- Outlined four-tier emergency recovery protocol (Levels 1 through 4).
