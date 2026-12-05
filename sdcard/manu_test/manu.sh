#!/bin/sh
# Xiaomi 360 1080p (MJSXJ02CM) Custom Local Boot Hook
# Auto-executed by firmware 3.4.2_0062 factory mode on boot

echo "=== MJSXJ02CM Local Firmware Boot Hook ==="
rm -rf /tmp/factory_mode

# 1. Sever Xiaomi Cloud Daemons (reclaims ~20 MB RAM and stops telemetry)
echo "Stopping Xiaomi cloud services..."
if [ -x /usr/bin/perpctl ] || [ -x /bin/perpctl ]; then
    perpctl -b /etc/perp down miio_cloud miio_agent miio_client miio_miss miio_nas miio_algo miio_record miio_devicekit 2>/dev/null
fi

# Background supervisor to enforce cloud shutdown after vendor perp initialization
(
    for delay in 5 15 30; do
        sleep $delay
        if [ -x /usr/bin/perpctl ] || [ -x /bin/perpctl ]; then
            perpctl -b /etc/perp down miio_cloud miio_agent miio_client miio_miss miio_nas miio_algo miio_devicekit 2>/dev/null
            if [ -f "/mnt/sdcard/hacks/etc/recording_enabled" ]; then
                perpctl -b /etc/perp up miio_record 2>/dev/null
            else
                perpctl -b /etc/perp down miio_record 2>/dev/null
            fi
        fi
    done
) &

# 2. Local DNS Blackhole for Xiaomi Telemetry (bind-mount over read-only /etc/hosts)
if [ ! -f /tmp/hosts ]; then
    cp /etc/hosts /tmp/hosts
    echo "127.0.0.1 de.ot.io.mi.com gm.iotcplatform.com api.io.mi.com ot.io.mi.com" >> /tmp/hosts
    mount --bind /tmp/hosts /etc/hosts 2>/dev/null || true
fi

# 3. Launch Local Process Supervisor (runit)
echo "Starting local services (motord, rtspserver, dropbear)..."
/mnt/sdcard/manu_test/configure_services.sh &

# 4. Optional Scheduled Auto-Reboot (User configurable interval)
CRON_DIR="/mnt/sdcard/hacks/etc/crontabs"
if [ -f "/mnt/sdcard/hacks/etc/auto_reboot" ]; then
    INTERVAL=$(cat /mnt/sdcard/hacks/etc/auto_reboot_interval 2>/dev/null || echo 6)
    [ -z "$INTERVAL" ] && INTERVAL=6
    echo "Starting scheduled auto-reboot daemon (${INTERVAL}-hour interval)..."
    mkdir -p "$CRON_DIR"
    if [ "$INTERVAL" -eq 1 ]; then
        CRON_SCHEDULE="0 * * * *"
    elif [ "$INTERVAL" -eq 24 ]; then
        CRON_SCHEDULE="0 0 * * *"
    elif [ "$INTERVAL" -gt 24 ]; then
        DAYS=$((INTERVAL / 24))
        [ "$DAYS" -lt 1 ] && DAYS=1
        CRON_SCHEDULE="0 0 */$DAYS * *"
    else
        CRON_SCHEDULE="0 */$INTERVAL * * *"
    fi
    printf "%s /sbin/reboot\n" "$CRON_SCHEDULE" > "$CRON_DIR/root"
    crond -c "$CRON_DIR" -b 2>/dev/null
fi
