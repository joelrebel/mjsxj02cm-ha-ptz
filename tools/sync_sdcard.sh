#!/bin/bash
# Reusable tool: Sync repository SD card payload onto target microSD card
# Usage: ./tools/sync_sdcard.sh [/path/to/sdcard/mount]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
SOURCE_DIR="${REPO_DIR}/sdcard"
TARGET_DIR="${1:-/mnt/usb1}"

echo "=== MJSXJ02CM SD Card Sync Utility ==="
echo "Source: ${SOURCE_DIR}"
echo "Target: ${TARGET_DIR}"

if [ ! -d "${TARGET_DIR}" ]; then
    echo "ERROR: Target directory '${TARGET_DIR}' does not exist."
    echo "Please insert and mount your FAT32 microSD card first."
    exit 1
fi

if [ ! -d "${SOURCE_DIR}/hacks" ]; then
    echo "ERROR: Source directory '${SOURCE_DIR}/hacks' not found."
    exit 1
fi

# Check write access to target
USE_SUDO=""
if [ ! -w "${TARGET_DIR}" ]; then
    echo "Target directory is not directly writable by user. Using sudo..."
    USE_SUDO="sudo"
fi

echo "Copying manu_test boot hook..."
${USE_SUDO} mkdir -p "${TARGET_DIR}/manu_test"
${USE_SUDO} cp -vf "${SOURCE_DIR}/manu_test/manu.sh" "${TARGET_DIR}/manu_test/"
${USE_SUDO} cp -vf "${SOURCE_DIR}/manu_test/configure_services.sh" "${TARGET_DIR}/manu_test/"

echo "Copying hacks and services..."
${USE_SUDO} mkdir -p "${TARGET_DIR}/hacks"
${USE_SUDO} cp -rvf "${SOURCE_DIR}/hacks/"* "${TARGET_DIR}/hacks/"

echo "Ensuring file execution permissions on target..."
${USE_SUDO} chmod -R +x "${TARGET_DIR}/manu_test/"*.sh 2>/dev/null || true
${USE_SUDO} chmod -R +x "${TARGET_DIR}/hacks/"*/bin/* 2>/dev/null || true
${USE_SUDO} chmod -R +x "${TARGET_DIR}/hacks/"*/meta/service/* 2>/dev/null || true
${USE_SUDO} chmod -R +x "${TARGET_DIR}/hacks/motor-control/www/cgi-bin/"* 2>/dev/null || true

echo "Flushing disk write buffers (sync)..."
sync

echo "=== Sync Completed Successfully ==="
echo "MicroSD card at ${TARGET_DIR} is now up-to-date and ready for camera boot."
