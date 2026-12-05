"""The Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ integration."""
from __future__ import annotations

import logging
import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .camera import Mi360Camera
from .const import (
    DOMAIN,
    SERVICE_PTZ_MOVE,
    SERVICE_CALIBRATE,
    ATTR_DIRECTION,
    ATTR_STEPS,
    VALID_DIRECTIONS,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[str] = ["camera", "button", "number", "switch"]

PTZ_MOVE_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required(ATTR_DIRECTION): vol.In(VALID_DIRECTIONS),
        vol.Optional(ATTR_STEPS, default=5): vol.All(vol.Coerce(int), vol.Range(min=1, max=50)),
    }
)

CALIBRATE_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the integration and register global PTZ services."""
    async def async_handle_ptz_move(call: ServiceCall) -> None:
        entity_ids = call.data["entity_id"]
        direction = call.data[ATTR_DIRECTION]
        steps = call.data.get(ATTR_STEPS, 5)

        for entity_id in entity_ids:
            camera = hass.data.get(DOMAIN, {}).get(entity_id)
            if camera:
                await camera.async_ptz_move(direction, steps)
            else:
                _LOGGER.warning("Camera entity %s not found for PTZ move", entity_id)

    async def async_handle_calibrate(call: ServiceCall) -> None:
        entity_ids = call.data["entity_id"]
        for entity_id in entity_ids:
            camera = hass.data.get(DOMAIN, {}).get(entity_id)
            if camera:
                await camera.async_calibrate()
            else:
                _LOGGER.warning("Camera entity %s not found for calibrate", entity_id)

    hass.services.async_register(
        DOMAIN, SERVICE_PTZ_MOVE, async_handle_ptz_move, schema=PTZ_MOVE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_CALIBRATE, async_handle_calibrate, schema=CALIBRATE_SCHEMA
    )

    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Xiaomi Mi 360 PTZ from a config entry."""
    session = async_get_clientsession(hass)
    camera = Mi360Camera(entry, session)

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = camera

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
