# AGENTS.md — AI Agent Operating Instructions & Architecture

This repository contains the standalone de-clouding, Pan/Tilt/Zoom (PTZ) motor control, and Home Assistant integration stack for the **Xiaomi Smart Camera 360° 1080p (Model MJSXJ02CM / IPC009)**.

All autonomous AI agents working in this repository must strictly adhere to the rules, architecture guidelines, and safety constraints specified below.

---

## 1. Core Operating Mandates for Agents

### Mandate 1: Maintain the Living Master Plan (`plan.md`)
- `plan.md` is the living master tracker.
- **Before taking any action:** Check `plan.md` to identify the active phase and pending tasks.
- **During execution:** Keep status updated (`pending` -> `in_progress` -> `completed`).
- **Upon completion of an item:** Check off tasks immediately and record key findings.

### Mandate 2: Maintain the Detailed Worklog (`WORKLOG.md`)
- `WORKLOG.md` is the append-only history of engineering activities.
- Record:
  - Timestamp / Entry title.
  - What was attempted (commands, code, config changes).
  - What succeeded and what failed (with exact error logs or symptoms).
  - What is currently in progress and immediate next actions.

### Mandate 3: Reusable Tooling Must Live in `tools/`
- NEVER write disposable throwaway scripts in `/tmp` or run ad-hoc command blocks without preserving them.
- Any automation, sync, verification, or communication script must be saved into `tools/`, made executable, documented, and committed to git.
- Example tools:
  - `tools/sync_sdcard.sh`: Synchronizes repository SD card tree safely to the mounted SD card (`/mnt/usb1`).
  - `tools/ptz_client.py`: Issues CLI and REST Pan/Tilt/Calibrate commands to test live motor movement.
  - `tools/test_stream.sh`: Validates RTSP video streaming and latency.

### Mandate 4: Frequent & Meaningful Git Commits
- Commit progress periodically after finishing logical units of work.
- Do not let changes accumulate uncommitted.
- Write concise, conventional commit messages (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`).

### Mandate 5: Respect the 64 MB Hardware Memory Budget
- The camera runs on an MStar MSC000A Cortex-A7 with strictly **64 MB RAM and NO swap**.
- Never attempt to install or execute heavy runtimes (Node.js, full Python interpreters, large Go daemons).
- All camera-side software must be lightweight C binaries, POSIX `/bin/sh` scripts, or tiny static binaries.

---

## 2. Target Hardware Specifications

| Item | Specification | Notes |
|---|---|---|
| **Model** | Xiaomi Mijia 360° 1080p (**MJSXJ02CM**) | Model Type IPC009 (`chuangmi.camera.ipc009`) |
| **SoC** | MStar **MSC000A** (`INFINITY3 MSC000A-S03A-64M`) | Single-core ARMv7 Cortex-A7 |
| **RAM** | 64 MB DDR2/3 | System free RAM under stock load is only ~1.5 - 10 MB |
| **Storage** | 16 MB SPI NOR Flash (Winbond W25Q128) | Partition `mtd2` is SquashFS (read-only) |
| **SD Slot** | MicroSD (FAT32 formatted, single MBR partition) | Mounted at `/mnt/sdcard` on camera |
| **Target Firmware** | `3.4.2_0062` | Auto-executes `/mnt/sdcard/manu_test/manu.sh` on boot |
| **UART Interface** | 115200 8N1, 3.3V logic | Pads: `TXO`, `RXO`, `GND` near SPI flash chip |

---

## 3. Architecture & Subsystems

```
                                      [ Physical Camera ]
                                               │
               ┌───────────────────────────────┴───────────────────────────────┐
               │                                                               │
     [ Hardware Pipeline ]                                           [ MicroSD Storage ]
               │                                                               │
      fetch_av (perp daemon)                                         /mnt/sdcard/manu_test/
   ├── Drives CMOS sensor & H.265/H.264 encoder                                └── manu.sh (Boot hook)
   └── Exposes /mnt/data/lib/libdevice_kit.so                                          │
               │                                                                       ▼
   ┌───────────┴───────────┐                                                1. Kill miio cloud daemons
   │                       │                                                2. Blackhole cloud domains
   ▼                       ▼                                                3. Launch runsvdir
[ Video FIFOs ]      [ Stepper Motors ]                                                │
   │ (named pipes)         │                                            ┌──────────────┴──────────────┐
   ▼                       ▼                                            ▼                             ▼
framegrabber            motord (C daemon)                          rtspserver                     dropbear
(grabs frames)     (inotify on 'event' file)                    (Live555 RTSP)                  (SSH server)
   │                       │                                       Port 8554                       Port 22
   ▼                       ▼                                           │                              │
rtsp://camera:8554/    HTTP REST API / CGI                             │                              │
        │                       │                                      │                              │
        └───────────────────────┼──────────────────────────────────────┘                              │
                                │                                                                     │
                                ▼                                                                     ▼
                   [ Home Assistant Integration ]                                          [ Dev CLI & Tools ]
                   ├── Video: RTSP Stream (go2rtc / WebRTC)                                ├── ptz_client.py
                   ├── Controls: PTZ Pan/Tilt / Calibrate                                  └── sync_sdcard.sh
                   └── UI: Lovelace D-pad Camera Card
```

### Motor Hardware Interface (`libdevice_kit.so`)
The vendor hardware library `/mnt/data/lib/libdevice_kit.so` controls both steppers:
- `motor_init()`, `motor_exit()`
- `motor_h_dir_set(dir)` (0=right, 1=left), `motor_h_dist_set(steps)`, `motor_h_move()`, `motor_h_stop()`
- `motor_v_dir_set(dir)` (0=down, 1=up), `motor_v_dist_set(steps)`, `motor_v_move()`, `motor_v_stop()`

`motord` watches an `event` file using `inotify` and executes:
- `pan forward <steps>` / `pan reverse <steps>`
- `tilt forward <steps>` / `tilt reverse <steps>`
- `calibrate`

---

## 4. Emergency Recovery & Rollback Mandates

Every agent must be aware of the 4 recovery levels before touching hardware or files:

1. **Level 1 (Zero-Risk Hack Revert):**
   - Eject the microSD card and reboot. Camera boots 100% clean stock firmware since internal rootfs is unmodified.
2. **Level 2 (Full Firmware Re-flash via SD):**
   - Place `tf_recovery.img` (MD5 `993283ef386720595e42743a65c56ad2`) on root of FAT32 SD card.
   - Power on with SD inserted -> yellow LED solid for ~3-5 mins -> auto-reboot to factory state.
3. **Level 3 (U-Boot UART Recovery):**
   - Connect UART at 115200 8N1. Spam `Enter` during power-on to reach `MStar #` prompt.
   - Run: `fatload mmc 0:1 0x21000000 tf_recovery.img && sf probe 0 && sf erase 0x0 0x1000000 && sf write 0x21000000 0x0 0x1000000 && reset`.
4. **Level 4 (Direct SPI Flash Programmer):**
   - Attach CH341A programmer with SOIC8 test clip to the W25Q128 flash chip.
   - Flash: `flashrom -p ch341a_spi -c W25Q128.V -w tf_recovery.img`.
