# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Allowlisted diagnostics: no credentials, identifiers, names or raw payloads."""

from dataclasses import asdict
from importlib.metadata import version

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .api import device_key
from .const import DOMAIN, VERSION
from .coordinator import PurifierConfigEntry
from .entity import is_read_only
from .mapping_store import MappingStore
from .sensor import SENSORS
from .unknown import safe_config_module, safe_model
from .vesync.models import get_model

# Protocol field name -> state attribute, for the fields an unknown purifier can report.
UNKNOWN_FIELDS = {
    "powerSwitch": "device_status",
    "PM1": "pm1",
    "PM25": "pm25",
    "PM10": "pm10",
    "AQI": "aqi",
    "AQLevel": "air_quality_level",
    "filterLifePercent": "filter_life",
    "carbonFilterLifePercent": "carbon_filter_life",
}


def _unknown_devices(readings):
    """Model, module and names of the valid fields only; never an identifier or a value."""
    return [
        {
            "model": safe_model(r.device),
            "config_module": safe_config_module(r.device),
            "fields": [
                field
                for field, attr in UNKNOWN_FIELDS.items()
                if getattr(r.device.state, attr, None) is not None
            ],
        }
        for r in readings.values()
        if is_read_only(r.device)
    ]


def _model(device):
    """Type and what the model table says of it; an unknown purifier has no row."""
    row = None if is_read_only(device) else get_model(device.device_type)
    return {
        "type": safe_model(device),
        "family": str(row.family) if row else None,
        "evidence": str(row.evidence) if row else None,
        "functions": {name: str(value) for name, value in row.functions.items()} if row else {},
    }


async def async_get_config_entry_diagnostics(hass, entry: PurifierConfigEntry):
    coordinator = entry.runtime_data
    registered_devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    registered_entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    device_ids = {device.id for device in registered_devices}
    report = {
        "integration_version": VERSION,
        # Reads the package files, so never in the event loop.
        "pyvesync_version": await hass.async_add_executor_job(version, "pyvesync"),
        "last_update_success": coordinator.last_update_success,
        # Failed reads hidden by the last state, since the entry was loaded.
        "held_cloud_reads": {
            "device_list": dict(coordinator.held_list_reads),
            "status": dict(coordinator.client.held_status_reads),
        },
        "firmware_check": {
            "outcome": coordinator.firmware.outcome,
            "last": coordinator.firmware.last.isoformat(timespec="seconds")
            if coordinator.firmware.last
            else None,
            "answer": coordinator.firmware.answer,
        },
        "registry": {
            "device_count": len(registered_devices),
            "entity_count": len(registered_entities),
            "entities_linked_to_entry_devices": sum(
                entity.device_id in device_ids for entity in registered_entities
            ),
        },
        "devices": [
            {
                "model": _model(r.device),
                "online": r.online,
                "command_confirmation": coordinator.client.command_state.result(
                    device_key(r.device)
                ),
                "pending_control_fields": coordinator.client.command_state.pending_fields(
                    device_key(r.device)
                ),
                "command_field_results": coordinator.client.command_state.field_results(
                    device_key(r.device)
                ),
                "reported_controls": getattr(r.device, "reported_control_states", {}),
                "native_timer": {
                    "available": r.device.native_timer.available,
                    "active": r.device.native_timer.timer is not None
                    if r.device.native_timer.available
                    else None,
                    "remaining_seconds": timer["remain"]
                    if r.device.native_timer.available and (timer := r.device.native_timer.timer)
                    else None,
                    "confirmation": r.device.native_timer.result,
                }
                if hasattr(r.device, "native_timer")
                else None,
                "native_audio": {
                    "available": r.device.native_audio.available,
                    "muted": r.device.native_audio.muted
                    if r.device.native_audio.available
                    else None,
                    "pending": r.device.native_audio.pending,
                    "confirmation": r.device.native_audio.result,
                }
                if hasattr(r.device, "native_audio")
                else None,
                "reported_fan_level": getattr(r.device, "reported_fan_level", None),
                "power_source": getattr(r.device, "power_source", "details"),
                "device_list_power": getattr(r.device, "last_list_power", None),
                "details_power": getattr(r.device, "last_details_power", None),
                "modes": list(r.device.modes),
                "fan_levels": list(r.device.fan_levels),
                "firmware": {"parts": [asdict(part) for part in firmware.parts]}
                if (firmware := coordinator.firmware.versions.get(device_key(r.device)))
                else None,
                "room_lit": getattr(r.device, "room_lit", None),
                "reported_sensors": [
                    s for s in SENSORS if getattr(r.device.state, s, None) is not None
                ],
            }
            for r in (coordinator.data or {}).values()
        ],
        "support": coordinator.support.report() if coordinator.support else None,
    }
    unknown = _unknown_devices(coordinator.data or {})
    if unknown:
        report["unknown_devices"] = unknown
    return report


async def async_get_device_diagnostics(hass, entry: PurifierConfigEntry, device):
    """Device download: only the privacy-safe mapping log of the purifier's model."""
    keys = {value for domain, value in device.identifiers if domain == DOMAIN}
    coordinator = getattr(entry, "runtime_data", None)
    reading = next(
        (r for key, r in (getattr(coordinator, "data", None) or {}).items() if key in keys),
        None,
    )
    # The loaded entry's controller owns the single Store instance (it holds unsaved runs).
    store = getattr(getattr(coordinator, "mapping", None), "store", None)
    if store is None:
        store = MappingStore(hass, entry.entry_id)
        await store.async_load()
    if reading is None:  # not one of this entry's purifiers: nothing to report
        report = store.log_report(None)
        report["entries"] = []
        return {"mapping_log": report}
    return {"mapping_log": store.log_report(safe_model(reading.device))}
