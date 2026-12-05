#!/bin/bash
# Reusable tool: Test camera RTSP stream connectivity and codec information
# Usage: ./tools/test_stream.sh <camera-ip> [port] [path]

set -e

HOST="${1}"
PORT="${2:-8554}"
PATH_NAME="${3:-mainstream}"

if [ -z "${HOST}" ]; then
    echo "Usage: $0 <camera-ip> [port: 8554] [path: mainstream]"
    exit 1
fi

RTSP_URL="rtsp://${HOST}:${PORT}/${PATH_NAME}"

echo "=== MJSXJ02CM RTSP Stream Test Utility ==="
echo "Target: ${RTSP_URL}"

# 1. TCP Port probe
echo -n "[*] Probing TCP port ${PORT}... "
if nc -z -w 3 "${HOST}" "${PORT}" 2>/dev/null; then
    echo "OPEN"
else
    echo "FAILED (Port closed or camera unreachable)"
    exit 1
fi

# 2. ffprobe inspection if available
if command -v ffprobe >/dev/null 2>&1; then
    echo "[*] Analyzing stream with ffprobe (timeout 10s)..."
    ffprobe -v error -rtsp_transport tcp -select_streams v:0 \
            -show_entries stream=codec_name,width,height,avg_frame_rate,bit_rate \
            -of default=noprint_wrappers=1 "${RTSP_URL}" || {
        echo "[-] ffprobe connection failed. Stream may still be initializing."
        exit 1
    }
    echo "[+] Stream analysis successful!"
elif command -v cvlc >/dev/null 2>&1; then
    echo "[*] ffprobe not found. Testing with cvlc..."
    timeout 5 cvlc --vout dummy "${RTSP_URL}" vlc://quit || true
else
    echo "[*] ffprobe / ffmpeg not installed on host. Basic RTSP handshake probe via curl:"
    curl -s -m 5 -X OPTIONS "${RTSP_URL}" || true
fi

echo "=== Stream Test Completed ==="
