# Changelog

What changed for those who use the integration. A number such as BUG-062 is the one of the corrected defect.

## 1.0.0

The first published version: [what it does, models and limits](docs/releases/1.0.0.md).

- **Firmware notice:** its own icon in place of the logo of the integration.
- **Function mapping:** the page has the link to the form on GitHub, to send the log of a mapping.
- **Support files:** in the diagnostics, in the mapping log and in the detailed log an IPv6 address could stay readable when it was cut, written with dashes or joined to other characters. Now it is hidden. No published version had this defect. Some rare forms can still stay readable: read a file before you share it. (BUG-079)

## 0.9.20

- **Firmware notice:** a purifier can have two firmwares, and an update of the second one was not told. Now it is, and both versions are shown as in the VeSync app, for example 1.0.08 (1.0.10). (BUG-080)
- The diagnostics say which firmware versions VeSync gave for each part of the purifier.

## 0.9.19

- **New sensors on the Eleva:** pre-filter life and filter days remaining, as VeSync counts them.
- **New sensor on the Eleva, EverestAir and Vital:** ambient light, on when the purifier sees light in the room. It is unknown while light detection is off.
- **Firmware notice:** once a day the integration asks VeSync whether a purifier has a newer firmware. It installs nothing.
- Documentation and sign-in form: two-step verification is not supported; what happens if you also use the official VeSync integration.

## 0.9.18

- Guides: dates and names of the tests removed. Nothing changes in the integration.

## 0.9.17

- **Settings menu:** shorter names, so a telephone no longer cuts them. "Cloud-registered devices" is now "Cloud registration", "Updates and cloud confirmation" is "Cloud confirmation", "New versions of the integration" is "New versions"; the same pages open. (BUG-078)

## 0.9.16

- **Eleva: Dynamic manual can be changed only in Manual, Dynamic sleep only in Sleep**, with the purifier on; not in Turbo. At other times the switch is unavailable, as Auto profile already is outside Automatic. An automation has to choose the mode first. The setting in the purifier does not change.
- **EverestAir, Vital and Vital Pet:** after a very short timer the timer window no longer keeps saying "Waiting for confirmation…", and a new timer can start as soon as the purifier is on again. While the second timer waits for its confirmation, an old state of the first one no longer counts. (BUG-075)
- **EverestAir, Vital and Vital Pet:** a timer command that VeSync refuses with an unusual code no longer leaves the timer unknown for some minutes. (BUG-076)
- The user guide says what a power cut does to the timer and to the settings of the Eleva 300X and of the EverestAir.

## 0.9.15

- **A command that VeSync accepts but never shows is no longer dropped in silence.** At the end of the confirmation window a notification names the purifier and the controls concerned. It goes away by itself if the change shows up later. (BUG-071)
- **Mute is always sent**, also when it was changed in the app a moment before. (BUG-072)
- **Core, LV-PUR131S, LV-RH131S and Sprout:** when VeSync sends an incomplete status, the last values stay for up to 90 seconds, then the entities are unavailable. Before, the first ones could show old values for hours, and the LV-PUR131S was unavailable at once. (BUG-073)
- After a command that failed or got no answer, the state is read again at once. (BUG-074)

## 0.9.14

- The [disclaimer](DISCLAIMER.md) says that GitHub sees the address of your home also after a reload of the integration. (BUG-064)
- French, Spanish and German: a sign such as ":" or "%" no longer goes to a new line by itself. Portuguese: a label of Home Assistant corrected in the README.

## 0.9.13

- "Check for updates" pressed during the daily check no longer sends a second request to GitHub. (BUG-062)
- The [disclaimer](DISCLAIMER.md) says exactly when GitHub sees the address of your home. (BUG-063)
- Tested on Home Assistant 2026.12.4 too.
- The [known bugs](docs/releases/known-bugs.md) of each version are listed with their number.

## 0.9.12

- The user guide is divided into short pages, in seven languages, with an [index](docs/README.md).
- **Notice of new versions** for those who copy the files by hand: once a day the integration asks GitHub, without an account, and shows the new version in Settings → System → Updates. It installs nothing. On at first; Configure → New versions of the integration. With the Marketplace or HACS it stays off, because they tell you already.
- Licence: free for noncommercial purposes ([PolyForm Noncommercial 1.0.0](LICENSE)).
- README with every step to install, update, go back and remove.
- The links to the documentation and to the reports open the page of this project.

