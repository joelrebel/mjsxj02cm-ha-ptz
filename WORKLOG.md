# WORKLOG.md — Engineering Activity Log

This document records all engineering activities, attempts, successes, failures, and items in progress for the MJSXJ02CM camera local control and Home Assistant integration effort.

---

## [2026-12-05] Worklog Entry 1: Project Initialization & SD Card Audit

### Objective
Inspect the existing files, audit the mounted SD card (`/mnt/usb1`), initialize the dedicated Git repository `mjsxj02cm-ha-ptz`, and structure the master plan and recovery procedures.

### Actions Attempted
1. Inspected `/mnt/data/home/joel/projects/mi_camera_root/`:
   - Identified `tf_recovery.img` (16,318,544 bytes, MD5 `993283ef386720595e42743a65c56ad2`), confirmed to be the factory `3.4.2_0062` firmware image.
   - Checked `README.md`: notes current firmware `3.4.2_0077`, which is vulnerable to `tf_recovery.img` downgrade without RSA signature checks.
2. Audited mounted microSD card at `/mnt/usb1`:
   - Confirmed partition `/dev/mmcblk0p1` mounted at `/mnt/usb1` (vfat, 30 GB capacity).
   - Found previous rooting and hack deployment:
     - `rtsp-server/bin/rtspserver` present.
     - `framegrabber/bin/ipc009/framegrabber` present.
     - `runit/bin/` process supervisor present.
     - `ssh-server/bin/dropbear` present with configured credentials.
     - `log/diagnosis.txt` confirmed successful boot on camera with `fetch_av` and `miio_*` perp services.
   - **Critical Discovery:** `motor-control` was never deployed to this SD card! The `sdcard/hacks/motor-control/bin/motord` binary was in the parent repo but absent on `/mnt/usb1`.
3. Initialized dedicated repository `mjsxj02cm-ha-ptz`:
   - Created Git repository.
   - Drafted `.gitignore`, `AGENTS.md`, and `plan.md`.
   - Outlined four-tier emergency recovery protocol (Levels 1 through 4).

### Status of Tasks
- [x] Create standalone git repository `mjsxj02cm-ha-ptz`.
- [x] Create `.gitignore`.
- [x] Draft `AGENTS.md` and `plan.md`.
- [x] Establish `WORKLOG.md`.
- [ ] Create reusable tools (`tools/sync_sdcard.sh`, `tools/ptz_client.py`, `tools/test_stream.sh`).
- [ ] Assemble complete reproducible `sdcard/` tree with `motord` and de-clouding hooks.

### Next Steps
1. Create `README.md`.
2. Implement reusable tools in `tools/`.
3. Assemble the master `sdcard/` payload in `mjsxj02cm-ha-ptz/sdcard/`.
4. Sync to `/mnt/usb1`.
