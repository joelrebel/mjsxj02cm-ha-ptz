"""Config flow for Xiaomi Mi 360 1080p (MJSXJ02CM) PTZ integration."""
from __future__ import annotations

import logging
from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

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


class Mi360ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Xiaomi Mi 360 PTZ."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            name = user_input.get(CONF_NAME, DEFAULT_NAME).strip()

            await self.async_set_unique_id(f"{DOMAIN}_{host}")
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=name or host,
                data={
                    CONF_NAME: name,
                    CONF_HOST: host,
                    CONF_HTTP_PORT: user_input.get(CONF_HTTP_PORT, DEFAULT_HTTP_PORT),
                    CONF_RTSP_PORT: user_input.get(CONF_RTSP_PORT, DEFAULT_RTSP_PORT),
                    CONF_RTSP_PATH: user_input.get(CONF_RTSP_PATH, DEFAULT_RTSP_PATH),
                },
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_HOST): str,
                vol.Optional(CONF_HTTP_PORT, default=DEFAULT_HTTP_PORT): int,
                vol.Optional(CONF_RTSP_PORT, default=DEFAULT_RTSP_PORT): int,
                vol.Optional(CONF_RTSP_PATH, default=DEFAULT_RTSP_PATH): vol.In(
                    ["substream", "mainstream"]
                ),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
