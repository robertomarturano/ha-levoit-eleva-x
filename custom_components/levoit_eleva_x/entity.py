# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Shared entity identity, availability and incremental discovery."""

from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import AuthenticationError, RateLimited, on_value, read_field, state_value
from .api import ConnectionError as CloudConnectionError
from .const import DISCOVERY_SUFFIXES, DOMAIN, MAPPING_SESSION_SUFFIXES
from .devices import purifier_device_info
from .eleva_protocol import is_eleva, presented_mode
from .localization import localized_key
from .mapping_candidates import builtin_mappings, sibling_values
from .mapping_catalog import function_key, has_fixed_entity, load_catalog
from .unknown import UnknownPurifier, safe_model
from .vesync.models import get_model


def is_read_only(device) -> bool:
    """Admitted unknown purifiers: sensors only, never a device-control entity."""
    return isinstance(device, UnknownPurifier)


@callback
def is_registered(hass, platform, unique_id) -> bool:
    """Whether the user already has this entity: a field missing now must not remove it."""
    return er.async_get(hass).async_get_entity_id(platform, DOMAIN, unique_id) is not None


@callback
def is_reported(hass, platform, device, field, unique_id) -> bool:
    """Reported now, or already the user's and readable on this purifier."""
    return state_value(device, field) is not None or (
        hasattr(device.state, field) and is_registered(hass, platform, unique_id)
    )


@callback
def setup_discovery(entry, async_add_entities, factory):
    coordinator = entry.runtime_data
    seen = set()
    coordinator.known_entities.append(seen)

    @callback
    def discover():
        entities = []
        for key, reading in (coordinator.data or {}).items():
            for entity in factory(coordinator, key, reading.device):
                if entity.unique_id not in seen:
                    seen.add(entity.unique_id)
                    entities.append(entity)
        if entities:
            async_add_entities(entities)

    entry.async_on_unload(coordinator.async_add_listener(discover))
    discover()


@callback
def prepare_discovery_markers(hass, entry):
    """Return True when marker entities are wanted; otherwise drop this entry's stale ones."""
    support = getattr(entry.runtime_data, "support", None)
    if support is not None and support.discovery:
        return True
    registry = er.async_get(hass)
    for item in er.async_entries_for_config_entry(registry, entry.entry_id):
        if item.unique_id.endswith(DISCOVERY_SUFFIXES):
            registry.async_remove(item.entity_id)
    return False


class PurifierEntity(CoordinatorEntity):
    """A control waiting for the cloud shows the value asked for, and looks normal."""

    _attr_has_entity_name = True
    _shown_usable = None

    def __init__(self, coordinator, key, device, suffix):
        super().__init__(coordinator)
        self.key = key
        self._attr_unique_id = f"{key}_{suffix}"
        self._attr_device_info = purifier_device_info(key, device)

    @property
    def translation_key(self):
        return localized_key(self._attr_translation_key, self.coordinator.config_entry.options)

    @property
    def device(self):
        reading = (self.coordinator.data or {}).get(self.key)
        return reading.device if reading else None

    @property
    def available(self):
        """As last shown: Home Assistant silently drops an action on an unavailable entity.

        The live state changes while the cloud is being read. An action that is no longer
        possible reaches the client, which refuses it with a message.
        """
        return self.usable if self._shown_usable is None else self._shown_usable

    @property
    def usable(self):
        """Whether the control can be used now; subclasses add their own conditions."""
        reading = (self.coordinator.data or {}).get(self.key)
        return super().available and reading is not None and reading.online

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self._shown_usable = self.usable

    @callback
    def _handle_coordinator_update(self):
        self._shown_usable = self.usable
        super()._handle_coordinator_update()

    def device_value(self, key):
        return state_value(self.device, key) if self.device else None

    async def command(self, method, *args):
        await self.coordinator.async_command(self.key, method, *args)


class DiscoveryMarkerEntity(PurifierEntity):
    """Local-only diagnostic entity, available while discovery is active."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_should_poll = False

    @property
    def support(self):
        return self.coordinator.support

    @property
    def available(self):
        support = self.support
        return bool(support and support.discovery and self.device is not None)


@callback
def prepare_mapping_session(hass, entry):
    """Drop this entry's stale mapping-session entities (a session is never resumed)."""
    registry = er.async_get(hass)
    suffixes = tuple(f"_{suffix}" for suffix in MAPPING_SESSION_SUFFIXES)
    for item in er.async_entries_for_config_entry(registry, entry.entry_id):
        if item.unique_id.endswith(suffixes):
            registry.async_remove(item.entity_id)


@callback
def register_mapping_session(entry, async_add_entities, platform, factory):
    """Add this platform's session entities each time a mapping session begins."""
    mapping = getattr(entry.runtime_data, "mapping", None)
    if mapping is None:
        return

    @callback
    def add(key):
        reading = (entry.runtime_data.data or {}).get(key)
        if reading is not None:
            async_add_entities(factory(entry.runtime_data, key, reading.device))

    mapping.register_session_platform(platform, add)