## 0.9.11

- **Sign-in form:** the country is chosen from a list, and the one set in Home Assistant is proposed. What you typed stays after an error, and an unexpected error is explained. (BUG-058)
- **To change in automations:** the choices of **Auto profile** and **Light ring** are now fixed names, the same in every language: `daily_comfort`, `focused_purification`, `advanced_care`; `bright`, `dimmed`. On screen nothing changes.
- Clearer texts in all seven languages, and the menus of Home Assistant named as on screen. New names, with the same entity IDs: in Italian the vent angle, the words of the PM quality and the button that starts the timer; in German one auto profile.
- The user guide is more complete: settings page by page, sign-in errors, values to use in automations.

## 0.9.10

- If Home Assistant starts while the internet or VeSync is not reachable, the integration waits and connects by itself. Before, it asked for the password. (BUG-056)
- If VeSync refuses the renewed session too, the integration no longer repeats the sign-in hundreds of times. (BUG-057)
- pyvesync 3.6.0 and 3.7.0 are accepted too.

## 0.9.9

- A command sent while the integration was reading the cloud could be lost without a message. Corrected. (BUG-055)

## 0.9.8

- Device names, addresses and identifiers no longer appear in the detailed log. (BUG-045)
- The settings menu has icons, and each page a **Main menu** button.

## 0.9.7

- On the Eleva the auto profile can be changed only in Automatic; display, light ring and mute not in Sleep, as in the VeSync app.
- Two opposite commands close together no longer make a control jump back. (BUG-054)
- Core, LV131S and Sprout: a control no longer returns to its old value after a command. (BUG-050) Core 200S works with its night light dimmed. (BUG-051)
- Sprout: on, off and display are always sent. (BUG-052)
- A refused mute no longer makes its switch unavailable. (BUG-053)
- A network error after a command no longer makes the purifier unavailable at once. (BUG-044)

## 0.9.6

- While the cloud confirms a command, a control keeps its normal look and shows what you asked for.

## 0.9.2 to 0.9.5

- Option **Speed numbers for Alexa**: say 1, 2 or 3 instead of a percentage; "lower" and "raise" move one speed (BUG-048), and the number is understood on the EverestAir too (BUG-049).
- Texts of the six translations corrected. (BUG-019)
- Fewer interruptions after a network error. (BUG-044)

## 0.9.1

- Eleva: the slider has speeds 1 to 3, as in the app. Turbo is only a mode. **Automations that used 100 % for Turbo must choose the `turbo` mode.**
- EverestAir: the timer starts also right after switching on. (BUG-046)

## 0.9.0

- 62 models. The sensor **Model verification** says what was tried on a real purifier.
- Eleva: auto profile, Adaptive start, Dynamic manual, Dynamic sleep, light ring and quiet period. EverestAir: vent angle, ECO and timer.
- Reconfiguration of the account, automatic discovery, an explanation under every field.
- The old speed or mode no longer comes back while a newer command waits. (BUG-036) The timer window is right also when the entity is shown in hours. (BUG-043) A network error after a command does not make the purifier unavailable at once. (BUG-044)
- Function mapping: private values are hidden in the log (BUG-037), and what is left to put back is always said (BUG-038).
- More versions of pyvesync accepted. (BUG-041) A new sign-in reloads the integration only once. (BUG-042) Ready for coming versions of Home Assistant. (BUG-039, BUG-040)
- The status is read every 120 seconds; the interval is no longer an option.
- **From a version before 0.9.0:** delete the disabled old `vesync_purifiers` entry and the folder `custom_components/vesync_purifiers`, if still there.

## Before 0.9.0

- 0.8: guided function mapping, Turbo, the Current mode sensor. 0.7: discovery mode, unknown purifiers with sensors only, timer countdown. 0.6: faster state on the Eleva. 0.5: support mode. 0.3: PM quality, purifier timer, mute, seven languages.
