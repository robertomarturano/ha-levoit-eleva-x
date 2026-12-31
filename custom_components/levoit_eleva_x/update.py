# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Notice of a new release of the integration, for those who installed it by hand."""

from .const import CONF_CHECK_RELEASES, GITHUB_REPOSITORY
from .coordinator import PurifierConfigEntry
from .localization import localized_key
from .release_check import async_setup_release_check

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    await async_setup_release_check(
        hass,
        entry,
        async_add_entities,
        GITHUB_REPOSITORY,
        enabled=entry.options.get(CONF_CHECK_RELEASES, True),
        translation_key=localized_key("release_check", entry.options),
    )
