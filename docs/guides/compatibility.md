# Supported purifiers

🇮🇹 [Italiano](compatibility.it.md) · 🇪🇸 [Español](compatibility.es.md) · 🇫🇷 [Français](compatibility.fr.md) · 🇩🇪 [Deutsch](compatibility.de.md) · 🇳🇱 [Nederlands](compatibility.nl.md) · 🇵🇹 [Português](compatibility.pt.md)

The integration works through the VeSync cloud, with the same account you use in the VeSync app. A purifier is recognised by its exact model code. Home Assistant shows the code on the purifier's page, as the model.

## Models and functions

<!-- supported models -->

| Model | Speeds and modes | Other functions | Model verification |
| --- | --- | --- | --- |
| **Eleva 300X** `LAP-C341S-WEU` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Audio mute, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Verified. Tried: Power, Mode, Fan level, Enable display, Display lock, Light detection, Audio mute, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring |
| **Eleva 300X** `LAP-C341S-WUSZ` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva 300X** `LAP-C341S-WJP`, `LAP-C341S-WAAR` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Audio mute, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva C312S** `LAP-C312S-WEUR` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Audio mute, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva C312S** `LAP-C312S-WUSZ` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva C342S** `LAP-C342S-WUSR` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period | Not verified |
| **Eleva 500X** `LAP-C511S-WEU` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Audio mute, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva 500X** `LAP-C511S-WUS`, `LAP-C512S-WUS` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva 500Z** `LAP-C541S-WEU` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Audio mute, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **Eleva 500Z** `LAP-C542S-WUS` | 3 speeds; Manual, Automatic, Sleep, Turbo | Enable display, Display lock, Light detection, Native timer, Auto profile, Adaptive start, Dynamic manual, Dynamic sleep, Quiet period, Light ring | Not verified |
| **EverestAir** `LAP-EL551S-AEUR` | 3 speeds; Sleep, Manual, Automatic, Turbo, ECO | Enable display, Display lock, Light detection, Native timer, Vent angle | Verified. Tried: Power, Mode, Fan level, Enable display, Display lock, Light detection, Native timer, Vent angle, ECO |
| **EverestAir** `LAP-EL551S-AUS`, `LAP-EL551S-WEU`, `LAP-EL551S-WUS` | 3 speeds; Sleep, Manual, Automatic, Turbo, ECO | Enable display, Display lock, Light detection, Native timer, Vent angle | Not verified |
| **Vital 100S** `LAP-V102S-AASR`, `LAP-V102S-WUS`, `LAP-V102S-WEU`, `LAP-V102S-AUSR`, `LAP-V102S-WJP`, `LAP-V102S-AJPR`, `LAP-V102S-AEUR` | 4 speeds; Sleep, Manual, Automatic, Pet | Enable display, Display lock, Light detection, Native timer | Not verified |
| **Vital 200S** `LAP-V201S-AASR`, `LAP-V201S-WJP`, `LAP-V201S-WEU`, `LAP-V201S-WUS`, `LAP-V201-AUSR`, `LAP-V201S-AUSR`, `LAP-V201S-AEUR` | 4 speeds; Sleep, Manual, Automatic, Pet | Enable display, Display lock, Light detection, Native timer | Not verified |
| **Vital Pet** `LAP-P201S-WUS` | 3 speeds; Manual, Sleep, Quiet odor shield, Balanced odor shield, Performance odor shield | Enable display, Display lock, Audio mute, Native timer | Not verified |
| **Vital Pet Pro** `LAP-P501S-WUSR`, `LAP-P501S-AUSR`, `LAP-P501S-AUKR`, `LAP-P501S-AJPR`, `LAP-P501S-AASR` | 3 speeds; Manual, Sleep, Quiet odor shield, Balanced odor shield, Performance odor shield | Enable display, Display lock, Audio mute, Native timer | Not verified |
| **Core 200S** `Core200S`, `LAP-C201S-AUSR`, `LAP-C202S-WUSR` | 3 speeds; Sleep, Manual | Enable display, Display lock, Nightlight | Not verified |
| **Core 300S** `Core300S`, `LAP-C301S-WJP`, `LAP-C302S-WUSB`, `LAP-C301S-WAAA`, `LAP-C302S-WGC` | 3 speeds; Sleep, Manual, Automatic | Enable display, Display lock | Not verified |
| **Core 400S** `Core400S`, `LAP-C401S-WJP`, `LAP-C401S-WUSR`, `LAP-C401S-WAAA`, `LAP-C401S-WAEA` | 4 speeds; Sleep, Manual, Automatic | Enable display, Display lock | Not verified |
| **Core 600S** `Core600S`, `LAP-C601S-WUS`, `LAP-C601S-WUSR`, `LAP-C601S-WEU` | 4 speeds; Sleep, Manual, Automatic | Enable display, Display lock | Not verified |
| **LV131S** `LV-PUR131S` | 3 speeds; Sleep, Manual, Automatic | Enable display | Not verified |
| **LV131S** `LV-RH131S-WM`, `LV-RH131S` | 3 speeds; Sleep, Manual, Automatic | Enable display, Display lock | Not verified |
| **Sprout Air** `LAP-B851S-WEU`, `LAP-B851S-WNA`, `LAP-B851S-AEUR`, `LAP-B851S-AUS`, `LAP-B851S-WUS`, `LAP-BAY-MAX01S` | 3 speeds; Sleep, Manual, Automatic | Enable display, Display lock | Not verified |

