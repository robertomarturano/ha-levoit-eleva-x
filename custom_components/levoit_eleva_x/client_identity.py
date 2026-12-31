# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Per-instance cloud client labels, without changing library globals."""

import re
import unicodedata
from copy import copy


def client_label(username):
    """Create a bounded label from the chosen HA administrator's username."""
    text = unicodedata.normalize("NFKD", str(username or "admin"))
    text = text.encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-") or "admin"
    return "HA-" + slug[:61].rstrip("-")


async def async_client_label(hass):
    """Prefer the active HA owner; otherwise use a single active administrator."""
    users = await hass.auth.async_get_users()
    admins = [
        user for user in users if user.is_active and not user.system_generated and user.is_admin
    ]
    owner = next((user for user in admins if user.is_owner), None)
    selected = owner or (admins[0] if len(admins) == 1 else None)
    if selected is None:
        return client_label("admin")
    for credential in selected.credentials:
        if credential.auth_provider_type == "homeassistant":
            username = credential.data.get("username")
            if isinstance(username, str) and username.strip():
                return client_label(username)
    return client_label(selected.name)


def request_with_identity(request, label):
    """Copy identity fields without rerunning password-hashing post_init hooks."""
    fields = ("clientInfo", "phoneBrand")
    if isinstance(request, dict):
        return {key: label if key in fields else value for key, value in request.items()}
    present = [field for field in fields if hasattr(request, field)]
    if not present:
        return request
    result = copy(request)
    for field in present:
        setattr(result, field, label)
    return result


def request_with_current_auth(request, auth):
    """Replace stale library-cached cloud credentials on a shallow request copy."""
    if not auth.is_authenticated:
        return request
    values = {"token": auth.token, "accountID": auth.account_id}
    if isinstance(request, dict):
        return {key: values.get(key, value) for key, value in request.items()}
    present = [field for field in values if hasattr(request, field)]
    if not present:
        return request
    result = copy(request)
    for field in present:
        setattr(result, field, values[field])
    return result


def request_with_trace_id(request, trace_id):
    """Give a device request its own trace ID: pyvesync caches the first one."""
    if isinstance(request, dict):
        return {**request, "traceId": trace_id} if "traceId" in request else request
    if not hasattr(request, "traceId"):
        return request
    result = copy(request)
    result.traceId = trace_id
    return result
