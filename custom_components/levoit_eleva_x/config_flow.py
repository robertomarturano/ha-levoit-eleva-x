# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""UI setup, reauthentication, reconfiguration and options.

A purifier found on the network (``dhcp`` in the manifest) takes the standard step of Home
Assistant, which asks for the account unless an entry already exists.
"""

import logging
import re
import traceback
from datetime import timedelta
from pathlib import Path

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_RECONFIGURE
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.selector import (
    CountrySelector,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.util import dt as dt_util

from .api import AuthenticationError, ConnectionError
from .client_identity import async_client_label
from .const import (
    CONF_ALEXA_SPEED_NUMBERS,
    CONF_CHECK_RELEASES,
    CONF_CLIENT_NAME,
    CONF_CONFIRMATION_TIMEOUT,
    CONF_COUNTRY,
    CONF_DISCOVERY_MODE,
    CONF_SUPPORT_DURATION,
    CONF_SUPPORT_DURATION_MINUTES,
    CONF_SUPPORT_MODE,
    CONF_SUPPORT_UNTIL,
    DEFAULT_CONFIRMATION_TIMEOUT,
    DEFAULT_ENTRY_TITLE,
    DOMAIN,
    GITHUB_NEW_ISSUE_URL,
    MAPPING_CUSTOM_NAME_MAX,
    MAPPING_READS_PER_MINUTE,
    MAX_CONFIRMATION_TIMEOUT,
    MAX_SUPPORT_MINUTES,
    MIN_CONFIRMATION_TIMEOUT,
    MIN_SUPPORT_MINUTES,
)
from .coordinator import create_client
from .localization import (
    CONF_LANGUAGE,
    LANGUAGE_OPTIONS,
    LANGUAGES,
    language_preference,
    localized_key,
)
from .mapped import MappedWrites
from .mapping_catalog import CUSTOM_PREFIX, load_catalog, mappable_functions
from .mapping_session import MAX_FUNCTION_MINUTES
from .support import discovery_active, support_active, support_duration_minutes
from .unknown import safe_model

_LOGGER = logging.getLogger(__name__)
EMAIL = TextSelector(TextSelectorConfig(type=TextSelectorType.EMAIL, autocomplete="username"))
PASSWORD = TextSelector(
    TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password")
)


async def cloud_answer(request):
    """The answer of the cloud and None, or None and the error to show in the form."""
    try:
        return await request, None
    except AuthenticationError:
        return None, "invalid_auth"
    except ConnectionError:
        return None, "cannot_connect"
    except Exception as err:  # noqa: BLE001 - whatever it is, the form must stay usable
        # Only the kind and the place: the text can hold what the cloud answered.
        place = traceback.extract_tb(err.__traceback__)[-1]
        _LOGGER.error(
            "Unexpected error while signing in to VeSync: %s at %s:%s",
            type(err).__name__,
            Path(place.filename).name,
            place.lineno,
        )
        return None, "unknown"


class PurifierConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self._credentials("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._credentials("reauth_confirm", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._credentials("reconfigure", user_input)

    def _existing_entry(self):
        """The entry this flow signs in again or reconfigures; None on first setup."""
        if self.source == SOURCE_REAUTH:
            return self._get_reauth_entry()
        if self.source == SOURCE_RECONFIGURE:
            return self._get_reconfigure_entry()
        return None

    async def _credentials(self, step, user_input):
        entry = self._existing_entry()
        options = entry.options if entry else {}
        errors = {}
        if user_input is not None:
            data = dict(user_input)
            data[CONF_USERNAME] = data[CONF_USERNAME].strip()
            data[CONF_COUNTRY] = data[CONF_COUNTRY].strip().upper()
            if not re.fullmatch(r"[A-Z]{2}", data[CONF_COUNTRY]):
                errors[CONF_COUNTRY] = "invalid_country"
            else:
                label = await async_client_label(self.hass)
                client = create_client(self.hass, {**data, CONF_CLIENT_NAME: label})
                account_id, error = await cloud_answer(client.login())
                if error is None:
                    # A discovery left open must not block the setup made by hand.
                    await self.async_set_unique_id(account_id, raise_on_progress=False)
                    if entry:
                        self._abort_if_unique_id_mismatch(
                            reason=localized_key("unique_id_mismatch", options)
                        )
                        done = "reauth" if self.source == SOURCE_REAUTH else "reconfigure"
                        return self.async_update_reload_and_abort(
                            entry,
                            data_updates=data,
                            reason=localized_key(f"{done}_successful", options),
                        )
                    self._abort_if_unique_id_configured()
                    readings, error = await cloud_answer(client.refresh())
                    if readings:
                        return self.async_create_entry(title=DEFAULT_ENTRY_TITLE, data=data)
                errors["base"] = error or "no_supported_devices"
        defaults = user_input or (entry.data if entry else {CONF_COUNTRY: self.hass.config.country})
        return self.async_show_form(
            step_id=localized_key(step, options),
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_USERNAME, default=defaults.get(CONF_USERNAME, "")): EMAIL,
                    vol.Required(CONF_PASSWORD): PASSWORD,
                    vol.Required(
                        CONF_COUNTRY, default=defaults.get(CONF_COUNTRY) or vol.UNDEFINED
                    ): CountrySelector(),
                }
            ),
            errors={field: localized_key(error, options) for field, error in errors.items()},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PurifierOptionsFlow()


class PurifierOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        return self.async_show_menu(
            step_id=self._key("init"),
            menu_options=[
                "cloud_registration",
                "polling",
                "alexa",
                "language",
                "release_check",
                "support",
                "mapping",
            ],
        )

    def _key(self, key):
        return localized_key(key, self.config_entry.options)

    async def async_step_language(self, user_input=None):
        if user_input is not None:  # the selector accepts only the listed languages
            return self.async_create_entry(
                title="",
                data={**self.config_entry.options, CONF_LANGUAGE: user_input[CONF_LANGUAGE]},
            )
        return self.async_show_form(
            step_id=self._key("language"),
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_LANGUAGE, default=language_preference(self.config_entry.options)
                    ): SelectSelector(
                        SelectSelectorConfig(
                            options=list(LANGUAGE_OPTIONS),
                            mode=SelectSelectorMode.DROPDOWN,
                            translation_key=self._key("integration_language"),
                        )
                    )
                }
            ),
        )

    async def async_step_support(self, user_input=None):
        options = self.config_entry.options
        errors = {}
        if user_input is not None and (
            (user_input[CONF_SUPPORT_MODE] or user_input[CONF_DISCOVERY_MODE])
            and self._mapping_running()
        ):
            # Exclusive with a mapping session: refused here, never in support.py.
            errors["base"] = self._key("support_blocked_by_mapping")
        elif user_input is not None:
            data = {**options, **user_input}
            data.pop(CONF_SUPPORT_DURATION, None)
            if not (user_input[CONF_SUPPORT_MODE] or user_input[CONF_DISCOVERY_MODE]):
                data.pop(CONF_SUPPORT_UNTIL, None)
            elif not support_active(options):
                until = dt_util.utcnow() + timedelta(
                    minutes=user_input[CONF_SUPPORT_DURATION_MINUTES]
                )
                data[CONF_SUPPORT_UNTIL] = until.isoformat()
            return self.async_create_entry(title="", data=data)
        return self.async_show_form(
            step_id=self._key("support"),
            errors=errors,
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SUPPORT_MODE,
                        default=support_active(options) and not discovery_active(options),
                    ): bool,
                    vol.Required(CONF_DISCOVERY_MODE, default=discovery_active(options)): bool,
                    vol.Required(
                        CONF_SUPPORT_DURATION_MINUTES,
                        default=support_duration_minutes(options),
                    ): vol.All(
                        cv.positive_int,
                        vol.Range(min=MIN_SUPPORT_MINUTES, max=MAX_SUPPORT_MINUTES),
                    ),
                }
            ),
        )

    def _mapping(self):
        coordinator = getattr(self.config_entry, "runtime_data", None)
        return getattr(coordinator, "mapping", None)

    def _mapping_running(self):
        mapping = self._mapping()
        return mapping is not None and mapping.running

    async def async_step_mapping(self, user_input=None):
        """Choose the purifier (only when the account has several), then its functions."""
        mapping = self._mapping()
        if mapping is None:
            return self.async_abort(reason=self._key("integration_not_loaded"))
        # Only purifiers with guarded mapped writes (Eleva, admitted unknown models);
        # a pyvesync library purifier could never run a session.
        readings = {
            key: reading
            for key, reading in mapping.client.readings.items()
            if isinstance(reading.device, MappedWrites)
        }
        if not readings:
            return self.async_abort(reason=self._key("no_mappable_purifier"))
        if len(readings) == 1:
            self._mapping_device = next(iter(readings))
            return await self.async_step_mapping_confirm()
        if user_input is not None and user_input.get("device") in readings:
            self._mapping_device = user_input["device"]
            return await self.async_step_mapping_confirm()
        options = [
            {
                "value": key,
                "label": getattr(reading.device, "device_name", None) or key,
            }
            for key, reading in readings.items()
        ]
        return self.async_show_form(
            step_id=self._key("mapping"),
            data_schema=vol.Schema(
                {
                    vol.Required("device"): SelectSelector(
                        SelectSelectorConfig(options=options, mode=SelectSelectorMode.LIST)
                    )
                }
            ),
            errors=self._mapping_blocked_errors(),
        )

    def _mapping_blocked_errors(self):
        if support_active(self.config_entry.options):
            return {"base": self._key("mapping_blocked_by_support")}
        if self._mapping_running():
            return {"base": self._key("mapping_refused")}
        return {}

    def _offered_functions(self, mapping, model, store_model):
        """Function id -> label: mappable on the model and with an option to offer."""
        offered = {
            function.id: mapping.function_label(function.id)
            for function in mappable_functions(load_catalog(), model)
            if function.type != "select" or function.values
        }
        for function_id in mapping.store.selected(store_model):
            if function_id.startswith(CUSTOM_PREFIX):
                offered[function_id] = mapping.function_label(function_id)
        return offered

    async def async_step_mapping_confirm(self, user_input=None):
        """Functions, consent and warnings; starts the session without saving options."""
        mapping = self._mapping()
        if mapping is None:
            return self.async_abort(reason=self._key("integration_not_loaded"))
        key = self._mapping_device
        reading = mapping.client.readings.get(key)
        if reading is None:
            return self.async_abort(reason=self._key("integration_not_loaded"))
        model = safe_model(reading.device)
        offered = self._offered_functions(mapping, reading.device.device_type, model)
        errors = self._mapping_blocked_errors()
        if user_input is not None:
            name = (user_input.get("custom_name") or "").strip()[:MAPPING_CUSTOM_NAME_MAX]
            raw_name = user_input.get("custom_name")
            ids = [f for f in user_input.get("functions", []) if f in offered]
            if errors:
                pass
            elif not user_input.get("accept_warning"):
                errors["base"] = self._key("mapping_needs_warning")
            elif raw_name is not None and raw_name != "" and not name:
                errors["base"] = self._key("custom_name_blank")
            elif not ids and not name:
                errors["base"] = self._key("no_function_selected")
            else:
                custom = {}
                if name:
                    ids.append(f"{CUSTOM_PREFIX}{name}")
                ids = list(dict.fromkeys(ids))
                for function_id in ids:
                    if function_id.startswith(CUSTOM_PREFIX):
                        custom[function_id] = function_id[len(CUSTOM_PREFIX) :]
                try:
                    await mapping.async_begin(key, ids)
                except HomeAssistantError as err:
                    blocked = err.translation_key == "mapping_blocked_by_support"
                    errors["base"] = self._key(
                        "mapping_blocked_by_support" if blocked else "mapping_refused"
                    )
                else:
                    if user_input.get("start_over"):
                        for function_id in ids:
                            mapping.store.reset_failed(model, function_id)
                    mapping.store.set_selected(model, ids, custom)
                    await mapping.store.async_save()
                    return self.async_abort(reason=self._key("mapping_started"))
        default = [f for f in mapping.store.selected(model) if f in offered]
        link = f"\n\nGitHub: {GITHUB_NEW_ISSUE_URL}" if GITHUB_NEW_ISSUE_URL else ""
        return self.async_show_form(
            step_id=self._key("mapping_confirm"),
            data_schema=vol.Schema(
                {
                    vol.Optional("functions", default=default): SelectSelector(
                        SelectSelectorConfig(
                            options=[{"value": k, "label": v} for k, v in offered.items()],
                            multiple=True,
                            mode=SelectSelectorMode.LIST,
                        )
                    ),
                    vol.Optional("custom_name"): str,
                    vol.Optional("start_over", default=False): bool,
                    vol.Required("accept_warning", default=False): bool,
                }
            ),
            description_placeholders={
                "max_minutes": str(MAX_FUNCTION_MINUTES),
                "reads_per_minute": str(MAPPING_READS_PER_MINUTE),
                "report_hint": link,
            },
            errors=errors,
        )

    async def async_step_cloud_registration(self, user_input=None):
        errors = {}
        if user_input is not None:
            if not user_input.get("reauthenticate"):
                return self.async_abort(reason=self._key("reauthentication_cancelled"))
            coordinator = getattr(self.config_entry, "runtime_data", None)
            if coordinator is None:
                errors["base"] = self._key("integration_not_loaded")
            else:
                try:
                    await coordinator.async_reauthenticate_cloud()
                    return self.async_abort(reason=self._key("cloud_reauthenticated"))
                except HomeAssistantError:
                    errors["base"] = self._key("cloud_reauthentication_failed")
        return self.async_show_form(
            step_id=self._key("cloud_registration"),
            description_placeholders={"client_name": await async_client_label(self.hass)},
            data_schema=vol.Schema({vol.Optional("reauthenticate", default=False): bool}),
            errors=errors,
        )

    async def async_step_alexa(self, user_input=None):
        options = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(title="", data={**options, **user_input})
        return self.async_show_form(
            step_id=self._key("alexa"),
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_ALEXA_SPEED_NUMBERS,
                        default=options.get(CONF_ALEXA_SPEED_NUMBERS, False),
                    ): bool
                }
            ),
        )

    async def async_step_release_check(self, user_input=None):
        options = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(title="", data={**options, **user_input})
        return self.async_show_form(
            step_id=self._key("release_check"),
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_CHECK_RELEASES, default=options.get(CONF_CHECK_RELEASES, True)
                    ): bool
                }
            ),
        )

    async def async_step_polling(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(
                title="", data={**self.config_entry.options, **user_input}
            )
        return self.async_show_form(
            step_id=self._key("polling"),
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_CONFIRMATION_TIMEOUT,
                        default=self.config_entry.options.get(
                            CONF_CONFIRMATION_TIMEOUT, DEFAULT_CONFIRMATION_TIMEOUT
                        ),
                    ): vol.All(
                        cv.positive_int,
                        vol.Range(min=MIN_CONFIRMATION_TIMEOUT, max=MAX_CONFIRMATION_TIMEOUT),
                    ),
                }
            ),
        )


# A submitted translated step must route back to the same handler. The suffix
# selects native translation resources; user data and protocol values stay raw.
for _language in LANGUAGES:
    for _step in ("reauth_confirm", "reconfigure"):
        setattr(
            PurifierConfigFlow,
            f"async_step_{_step}_lang_{_language}",
            getattr(PurifierConfigFlow, f"async_step_{_step}"),
        )
    for _step in (
        "init",
        "language",
        "polling",
        "alexa",
        "release_check",
        "cloud_registration",
        "support",
        "mapping",
        "mapping_confirm",
    ):
        setattr(
            PurifierOptionsFlow,
            f"async_step_{_step}_lang_{_language}",
            getattr(PurifierOptionsFlow, f"async_step_{_step}"),
        )