<!-- end of supported models -->

- **Speeds and modes** are on the fan entity. The other functions are separate entities on the purifier's page.
- Measurements and filter life are shown on every model that reports them. If a sensor is missing, the purifier does not report that value. Only [Reported power](#what-reported-power-is-for) is created disabled, on the models in the table.
- A Levoit purifier whose code is not in the table appears with sensors only: see [Unknown purifiers](support.md#discovery-mode-and-unknown-purifiers).

## What “Model verification” means

Every model in the table has a diagnostic sensor called **Model verification**. It says how much of that exact model was tried on a real purifier:

- **Verified**: every function in the table was tried.
- **Partly verified**: some functions were tried. The table lists them after “Tried”.
- **Not verified**: nothing was tried on this model. The commands come from the VeSync app, from the library the integration uses, or from recordings made by other people. They may work, but nobody has checked.

Today two models were tried, and both are verified:

- **Eleva 300X, `LAP-C341S-WEU`**: on/off, modes, speeds, display, display lock, light detection, mute and timer were tried. The six functions under [Extra functions of the Eleva](controls.md#extra-functions-of-the-eleva) were tried too, Adaptive start through function mapping; the quiet period was tried on **Follows the light** and **Off**, not on **Scheduled**.
- **EverestAir, `LAP-EL551S-AEUR`**: on/off, the three speeds, Sleep, Turbo, Automatic, display, light detection, timer, vent angle (45 and 90 degrees), ECO and display lock were tried. Everything in the table was tried.

Two purifiers with the same name but different codes count as different models.

**Of what is new in version 0.9.0, only the timer, the vent angle and ECO of the EverestAir `LAP-EL551S-AEUR`, and the six extra functions of the Eleva 300X `LAP-C341S-WEU`, have been tried on a purifier.** New here are the other Eleva models, Vital Pet and Vital Pet Pro, one Core 400S code (`LAP-C401S-WAEA`), the six extra Eleva functions, ECO, the vent angle, and the timer on models other than Eleva.

## What “Reported power” is for

The diagnostic sensor **Reported power** only says whether the purifier is on or off, as last read from the cloud; right after a command from Home Assistant it already shows the new state. It controls nothing and adds no cloud requests. It is meant for unknown purifiers, which have no fan entity: there it is the only way to see whether they are on. On the models in the table the fan already says the same, so the sensor is created disabled. You can enable it from its settings: Home Assistant then reloads the integration after about 30 seconds.

## Functions not yet tried on your model

You can use them like the others. If VeSync or the purifier refuses the command, Home Assistant shows: “The command did not succeed. This function has not been tried yet on your model: see the guide.” What to do:

1. Check that the purifier is on and online, and that the VeSync app shows the same function for it.
2. Try once more after a few minutes. If the command is refused again, stop there and use the app for that function.
3. Look at the app or at the purifier to see whether anything changed.

If you want to help, send a report. Also tell us when a function works: that is how it becomes verified.

1. Switch on **Support mode** for the shortest time ([how](support.md#support-mode)), then give the command once more.
2. Open Settings → Devices & services → Levoit Eleva X, open the three-dot menu of the integration entry and choose **Download diagnostics**. If you used [function mapping](support.md#function-mapping), download the diagnostics of the purifier's page too: that file holds the mapping log.
3. **Read the file before you share it.** It holds no passwords, account data or device identifiers, but Home Assistant adds its own information, such as the time zone and the list of custom components.
4. Add the model code, what you pressed, and what the app and the purifier showed.

Then open a report with one of the [forms of the project](https://github.com/robertomarturano/ha-levoit-eleva-x/issues/new/choose). The page is public: attach only a file you have read.

## Home Assistant versions

From 2026.7.0 to the current stable version. The complete tests, with a simulated cloud, pass on 2026.7.0, 2026.7.4, 2026.8.3, 2026.9.4, 2026.10.4, 2026.11.3 and 2026.12.4, with pyvesync 3.4.2, 3.5.1, 3.6.0 and 3.7.0. The purifiers were tried with Home Assistant 2026.12.3 and pyvesync 3.4.2.
