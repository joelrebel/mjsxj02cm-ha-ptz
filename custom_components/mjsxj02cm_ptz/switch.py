"""Switch platform for Xiaomi Mi 360 PTZ camera."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, CONF_HOST, DEFAULT_NAME

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up switch entities from config entry."""
    camera = hass.data[DOMAIN].get(entry.entry_id)
    if not camera:
        return

    async_add_entities([
        Mi360AutoRebootSwitch(entry, camera),
        Mi360RecordingSwitch(entry, camera),
    ])


class Mi360AutoRebootSwitch(SwitchEntity):
    """Switch entity to toggle scheduled auto-reboot."""

    _attr_has_entity_name = True
    _attr_name = "Scheduled Auto-Reboot"
    _attr_icon = "mdi:restart"

    def __init__(self, entry: ConfigEntry, camera: Any) -> None:
        """Initialize the switch."""
        self._camera = camera
        self._entry = entry

        host = entry.data[CONF_HOST]
        name = entry.data.get(CONF_NAME, DEFAULT_NAME)

        self._attr_unique_id = f"{DOMAIN}_{host}_auto_reboot"
        self._attr_is_on = False
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            name=name,
            manufacturer="Xiaomi / Chuangmi",
            model="MJSXJ02CM (IPC009)",
        )

    async def async_update(self) -> None:
        """Fetch current state."""
        status = await self._camera.async_get_status()
        if status and "auto_reboot" in status:
            self._attr_is_on = bool(status["auto_reboot"])

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on scheduled auto-reboot."""
        if await self._camera.async_set_auto_reboot(True):
            self._attr_is_on = True
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off scheduled auto-reboot."""
        if await self._camera.async_set_auto_reboot(False):
            self._attr_is_on = False
            self.async_write_ha_state()


class Mi360RecordingSwitch(SwitchEntity):
    """Switch entity to toggle on-board SD card recording."""

    _attr_has_entity_name = True
    _attr_name = "SD Card Recording"
    _attr_icon = "mdi:record-rec"

    def __init__(self, entry: ConfigEntry, camera: Any) -> None:
        """Initialize the switch."""
        self._camera = camera
        self._entry = entry

        host = entry.data[CONF_HOST]
        name = entry.data.get(CONF_NAME, DEFAULT_NAME)

        self._attr_unique_id = f"{DOMAIN}_{host}_recording"
        self._attr_is_on = False
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            name=name,
            manufacturer="Xiaomi / Chuangmi",
            model="MJSXJ02CM (IPC009)",
        )

    async def async_update(self) -> None:
        """Fetch current state."""
        status = await self._camera.async_get_status()
        if status and "recording" in status:
            self._attr_is_on = bool(status["recording"])

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on SD card recording."""
        if await self._camera.async_set_recording(True):
            self._attr_is_on = True
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off SD card recording."""
        if await self._camera.async_set_recording(False):
            self._attr_is_on = False
            self.async_write_ha_state()
