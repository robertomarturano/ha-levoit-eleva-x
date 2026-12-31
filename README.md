# Levoit Eleva X

A Home Assistant integration for Levoit air purifiers, controlled through the VeSync cloud.

🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md) · 🇳🇱 [Nederlands](README.nl.md) · 🇵🇹 [Português](README.pt.md)

> Tried on a real purifier: **Eleva 300X** `LAP-C341S-WEU` and **EverestAir** `LAP-EL551S-AEUR`. For every other model see [Supported purifiers](docs/guides/compatibility.md). Home Assistant 2026.7.0 or later.

## What you get

- **Fan**: on and off, the speeds and the modes of your model.
- **Measurements**: PM 1.0, PM 2.5, PM 10, air quality and filter life.
- **Settings**: display, display lock, light detection, mute, vent angle and the extra functions of the Eleva.
- **Timer** of the purifier itself: it works even when Home Assistant is off.
- **Function mapping**: adds a function of the app that the integration does not know yet.

What you see depends on what your model has: the [table of models](docs/guides/compatibility.md) lists it.

## What you can do with it

- Run the purifier faster when the air is bad, and quietly at night.
- Switch it off after some time, also when Home Assistant is off.
- Follow PM values and air quality over time, and compare rooms.
- Get a notice before a filter is used up.
- Use one dashboard, and one voice assistant, for the purifier and the rest of the house.

Ready automations are under [Automation examples](docs/guides/automations.md#automation-examples).

## Installing and updating

You need Home Assistant 2026.7.0 or later, an internet connection, and a purifier already added to the VeSync app with an e-mail and password account. Before you start, look for the exact code of your purifier in the [table of models](docs/guides/compatibility.md#models-and-functions).

### 1. Download the integration

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 or later, with the Marketplace:**

1. Press the button above and confirm. Or open Settings → Marketplace → **Add from link** and enter `https://github.com/robertomarturano/ha-levoit-eleva-x`. Home Assistant can ask you to connect a GitHub account.
2. Open **Levoit Eleva X** and press **Install**. The first time, Home Assistant asks you to accept a notice about the risks of community projects.
3. Restart Home Assistant.

**Home Assistant 2026.7 to 2026.10, with HACS already installed:**

Use the same button, or add `https://github.com/robertomarturano/ha-levoit-eleva-x` in HACS as a custom repository of type integration. Then download **Levoit Eleva X** and restart Home Assistant.

**By hand, without the Marketplace or HACS:**

1. Download `levoit_eleva_x-X.Y.Z-install.zip` from the [latest release](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest).
2. Back up the folder `/config/custom_components/levoit_eleva_x`, if you already have it.
3. Extract the ZIP so that `/config/custom_components/levoit_eleva_x/manifest.json` exists.
4. Restart Home Assistant, then refresh the browser page (Ctrl+F5).

### 2. Connect your VeSync account

Open Settings → Devices & services → **Add integration**, choose **Levoit Eleva X** and enter these three values:

- **Email address**: the address of your VeSync account.
- **Password**: the password of the same account.
- **Country**: the country chosen in the VeSync account. The one set in Home Assistant is proposed. It decides which VeSync server is used.

Your purifiers appear with their entities. Which ones you see, and what each does, is in [Controls](docs/guides/controls.md). If something is unavailable, see [Problems](docs/guides/problems.md).

If the form shows an error:

- **“Authentication failed”**: check the address and the password by signing in to the VeSync app. Two-step verification is not supported: if it is on in your VeSync account, turn it off.
- **“Cannot connect to VeSync or cloud rate limit reached”**: the password may be right. Wait some minutes and try again.
- **“No supported Levoit purifier found”**: check the country, and that the purifier is in this account and in the [table](docs/guides/compatibility.md#models-and-functions).

Home Assistant can also find the purifier by itself, when it joins the same network with a name that starts with `levoit-`. The integration then appears among the discovered ones; you still enter the three values. This has not been tried yet.

### Updating

- **With the Marketplace or HACS:** the update appears in Settings. Install it and restart Home Assistant.
- **By hand:** repeat the steps with the new ZIP file. In both cases read the [changelog](CHANGELOG.md) first.

**Why a GitHub account:** this integration is added from its address, so Home Assistant asks GitHub whether there is a new version. You connect your own free account only once, and Home Assistant reads only public information. If you disconnect it, the integration keeps working but you no longer get update notices. With the ZIP file no account is needed: the integration itself looks for a new version once a day ([how](docs/guides/settings.md#new-versions-of-the-integration)).

When you update, keep the existing entry: names, entity IDs and settings stay. A new purifier that you add to the VeSync app appears in Home Assistant by itself, usually within a minute.

### Going back to an earlier version

- **With the Marketplace:** open **Levoit Eleva X**, choose **Install another version** from the menu, then restart Home Assistant.
- **By hand:** put back the folder you saved and restart Home Assistant.

### Removing

1. Delete the **Levoit Eleva X** entry in Settings → Devices & services.
2. Press **Uninstall** in the Marketplace, remove it from HACS, or delete the folder `/config/custom_components/levoit_eleva_x`.
3. Restart Home Assistant. The purifier stays in your VeSync account.

## Known limitations

- It works only through the internet: if the VeSync cloud or your line is down, there is no control. There is no local control.
- VeSync publishes no official interface for this. A change on their side can stop the integration.
- A change can take some minutes to show ([why](docs/guides/settings.md#updates-and-confirmation-window)).
- VeSync limits the requests of each account; the app and the integration share the limit.
- Only air purifiers are supported. Humidifiers, fans, plugs and other VeSync products are ignored; the official VeSync integration may support them. If you use both with the same account, each purifier appears twice and the requests of both count towards the same limit. Disabling a device in one of them does not reduce the requests of that integration.
- The times of the quiet period and the automatic cleaning of the Vital Pet models are only in the app.

## Documentation

All the pages are in the [index](docs/README.md): controls, timer, settings, Alexa, automations, function mapping, problems and removal.

## Licence

Free for noncommercial purposes, also to change and share, under the [PolyForm Noncommercial License 1.0.0](LICENSE). Commercial use needs the written permission of the author, Roberto Marturano. The flag font in `frontend/assets` has its own licence, OFL.

## Thanks

To the authors of [pyvesync](https://github.com/webdjoe/pyvesync) (MIT licence), the library this integration uses to talk to VeSync. It is a separate project: problems of this integration are reported here, not there.

Independent project, not made or supported by Levoit or VeSync: see the [disclaimer](DISCLAIMER.md).
