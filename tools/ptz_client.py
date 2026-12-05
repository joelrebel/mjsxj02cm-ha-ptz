#!/usr/bin/env python3
"""
PTZ Test & Control Client for Xiaomi MJSXJ02CM Camera
Communicates via HTTP REST API (port 8080) or SSH fallback.

Usage:
    python3 ptz_client.py --host 192.168.1.120 left 10
    python3 ptz_client.py --host 192.168.1.120 right 10
    python3 ptz_client.py --host 192.168.1.120 up 5
    python3 ptz_client.py --host 192.168.1.120 down 5
    python3 ptz_client.py --host 192.168.1.120 calibrate
    python3 ptz_client.py --host 192.168.1.120 status
"""

import sys
import argparse
import urllib.request
import urllib.error
import json
import subprocess


def send_http_command(host, port, action, steps):
    url = f"http://{host}:{port}/cgi-bin/motor?&action={action}&steps={steps}"
    print(f"[*] Sending HTTP request: {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MJSXJ02CM-PTZ-Client"})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = response.read().decode("utf-8")
            print(f"[+] Response ({response.status}): {data}")
            try:
                parsed = json.loads(data)
                return parsed
            except json.JSONDecodeError:
                return {"raw": data}
    except urllib.error.URLError as e:
        print(f"[-] HTTP Error: {e}")
        return None


def send_ssh_command(host, action, steps):
    event_file = "/mnt/sdcard/hacks/motor-control/bin/event"
    cmd = ""
    if action == "calibrate":
        cmd = f"echo 'calibrate' > {event_file}"
    elif action == "left":
        cmd = f"echo 'pan forward {steps}' > {event_file}"
    elif action == "right":
        cmd = f"echo 'pan reverse {steps}' > {event_file}"
    elif action == "up":
        cmd = f"echo 'tilt forward {steps}' > {event_file}"
    elif action == "down":
        cmd = f"echo 'tilt reverse {steps}' > {event_file}"
    elif action == "status":
        cmd = f"cat /mnt/sdcard/hacks/motor-control/bin/status 2>/dev/null || echo 0"

    print(f"[*] Executing via SSH: ssh root@{host} \"{cmd}\"")
    try:
        result = subprocess.run(
            ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=4", f"root@{host}", cmd],
            capture_output=True,
            text=True,
            timeout=10,
        )
        print(f"[+] SSH Returncode: {result.returncode}")
        if result.stdout:
            print(f"[+] Output: {result.stdout.strip()}")
        if result.stderr:
            print(f"[-] Stderr: {result.stderr.strip()}")
        return result.returncode == 0
    except Exception as e:
        print(f"[-] SSH Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="MJSXJ02CM PTZ Test & Control Client")
    parser.add_argument("--host", required=True, help="Camera IP address or hostname")
    parser.add_argument("--port", type=int, default=8080, help="Camera HTTP port (default: 8080)")
    parser.add_argument("--ssh", action="store_true", help="Use SSH fallback instead of HTTP API")
    parser.add_argument(
        "action",
        choices=["left", "right", "up", "down", "calibrate", "status"],
        help="PTZ movement or calibration action",
    )
    parser.add_argument(
        "steps",
        nargs="?",
        type=int,
        default=5,
        help="Number of steps (default: 5; pan max ~172, tilt max ~40)",
    )

    args = parser.parse_args()

    if args.ssh:
        success = send_ssh_command(args.host, args.action, args.steps)
        sys.exit(0 if success else 1)
    else:
        resp = send_http_command(args.host, args.port, args.action, args.steps)
        if resp is None:
            print("[*] HTTP failed, attempting SSH fallback...")
            success = send_ssh_command(args.host, args.action, args.steps)
            sys.exit(0 if success else 1)
        sys.exit(0)


if __name__ == "__main__":
    main()
