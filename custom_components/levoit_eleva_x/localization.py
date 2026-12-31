# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Per-entry presentation language without changing protocol or registry identity."""

CONF_LANGUAGE = "integration_language"
LANGUAGES = ("en", "it", "es", "fr", "de", "nl", "pt")
LANGUAGE_OPTIONS = ("auto", *LANGUAGES)


def language_preference(options):
    value = options.get(CONF_LANGUAGE, "auto")
    return value if value in LANGUAGE_OPTIONS else "auto"


def localized_key(key, options):
    language = language_preference(options)
    return f"{key}_lang_{language}" if key and language != "auto" else key


def effective_language(options, ha_language):
    """Language of presentation text: the entry preference, else the HA profile, else en."""
    preference = language_preference(options)
    if preference != "auto":
        return preference
    base = (ha_language or "en").replace("_", "-").split("-")[0].lower()
    return base if base in LANGUAGES else "en"
