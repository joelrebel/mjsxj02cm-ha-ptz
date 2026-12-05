"""Number platform for Xiaomi Mi 360 PTZ step size."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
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
    """Set up the number entities from config entry."""
    camera = hass.data[DOMAIN].get(entry.entry_id)
    if not camera:
        return

    async_add_entities([Mi360StepNumber(entry, camera)])


class Mi360StepNumber(NumberEntity):
    """Number entity to configure PTZ movement step size."""

    _attr_has_entity_name = True
    _attr_name = "PTZ Step Size"
    _attr_icon = "mdi:ray-vertex"
    _attr_native_min_value = 1
    _attr_native_max_value = 50
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, entry: ConfigEntry, camera: Any) -> None:
        """Initialize the number entity."""
        self._camera = camera
        self._entry = entry

        host = entry.data[CONF_HOST]
        name = entry.data.get(CONF_NAME, DEFAULT_NAME)

        self._attr_unique_id = f"{DOMAIN}_{host}_step_size"
        self._attr_native_value = getattr(camera, "step_size", 15)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            name=name,
            manufacturer="Xiaomi / Chuangmi",
            model="MJSXJ02CM (IPC009)",
        )

    async def async_set_native_value(self, value: float) -> None:
        """Update step size."""
        int_val = int(value)
        self._camera.step_size = int_val
        self._attr_native_value = int_val
        self.async_write_ha_state()
