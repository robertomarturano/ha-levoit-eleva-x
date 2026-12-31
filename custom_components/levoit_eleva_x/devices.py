# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Explicit device/config-entry registration and repair of our entity links."""

from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo

from .api import device_key
from .const import DOMAIN


def purifier_device_fields(key, device):
    """Keep entity and explicit registration identifiers identical.

    A plain dict: reading or unpacking a DeviceInfo as a mapping is deprecated since Home
    Assistant 2026.12.
    """
    fields = {
        "identifiers": {(DOMAIN, key)},
        "manufacturer": "Levoit",
        "name": device.device_name,
        "model": device.device_type,
        "model_id": device.device_type,
        "entry_type": None,
    }
    if device.current_firm_version:
        fields["sw_version"] = device.current_firm_version
    return fields


def purifier_device_info(key, device):
    return DeviceInfo(**purifier_device_fields(key, device))


@callback
def async_reconcile_devices(hass, entry, readings):
    """Register physical purifiers and link existing entities of this entry.

    Idempotent: do not change unique IDs, entity IDs, custom names, areas or
    disabled flags. Never attach another integration's registry entries.
    """
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    registered = {}
    for reading in (readings or {}).values():
        device = reading.device
        key = device_key(device)
        registry_device = device_registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            config_subentry_id=None,
            **purifier_device_fields(key, device),
        )
        registered[key] = registry_device.id

    # Longest prefix first avoids ambiguous IDs if a CID contains underscores.
    prefixes = sorted(registered, key=len, reverse=True)
    for entity in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        if entity.platform != DOMAIN or not entity.unique_id:
            continue
        for key in prefixes:
            if entity.unique_id.startswith(f"{key}_"):
                target_device_id = registered[key]
                if entity.device_id != target_device_id:
                    entity_registry.async_update_entity(
                        entity.entity_id,
                        device_id=target_device_id,
                    )
                break
