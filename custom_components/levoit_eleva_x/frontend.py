# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Serve the scoped native-timer popup on all HA pages, including device details."""

from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import callback

from .const import DOMAIN, VERSION

URL = f"/{DOMAIN}/timer-{VERSION}.js"
DATA_KEY = f"{DOMAIN}_frontend"


async def async_setup_timer_frontend(hass, entry):
    """Headless HA retains the standard number; frontend registration is shared."""
    if "frontend" not in hass.config.components:
        return
    if DATA_KEY not in hass.data:
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(URL, str(Path(__file__).parent / "frontend/timer.js"), True),
                StaticPathConfig(
                    f"/{DOMAIN}/flags.js", str(Path(__file__).parent / "frontend/flags.js"), True
                ),
                StaticPathConfig(
                    f"/{DOMAIN}/flags.woff2",
                    str(Path(__file__).parent / "frontend/assets/country-flags.woff2"),
                    True,
                ),
            ]
        )
        hass.data[DATA_KEY] = set()
    entries = hass.data[DATA_KEY]
    if not entries:
        frontend.add_extra_js_url(hass, URL)
    entries.add(entry.entry_id)

    @callback
    def remove():
        entries.discard(entry.entry_id)
        if not entries:
            frontend.remove_extra_js_url(hass, URL)

    entry.async_on_unload(remove)
