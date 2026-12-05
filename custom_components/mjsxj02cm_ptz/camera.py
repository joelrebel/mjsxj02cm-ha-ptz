"""Camera platform for Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ."""
from __future__ import annotations

import logging
import aiohttp
from typing import Any

from homeassistant.components.camera import Camera, CameraEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    CONF_HOST,
    CONF_HTTP_PORT,
    CONF_RTSP_PORT,
    CONF_RTSP_PATH,
    DEFAULT_NAME,
    DEFAULT_HTTP_PORT,
    DEFAULT_RTSP_PORT,
    DEFAULT_RTSP_PATH,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the camera platform from config entry."""
    session = async_get_clientsession(hass)
    camera = Mi360Camera(entry, session)
    async_add_entities([camera], update_before_add=False)

    # Register in hass.data for global service calls
    hass.data.setdefault(DOMAIN, {})[camera.entity_id] = camera


class Mi360Camera(Camera):
    """Representation of a Xiaomi Mi 360 (MJSXJ02CM) Camera."""

    _attr_has_entity_name = True
    _attr_supported_features = CameraEntityFeature.STREAM

    def __init__(self, entry: ConfigEntry, session: aiohttp.ClientSession) -> None:
        """Initialize the camera."""
        super().__init__()
        self._entry = entry
        self._session = session

        self._name = entry.data.get(CONF_NAME, DEFAULT_NAME)
        self._host = entry.data[CONF_HOST]
        self._http_port = entry.data.get(CONF_HTTP_PORT, DEFAULT_HTTP_PORT)
        self._rtsp_port = entry.data.get(CONF_RTSP_PORT, DEFAULT_RTSP_PORT)
        self._rtsp_path = entry.data.get(CONF_RTSP_PATH, DEFAULT_RTSP_PATH)

        self._attr_unique_id = f"{DOMAIN}_{self._host}"
        self._attr_name = self._name

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._host)},
            name=self._name,
            manufacturer="Xiaomi / Chuangmi",
            model="MJSXJ02CM (IPC009)",
            sw_version="3.4.2_0062-freedom",
            configuration_url=f"http://{self._host}:{self._http_port}/",
        )

    async def async_added_to_hass(self) -> None:
        """Register entity in domain data map on add."""
        self.hass.data.setdefault(DOMAIN, {})[self.entity_id] = self

    async def async_will_remove_from_hass(self) -> None:
        """Remove entity from domain data map."""
        if DOMAIN in self.hass.data:
            self.hass.data[DOMAIN].pop(self.entity_id, None)

    async def stream_source(self) -> str | None:
        """Return the RTSP stream URL."""
        return f"rtsp://{self._host}:{self._rtsp_port}/{self._rtsp_path}"

    async def async_ptz_move(self, direction: str, steps: int = 5) -> bool:
        """Send PTZ directional movement command to camera."""
        url = (
            f"http://{self._host}:{self._http_port}/cgi-bin/motor"
            f"?&action={direction}&steps={steps}"
        )
        _LOGGER.debug("Sending PTZ move request: %s", url)
        try:
            async with self._session.get(url, timeout=aiohttp.ClientTimeout(total=4)) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    _LOGGER.debug("PTZ move response: %s", data)
                    return True
                _LOGGER.error("PTZ move failed with status %d", response.status)
        except Exception as err:
            _LOGGER.error("Failed to connect to camera at %s: %s", url, err)
        return False

    async def async_calibrate(self) -> bool:
        """Send PTZ calibration command to camera."""
        url = f"http://{self._host}:{self._http_port}/cgi-bin/motor?&action=calibrate"
        _LOGGER.debug("Sending PTZ calibrate request: %s", url)
        try:
            async with self._session.get(url, timeout=aiohttp.ClientTimeout(total=6)) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    _LOGGER.info("Camera calibration triggered: %s", data)
                    return True
                _LOGGER.error("Calibrate failed with status %d", response.status)
        except Exception as err:
            _LOGGER.error("Failed to connect to camera at %s: %s", url, err)
        return False
