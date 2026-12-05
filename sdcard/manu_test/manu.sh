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
            perpctl -b /etc/perp down miio_cloud miio_agent miio_client miio_miss miio_nas miio_algo miio_record miio_devicekit 2>/dev/null
        fi
    done
) &

# 2. Local DNS Blackhole for Xiaomi Telemetry
if ! grep -q "de.ot.io.mi.com" /etc/hosts 2>/dev/null; then
    echo "127.0.0.1 de.ot.io.mi.com gm.iotcplatform.com api.io.mi.com ot.io.mi.com" >> /etc/hosts
fi

# 3. Launch Local Process Supervisor (runit)
echo "Starting local services (motord, rtspserver, dropbear)..."
/mnt/sdcard/manu_test/configure_services.sh &

# 4. Optional 6-Hour Scheduled Auto-Reboot (User configurable)
CRON_DIR="/mnt/sdcard/hacks/etc/crontabs"
if [ -f "/mnt/sdcard/hacks/etc/auto_reboot" ]; then
    echo "Starting scheduled auto-reboot daemon (6-hour interval)..."
    mkdir -p "$CRON_DIR"
    printf "0 */6 * * * /sbin/reboot\n" > "$CRON_DIR/root"
    crond -c "$CRON_DIR" -b 2>/dev/null
fi
