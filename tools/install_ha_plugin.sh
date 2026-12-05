#!/usr/bin/env bash
# One-Click Installer for Xiaomi Mi 360 PTZ Home Assistant Integration
# Usage:
#   curl -sSL https://raw.githubusercontent.com/joelrebel/mjsxj02cm-ha-ptz/master/tools/install_ha_plugin.sh | bash
#   OR from repository: ./tools/install_ha_plugin.sh [/path/to/ha/config]

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}====================================================${NC}"
echo -e "${BLUE}   Xiaomi Mi 360 (MJSXJ02CM) PTZ Integration       ${NC}"
echo -e "${BLUE}         One-Click Home Assistant Installer         ${NC}"
echo -e "${BLUE}====================================================${NC}"

# Detect Home Assistant configuration directory
TARGET_CONFIG="${1}"

if [ -z "${TARGET_CONFIG}" ]; then
    POSSIBLE_DIRS=(
        "/config"
        "/homeassistant"
        "${HOME}/.homeassistant"
        "/usr/share/hassio/homeassistant"
        "/var/lib/homeassistant"
        "$(pwd)/config"
    )

    for dir in "${POSSIBLE_DIRS[@]}"; do
        if [ -d "${dir}" ] && [ -f "${dir}/configuration.yaml" ]; then
            TARGET_CONFIG="${dir}"
            break
        fi
    done

    # If still not found, check if running inside HA container with /config
    if [ -z "${TARGET_CONFIG}" ] && [ -d "/config" ]; then
        TARGET_CONFIG="/config"
    fi
fi

if [ -z "${TARGET_CONFIG}" ]; then
    echo -e "${YELLOW}[!] Could not automatically detect Home Assistant configuration directory.${NC}"
    echo -e "Please specify your configuration directory as an argument:"
    echo -e "  $0 /path/to/homeassistant/config"
    exit 1
fi

echo -e "${GREEN}[+] Target Home Assistant directory:${NC} ${TARGET_CONFIG}"

CUSTOM_COMPONENTS_DIR="${TARGET_CONFIG}/custom_components"
DEST_DIR="${CUSTOM_COMPONENTS_DIR}/mjsxj02cm_ptz"

mkdir -p "${DEST_DIR}"

# Check if script is running from the repository clone
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" 2>/dev/null && pwd || echo "")"
LOCAL_SRC="$(cd "${SCRIPT_DIR}/../custom_components/mjsxj02cm_ptz" 2>/dev/null && pwd || echo "")"

if [ -n "${LOCAL_SRC}" ] && [ -d "${LOCAL_SRC}" ]; then
    echo -e "${BLUE}[*] Installing from local repository files...${NC}"
    cp -rvf "${LOCAL_SRC}/"* "${DEST_DIR}/"
else
    echo -e "${BLUE}[*] Downloading latest release from GitHub...${NC}"
    REPO_RAW="https://raw.githubusercontent.com/joelrebel/mjsxj02cm-ha-ptz/master/custom_components/mjsxj02cm_ptz"
    FILES=(
        "__init__.py"
        "button.py"
        "camera.py"
        "config_flow.py"
        "const.py"
        "manifest.json"
        "number.py"
        "services.yaml"
        "strings.json"
        "switch.py"
    )

    for file in "${FILES[@]}"; do
        echo -e "  -> Fetching ${file}..."
        curl -sSL -f "${REPO_RAW}/${file}" -o "${DEST_DIR}/${file}" || {
            echo -e "${RED}[-] Failed to download ${file}${NC}"
            exit 1
        }
    done
fi

# Ensure permissions
chmod -R 755 "${DEST_DIR}"

echo -e "\n${GREEN}[✓] Installation Complete!${NC}"
echo -e "${BLUE}----------------------------------------------------${NC}"
echo -e "Next steps to finish setup:"
echo -e "  1. Restart Home Assistant (${YELLOW}Developer Tools -> Restart${NC})."
echo -e "  2. Go to ${YELLOW}Settings -> Devices & Services -> Add Integration${NC}."
echo -e "  3. Search for ${GREEN}Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ${NC}."
echo -e "  4. Enter your camera IP and click Submit."
echo -e "${BLUE}----------------------------------------------------${NC}"