class MappingSessionEntity(PurifierEntity):
    """Control or status of the running mapping session; present only during it."""

    _attr_should_poll = False

    def __init__(self, coordinator, key, device, suffix):
        super().__init__(coordinator, key, device, suffix)
        self._attr_translation_key = suffix

    @property
    def mapping(self):
        return self.coordinator.mapping

    @property
    def available(self):
        # Not tied to the purifier being online: the user must always be able to cancel.
        mapping = self.mapping
        return bool(mapping and mapping.running and mapping.device_key == self.key)


def mapped_options(mapping: dict) -> list:
    """Distinct raw values of a mapping, in order."""
    values = []
    for value in mapping.get("values") or []:
        if value not in values:
            values.append(value)
    return values


def mapped_entity_ok(mapping: dict) -> bool:
    """A switch needs 0 and 1; a select needs at least two distinct values."""
    values = mapped_options(mapping)
    if mapping.get("type") == "switch":
        return values == [0, 1]
    return mapping.get("type") == "select" and len(values) >= 2


@callback
def setup_mapped(entry, async_add_entities, platform, entity_class):
    """Create the confirmed and built-in mappings of ``platform``.

    Mappings confirmed later are added without a reload. A confirmed one always wins over the
    built-in one of the same field or function; one that would write what a fixed entity
    writes is not set up, so that it cannot bypass the display interlock.
    """
    coordinator = entry.runtime_data
    controller = getattr(coordinator, "mapping", None)
    if controller is None:
        return
    seen = set()
    coordinator.known_entities.append(seen)
    skipped = set()

    @callback
    def skip(key, device, path, mapping, reason):
        if (key, path) in skipped:
            return
        skipped.add((key, path))
        controller.store.log_event(
            key,
            safe_model(device),
            str(mapping.get("function")),
            "mapped_entity_skipped",
            once=True,
            message_key=reason,
            path=path,
            values=mapped_options(mapping),
        )
        entry.async_create_task(
            coordinator.hass, controller.store.async_save(), "levoit mapped entity skipped"
        )

    @callback
    def add(key, path, mapping):
        reading = (coordinator.data or {}).get(key)
        if reading is None or mapping.get("type") != platform:
            return
        unique_id = f"{key}_field_{path}"
        if unique_id in seen:
            return
        if has_fixed_entity(str(mapping.get("function")), path, reading.device.device_type):
            skip(key, reading.device, path, mapping, "fixed_entity")
            return
        if not mapped_entity_ok(mapping):
            skip(key, reading.device, path, mapping, "mapped_values_unusable")
            return
        seen.add(unique_id)
        async_add_entities([entity_class(coordinator, key, reading.device, path, mapping)])

    @callback
    def discover():
        for key, reading in list((coordinator.data or {}).items()):
            stored = controller.store.mappings_for(key)
            for path, mapping in stored.items():
                add(key, path, mapping)
            model = get_model(reading.device.device_type)
            usable = {p: m for p, m in stored.items() if mapped_entity_ok(m)}
            functions = {m.get("function") for m in usable.values()}
            for mapping in builtin_mappings(model) if model else []:
                if mapping["path"] not in usable and mapping["function"] not in functions:
                    # Marked: nobody has tried it on this purifier, unlike a confirmed one.
                    add(key, mapping["path"], {**mapping, "builtin": True})

    entry.async_on_unload(coordinator.async_add_listener(discover))
    controller.register_mapped_platform(platform, add)
    discover()


# Refusals the user can correct; the others are a fault of the cloud or of its data.
USER_REFUSALS = {
    "mapping_refused",
    "not_in_sleep",
    "profile_requires_auto",
    "requires_manual",
    "requires_sleep",
}
# Settings of an Eleva that say how one mode works: that mode, and the refusal outside it.
MODE_OF_FUNCTION = {
    "auto_profile": ("auto", "profile_requires_auto"),
    "dynamic_manual": ("manual", "requires_manual"),
    "dynamic_sleep": ("sleep", "requires_sleep"),
}


class SettingsEntity(PurifierEntity):
    """A control whose command repeats other settings, read right before the write."""

    def refusal(self, key):
        kind = ServiceValidationError if key in USER_REFUSALS else HomeAssistantError
        return kind(
            translation_domain=DOMAIN,
            translation_key=localized_key(key, self.coordinator.config_entry.options),
        )

    def refuse_during_mapping(self):
        if self.coordinator.client.mapping_key == self.key:
            raise self.refusal("mapping_refused")

    async def fresh_read(self):
        """One status read of this purifier; False when it failed."""
        client = self.coordinator.client
        try:
            readings = await client.refresh_device(self.key, native_timer=False)
        except AuthenticationError:
            self.coordinator.config_entry.async_start_reauth(self.hass)
            return False
        except CloudConnectionError, RateLimited:
            return False
        self.coordinator.device_read_done(self.key, readings)
        reading = readings.get(self.key)
        return bool(reading and reading.online and not reading.held)


