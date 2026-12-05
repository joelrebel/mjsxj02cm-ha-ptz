"""Button platform for Xiaomi Mi 360 PTZ controls."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable, Coroutine, Any

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, CONF_HOST, DEFAULT_NAME

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class Mi360ButtonDescription(ButtonEntityDescription):
    """Class describing Mi 360 button entities."""
    key: str = ""
    name: str = ""
    icon: str = ""
    press_action: str = ""
    direction: str = ""


BUTTON_TYPES: tuple[Mi360ButtonDescription, ...] = (
    Mi360ButtonDescription(
        key="ptz_left",
        name="Pan Left",
        icon="mdi:arrow-left-bold",
        press_action="move",
        direction="left",
    ),
    Mi360ButtonDescription(
        key="ptz_right",
        name="Pan Right",
        icon="mdi:arrow-right-bold",
        press_action="move",
        direction="right",
    ),
    Mi360ButtonDescription(
        key="ptz_up",
        name="Tilt Up",
        icon="mdi:arrow-up-bold",
        press_action="move",
        direction="up",
    ),
    Mi360ButtonDescription(
        key="ptz_down",
        name="Tilt Down",
        icon="mdi:arrow-down-bold",
        press_action="move",
        direction="down",
    ),
    Mi360ButtonDescription(
        key="ptz_calibrate",
        name="Calibrate & Center",
        icon="mdi:compass-rose",
        press_action="calibrate",
    ),
    Mi360ButtonDescription(
        key="restart_stream",
        name="Restart Video Stream",
        icon="mdi:refresh",
        press_action="restart_stream",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the button entities from config entry."""
    camera = hass.data[DOMAIN].get(entry.entry_id)
    if not camera:
        return

    entities = [
        Mi360PTZButton(entry, camera, desc) for desc in BUTTON_TYPES
    ]
    async_add_entities(entities)


class Mi360PTZButton(ButtonEntity):
    """Button entity to trigger PTZ actions."""

    entity_description: Mi360ButtonDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry,
        camera: Any,
        description: Mi360ButtonDescription,
    ) -> None:
        """Initialize the button."""
        self.entity_description = description
        self._camera = camera
        self._entry = entry

        host = entry.data[CONF_HOST]
        name = entry.data.get(CONF_NAME, DEFAULT_NAME)

        self._attr_unique_id = f"{DOMAIN}_{host}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            name=name,
            manufacturer="Xiaomi / Chuangmi",
            model="MJSXJ02CM (IPC009)",
        )

    async def async_press(self) -> None:
        """Handle button press."""
        action = self.entity_description.press_action
        if action == "move":
            direction = self.entity_description.direction
            steps = getattr(self._camera, "step_size", 15)
            await self._camera.async_ptz_move(direction, steps)
        elif action == "calibrate":
            await self._camera.async_calibrate()
        elif action == "restart_stream":
            await self._camera.async_restart_stream()
