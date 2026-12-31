# Ondersteunde luchtreinigers

🇬🇧 [English](compatibility.md) · 🇮🇹 [Italiano](compatibility.it.md) · 🇪🇸 [Español](compatibility.es.md) · 🇫🇷 [Français](compatibility.fr.md) · 🇩🇪 [Deutsch](compatibility.de.md) · 🇵🇹 [Português](compatibility.pt.md)

De integratie werkt via de VeSync-cloud, met hetzelfde account als de VeSync-app. Ze herkent een luchtreiniger aan de exacte modelcode. Home Assistant toont die code als model op de pagina van de luchtreiniger.

## Modellen en functies

<!-- supported models -->

| Model | Standen en modi | Andere functies | Modelcontrole |
| --- | --- | --- | --- |
| **Eleva 300X** `LAP-C341S-WEU` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Geluid dempen, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Geverifieerd. Geprobeerd: Aan/uit, Modus, Ventilatorstand, Display inschakelen, Schermvergrendeling, Lichtdetectie, Geluid dempen, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring |
| **Eleva 300X** `LAP-C341S-WUSZ` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva 300X** `LAP-C341S-WJP`, `LAP-C341S-WAAR` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Geluid dempen, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva C312S** `LAP-C312S-WEUR` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Geluid dempen, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva C312S** `LAP-C312S-WUSZ` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva C342S** `LAP-C342S-WUSR` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode | Niet geverifieerd |
| **Eleva 500X** `LAP-C511S-WEU` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Geluid dempen, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva 500X** `LAP-C511S-WUS`, `LAP-C512S-WUS` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva 500Z** `LAP-C541S-WEU` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Geluid dempen, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **Eleva 500Z** `LAP-C542S-WUS` | 3 standen; Handmatig, Automatisch, Slaap, Turbo | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Automatisch profiel, Adaptieve start, Dynamisch handmatig, Dynamische slaap, Stille periode, Lichtring | Niet geverifieerd |
| **EverestAir** `LAP-EL551S-AEUR` | 3 standen; Slaap, Handmatig, Automatisch, Turbo, ECO | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Hoek van de luchtuitlaat | Geverifieerd. Geprobeerd: Aan/uit, Modus, Ventilatorstand, Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Hoek van de luchtuitlaat, ECO |
| **EverestAir** `LAP-EL551S-AUS`, `LAP-EL551S-WEU`, `LAP-EL551S-WUS` | 3 standen; Slaap, Handmatig, Automatisch, Turbo, ECO | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer, Hoek van de luchtuitlaat | Niet geverifieerd |
| **Vital 100S** `LAP-V102S-AASR`, `LAP-V102S-WUS`, `LAP-V102S-WEU`, `LAP-V102S-AUSR`, `LAP-V102S-WJP`, `LAP-V102S-AJPR`, `LAP-V102S-AEUR` | 4 standen; Slaap, Handmatig, Automatisch, Huisdieren | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer | Niet geverifieerd |
| **Vital 200S** `LAP-V201S-AASR`, `LAP-V201S-WJP`, `LAP-V201S-WEU`, `LAP-V201S-WUS`, `LAP-V201-AUSR`, `LAP-V201S-AUSR`, `LAP-V201S-AEUR` | 4 standen; Slaap, Handmatig, Automatisch, Huisdieren | Display inschakelen, Schermvergrendeling, Lichtdetectie, Ingebouwde timer | Niet geverifieerd |
| **Vital Pet** `LAP-P201S-WUS` | 3 standen; Handmatig, Slaap, Geurschild stil, Geurschild gebalanceerd, Geurschild krachtig | Display inschakelen, Schermvergrendeling, Geluid dempen, Ingebouwde timer | Niet geverifieerd |
| **Vital Pet Pro** `LAP-P501S-WUSR`, `LAP-P501S-AUSR`, `LAP-P501S-AUKR`, `LAP-P501S-AJPR`, `LAP-P501S-AASR` | 3 standen; Handmatig, Slaap, Geurschild stil, Geurschild gebalanceerd, Geurschild krachtig | Display inschakelen, Schermvergrendeling, Geluid dempen, Ingebouwde timer | Niet geverifieerd |
| **Core 200S** `Core200S`, `LAP-C201S-AUSR`, `LAP-C202S-WUSR` | 3 standen; Slaap, Handmatig | Display inschakelen, Schermvergrendeling, Nachtlicht | Niet geverifieerd |
| **Core 300S** `Core300S`, `LAP-C301S-WJP`, `LAP-C302S-WUSB`, `LAP-C301S-WAAA`, `LAP-C302S-WGC` | 3 standen; Slaap, Handmatig, Automatisch | Display inschakelen, Schermvergrendeling | Niet geverifieerd |
| **Core 400S** `Core400S`, `LAP-C401S-WJP`, `LAP-C401S-WUSR`, `LAP-C401S-WAAA`, `LAP-C401S-WAEA` | 4 standen; Slaap, Handmatig, Automatisch | Display inschakelen, Schermvergrendeling | Niet geverifieerd |
| **Core 600S** `Core600S`, `LAP-C601S-WUS`, `LAP-C601S-WUSR`, `LAP-C601S-WEU` | 4 standen; Slaap, Handmatig, Automatisch | Display inschakelen, Schermvergrendeling | Niet geverifieerd |
| **LV131S** `LV-PUR131S` | 3 standen; Slaap, Handmatig, Automatisch | Display inschakelen | Niet geverifieerd |
| **LV131S** `LV-RH131S-WM`, `LV-RH131S` | 3 standen; Slaap, Handmatig, Automatisch | Display inschakelen, Schermvergrendeling | Niet geverifieerd |
| **Sprout Air** `LAP-B851S-WEU`, `LAP-B851S-WNA`, `LAP-B851S-AEUR`, `LAP-B851S-AUS`, `LAP-B851S-WUS`, `LAP-BAY-MAX01S` | 3 standen; Slaap, Handmatig, Automatisch | Display inschakelen, Schermvergrendeling | Niet geverifieerd |

