# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Tell the user, once, that VeSync never confirmed a command it had accepted."""

import logging

from homeassistant.components import persistent_notification
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import translation

from .const import APP_NAME, DATA_NOTICES, DOMAIN
from .localization import localized_key
from .unknown import safe_model

_LOGGER = logging.getLogger(__name__)
TEXT_KEY = "command_not_confirmed"


class UnconfirmedNotices:
    """One notification for each purifier, taken away if the confirmation arrives late.

    The numbers of the outcomes already told are kept: a notification closed by the user does
    not come back for the same command. A reload forgets them, and leaves the notification.
    """

    def __init__(self, hass, entry, client, text):
        self.hass = hass
        self.entry = entry
        self.client = client
        self._text = text
        self._told = {}  # purifier key -> {entity suffix: outcome number}

    @classmethod
    async def async_setup(cls, hass, entry, client):
        texts = await translation.async_get_translations(
            hass, hass.config.language, "exceptions", [DOMAIN]
        )
        name = localized_key(TEXT_KEY, entry.options)
        text = texts.get(f"component.{DOMAIN}.exceptions.{name}.message", TEXT_KEY)
        notices = cls(hass, entry, client, text)
        entry.async_on_unload(
            persistent_notification.async_register_callback(hass, notices.notification_changed)
        )
        return notices

    @property
    def _open(self):
        """IDs of the notifications still on view; they outlive a reload."""
        return self.hass.data.setdefault(DATA_NOTICES, {}).setdefault(self.entry.entry_id, set())

    @callback
    def notification_changed(self, change, notifications):
        """The user closed one: a later update must not bring it back."""
        if change == persistent_notification.UpdateType.REMOVED:
            self._open.difference_update(notifications)

    @callback
    def update(self, keys):
        """After a read of these purifiers."""
        for key in keys:
            found = self.client.unconfirmed(key)
            told = self._told.get(key, {})
            if found == told:
                continue
            self._told[key] = found
            fresh = sorted(suffix for suffix in found if found[suffix] != told.get(suffix))
            if fresh:
                _LOGGER.warning(
                    "%s: VeSync did not confirm an accepted command (%s); showing cloud state",
                    safe_model(self.client.readings[key].device),
                    ", ".join(fresh),
                )
            self._show(key, found, bool(fresh))

    @callback
    def _show(self, key, found, fresh):
        # Not async_get_device: deprecated, removed in Home Assistant 2027.8.
        devices = dr.async_entries_for_config_entry(dr.async_get(self.hass), self.entry.entry_id)
        device = next((d for d in devices if (DOMAIN, key) in d.identifiers), None)
        if device is None:
            return
        notification_id = f"{DOMAIN}_unconfirmed_{self.entry.entry_id}_{device.id}"
        if not found:
            persistent_notification.async_dismiss(self.hass, notification_id)
            return
        if not fresh and notification_id not in self._open:
            return
        name = device.name_by_user or device.name
        entities = er.async_entries_for_config_entry(er.async_get(self.hass), self.entry.entry_id)
        lines = sorted(
            f"- {item.name or item.original_name or name}"
            for item in entities
            if item.unique_id.removeprefix(f"{key}_") in found
        )
        persistent_notification.async_create(
            self.hass,
            "\n\n".join([self._text, "\n".join(lines)]),
            title=f"{APP_NAME}: {name}",
            notification_id=notification_id,
        )
        self._open.add(notification_id)


@callback
def async_dismiss_notices(hass, entry):
    """The account was removed."""
    for notification_id in hass.data.get(DATA_NOTICES, {}).pop(entry.entry_id, set()):
        persistent_notification.async_dismiss(hass, notification_id)