class MappedEntity(SettingsEntity):
    """Entity of a confirmed or built-in mapping: reads the raw field, writes by its command."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = None  # name and icon; only a name typed by the user has no key

    def __init__(self, coordinator, key, device, path, mapping):
        super().__init__(coordinator, key, device, f"field_{path}")
        self.path = path
        self._mapping = mapping
        self._function = str(mapping.get("function"))
        if self._function in load_catalog():
            self._attr_translation_key = function_key(self._function)
        else:
            names = coordinator.mapping
            self._attr_name = names.function_label(self._function) if names else self._function
        self._source = mapping.get("source", "status")
        self._had_value = False
        self._last_result = "none"

    # -- identity and presentation

    def option_of(self, raw):
        """The choice of a raw value, the same in every language; its text is a translation."""
        function = load_catalog().get(self._function)
        return function.options.get(str(raw), str(raw)) if function else str(raw)

    # -- state

    @property
    def usable(self):
        return super().usable and self._mode_refusal is None

    @property
    def _mode_refusal(self):
        """Why the present mode of an Eleva does not let this setting change."""
        if not (self.device and is_eleva(self.device)):
            return None
        mode = self.device_value("mode")
        if self._function == "ring_brightness" and mode == "sleep":
            return "not_in_sleep"
        if self._function in MODE_OF_FUNCTION:
            wanted, refusal = MODE_OF_FUNCTION[self._function]
            on = on_value(self.device_value("device_status")) is True
            # Turbo is manual at level 4 for the purifier, another mode for the user.
            shown = presented_mode(mode, self.device_value("fan_set_level"))
            return None if on and shown == wanted else refusal
        return None

    @property
    def field_state(self):
        return self.coordinator.client.mapped_fields.get((self.key, self.path))

    def raw_value(self):
        return read_field(self.device, self._source, self.path) if self.device else None

    @property
    def shown_value(self):
        """Observed value; a just-acknowledged write only inside its confirmation window."""
        raw = self.raw_value()
        state = self.field_state
        return state.shown(raw) if state else raw

    @property
    def extra_state_attributes(self):
        state = self.field_state
        return {
            "command_confirmation": state.result if state else "none",
            "mapped_field": self.path,
        }

    # -- write and failure log

    def _current_parent(self, status):
        """Parent object of the field in the mapping's own source (device as last read)."""
        path = self._mapping.get("value_path") or ""
        reading = (self.coordinator.client.readings or {}).get(self.key)
        if "." not in path or reading is None:
            return None
        head = path.split(".", 1)[0]
        if self._source == "status":
            parent = status.get(head)
        else:
            parent = read_field(reading.device, self._source, head)
        return parent if isinstance(parent, dict) else None

    async def _write(self, value):
        # One mapped write at a time, from the fresh read to the answer: commands repeat
        # each other's settings, and select and switch run in parallel in Home Assistant.
        async with self.coordinator.client.mapped_lock:
            await self._write_locked(value)

    async def _write_locked(self, value):
        client = self.coordinator.client
        self.refuse_during_mapping()
        siblings = self._mapping.get("siblings") or {}
        rebuilt = "." in (self._mapping.get("value_path") or "") or siblings
        if rebuilt and not await self.fresh_read():
            # Never repeat other settings from an older read (it could undo app edits).
            await self._async_log("mapped_command_failed", "command_failed")
            raise self.refusal("command_failed")
        if self._mode_refusal:  # the read just made can show a change made in the app
            raise self.refusal(self._mode_refusal)
        status, written = client.current_status(self.key, ignore=self.path)
        current = sibling_values(
            tuple(siblings.items()), status, getattr(self.device, "raw_list_prop", None), written
        )
        if set(siblings) - set(current):
            # Missing, or still travelling between the two sources: never guessed.
            await self._async_log("mapped_command_failed", "settings_unknown")
            raise self.refusal("settings_unknown")
        mapping = {
            **self._mapping,
            "path": self.path,
            "current_parent": self._current_parent(status),
            "current_siblings": current,
        }
        try:
            await self.coordinator.async_command(self.key, "set_mapped_field", mapping, value)
        except HomeAssistantError as err:
            if str(getattr(err, "translation_key", "")).startswith("command_failed"):
                await self._async_log("mapped_command_failed", "command_failed")
            raise

    async def _async_log(self, kind, reason):
        controller = self.coordinator.mapping
        if controller is None or self.device is None:
            return
        controller.store.log_event(
            self.key,
            safe_model(self.device),
            self._function,
            kind,
            message_key=reason,
            path=self.path,
            origin=self._mapping.get("origin"),
            method=self._mapping.get("method"),
        )
        await controller.store.async_save()

    def _log_task(self, kind, reason):
        entry = self.coordinator.config_entry
        entry.async_create_task(self.hass, self._async_log(kind, reason), f"levoit {kind}")

    @callback
    def _handle_coordinator_update(self):
        raw = self.raw_value()
        online = self.usable
        if raw is not None:
            self._had_value = True
        elif self._had_value and online:
            self._had_value = False
            self._log_task("mapped_field_missing", "field_missing")
        state = self.field_state
        result = state.result if state else "none"
        if result == "not_confirmed" and self._last_result != "not_confirmed":
            self._log_task("mapped_not_confirmed", "not_confirmed")
        self._last_result = result
        super()._handle_coordinator_update()