<!-- end of supported models -->

- **Standen en modi** bedient u via de ventilatorentiteit. De andere functies zijn aparte entiteiten op de pagina van de luchtreiniger.
- Metingen en levensduur van de filters verschijnen bij elk model dat ze meldt. Ontbreekt er een sensor, dan meldt de luchtreiniger die waarde niet. Alleen [Gemelde aan/uit-status](#waarvoor-gemelde-aanuit-status-dient) wordt uitgeschakeld aangemaakt, bij de modellen in de tabel.
- Een Levoit-luchtreiniger waarvan de code niet in de tabel staat, verschijnt alleen met sensoren: zie [Onbekende luchtreinigers](support.nl.md#discoverymodus-en-onbekende-luchtreinigers).

## Wat “Modelcontrole” betekent

Elk model in de tabel heeft een diagnostische sensor met de naam **Modelcontrole**. Die zegt hoeveel van precies dat model op een echte luchtreiniger is geprobeerd:

- **Geverifieerd**: elke functie in de tabel is geprobeerd.
- **Deels geverifieerd**: enkele functies zijn geprobeerd. De tabel noemt ze na “Geprobeerd”.
- **Niet geverifieerd**: op dit model is niets geprobeerd. De opdrachten komen uit de VeSync-app, uit de bibliotheek die de integratie gebruikt of uit opnamen van andere mensen. Misschien werken ze, maar niemand heeft het gecontroleerd.

Tot nu toe zijn twee modellen geprobeerd, beide geverifieerd:

- **Eleva 300X, `LAP-C341S-WEU`**: geprobeerd zijn aan/uit, modi, standen, display, schermvergrendeling, lichtdetectie, het dempen van het geluid en timer. Ook de zes [extra functies van de Eleva](controls.nl.md#extra-functies-van-de-eleva) zijn geprobeerd, Adaptieve start via het koppelen van functies; de stille periode is geprobeerd op **Volgt het omgevingslicht** en **Uit**, niet op **Volgens schema**.
- **EverestAir, `LAP-EL551S-AEUR`**: geprobeerd zijn aan/uit, de drie standen, Slaap, Turbo, Automatisch, display, lichtdetectie, timer, de hoek van de luchtuitlaat (45 en 90 graden), ECO en de schermvergrendeling. Alles in de tabel is geprobeerd.

Twee luchtreinigers met dezelfde naam maar verschillende codes gelden als verschillende modellen.

**Van het nieuwe in versie 0.9.0 zijn alleen de timer, de hoek van de luchtuitlaat en ECO van de EverestAir `LAP-EL551S-AEUR`, en de zes extra functies van de Eleva 300X `LAP-C341S-WEU`, op een luchtreiniger geprobeerd.** Nieuw zijn de andere Eleva-modellen, Vital Pet en Vital Pet Pro, één code van de Core 400S (`LAP-C401S-WAEA`), de zes extra functies van de Eleva, ECO, de hoek van de luchtuitlaat en de timer op andere modellen dan de Eleva.

## Waarvoor “Gemelde aan/uit-status” dient

De diagnostische sensor **Gemelde aan/uit-status** zegt alleen of de luchtreiniger aan of uit is, volgens de laatste uitlezing van de cloud; direct na een opdracht van Home Assistant toont hij al de nieuwe status. Hij bedient niets en veroorzaakt geen extra cloudverzoeken. Hij is bedoeld voor onbekende luchtreinigers, die geen ventilatorentiteit hebben: daar is dit de enige manier om te zien of ze aan staan. Bij de modellen in de tabel toont de ventilator dit al, daarom wordt de sensor uitgeschakeld aangemaakt. U kunt hem inschakelen in de instellingen ervan: Home Assistant laadt de integratie dan na ongeveer 30 seconden opnieuw.

## Functies die op uw model nog niet zijn geprobeerd

U kunt ze gebruiken zoals de andere. Weigert VeSync of de luchtreiniger de opdracht, dan toont Home Assistant: “De opdracht is niet gelukt. Deze functie is nog niet op uw model geprobeerd: zie de handleiding.” Wat u kunt doen:

1. Controleer of de luchtreiniger aan en online is, en of de VeSync-app dezelfde functie toont.
2. Probeer het na een paar minuten nog één keer. Wordt de opdracht weer geweigerd, laat het dan daarbij en gebruik voor die functie de app.
3. Kijk in de app of op de luchtreiniger of er iets is veranderd.

Wilt u helpen, stuur dan een rapport. Meld het ook als een functie wel werkt: zo wordt ze geverifieerd.

1. Zet de **Ondersteuningsmodus** voor de kortste tijd aan ([zo doet u dat](support.nl.md#ondersteuningsmodus)) en geef de opdracht nog één keer.
2. Open Instellingen → Apparaten en diensten → Levoit Eleva X, open het menu met drie puntjes van de integratievermelding en kies **Download diagnostieken**. Hebt u [functies gekoppeld](support.nl.md#functies-koppelen), download dan ook de diagnostiek op de pagina van de luchtreiniger: dat bestand bevat het koppelingslogboek.
3. **Lees het bestand voordat u het deelt.** Het bevat geen wachtwoorden, accountgegevens of apparaat-ID’s, maar Home Assistant voegt eigen informatie toe, zoals de tijdzone en de lijst met aangepaste componenten.
4. Vermeld de modelcode, wat u hebt ingedrukt en wat de app en de luchtreiniger lieten zien.

Maak daarna een melding met een van de [formulieren van het project](https://github.com/robertomarturano/ha-levoit-eleva-x/issues/new/choose). De pagina is openbaar: voeg alleen een bestand toe dat u hebt gelezen.

## Versies van Home Assistant

Van 2026.7.0 tot de huidige stabiele versie. De volledige tests, met een gesimuleerde cloud, slagen met 2026.7.0, 2026.7.4, 2026.8.3, 2026.9.4, 2026.10.4, 2026.11.3 en 2026.12.4 en met pyvesync 3.4.2, 3.5.1, 3.6.0 en 3.7.0. De luchtreinigers zijn geprobeerd met Home Assistant 2026.12.3 en pyvesync 3.4.2.
