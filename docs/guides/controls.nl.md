# Bediening

🇬🇧 [English](controls.md) · 🇮🇹 [Italiano](controls.it.md) · 🇪🇸 [Español](controls.es.md) · 🇫🇷 [Français](controls.fr.md) · 🇩🇪 [Deutsch](controls.de.md) · 🇵🇹 [Português](controls.pt.md)

Na een opdracht kan de cloud enkele minuten nodig hebben om de nieuwe status te tonen. Tot dan ziet de bediening er normaal uit en toont die wat u hebt gevraagd ([Bevestigingstermijn](settings.nl.md#updates-en-bevestigingstermijn)). De integratie herhaalt een opdracht niet vanzelf, met één uitzondering: was de aanmelding bij VeSync verlopen, dan meldt ze zich opnieuw aan en verstuurt ze de opdracht nog één keer. Welke opdrachten nooit worden herhaald, staat bij [Verlopen aanmelding](settings.nl.md#verlopen-aanmelding).

## Stand en modus

- Kiest u een stand, dan gaat de luchtreiniger naar **Handmatig**. Staat de Eleva uit, dan gaat hij ook aan zodra u een stand of modus kiest.
- **Standen en Turbo**: op de Eleva en de EverestAir heeft de schuifregelaar de standen 1, 2 en 3 (33, 66 en 100%), net als in de app. Turbo is een modus, sterker dan stand 3, en toont geen percentage; op de Eleva toont de sensor “Huidige ventilatorstand” dan 4. “Ventilatorsnelheid verlagen” gaat vanuit Turbo naar stand 3. Zolang de stand onbekend is, bijvoorbeeld de eerste minuten nadat u Automatisch of Slaap hebt gekozen, zet “Ventilatorsnelheid verlagen” de luchtreiniger uit. Tot en met versie 0.9.0 was 100% op de Eleva Turbo: een automatisering die dat voor Turbo gebruikte, moet nu de modus `turbo` kiezen.
- Bij modellen met vier standen heeft de schuifregelaar 25, 50, 75 en 100%. In Turbo doet “Ventilatorsnelheid verhogen” niets.
- **ECO** (alleen EverestAir) is Automatisch met het energiezuinige profiel van de app. U kiest het in de lijst met modi van de ventilator. Wordt ECO geweigerd, dan kan de luchtreiniger in Automatisch blijven. Kiest u daarna **Automatisch**, dan stopt ECO. Een ander profiel dat u in de app koos, blijft zoals het is. Geprobeerd op de EverestAir `LAP-EL551S-AEUR`.
- **Huisdieren** (Vital) en de drie geurschildmodi (Vital Pet, Vital Pet Pro) zijn die van de app. De automatische reiniging van de Vital Pet-modellen is niet beschikbaar. Niet op een luchtreiniger geprobeerd.
- De Eleva heeft ook twee sensoren. **Huidige modus** toont Uit, Handmatig, Automatisch, Slaap of Turbo. **Huidige ventilatorstand** is de stand waarop de ventilator echt draait: 1 tot en met 3, of 4 bij Turbo; staat de luchtreiniger uit, dan is de waarde 0 of onbekend.

## Hoek van de luchtuitlaat (EverestAir)

Kies 45°, 60°, 75° of 90°. De luchtreiniger moet aan staan: Home Assistant zet hem niet voor u aan en laat u dat weten. 45° en 90° zijn op de EverestAir `LAP-EL551S-AEUR` geprobeerd.

## Display en lichtdetectie

Zolang **Lichtdetectie** aan staat, bepaalt de luchtreiniger zelf wat het display doet. Daarom kunt u **Display inschakelen** pas gebruiken als lichtdetectie uit is. Op de Eleva is de bediening niet beschikbaar tot de cloud dat bevestigt; op de EverestAir en Vital wordt de opdracht met een melding geweigerd. In de modus Slaap kunt u het display van de Eleva helemaal niet wijzigen, net als in de app. De integratie zet lichtdetectie niet voor u uit. **Schermvergrendeling** blokkeert de knoppen op de luchtreiniger.

Op de Vital Pet-modellen worden het display en de vergrendeling samen met andere instellingen verstuurd, overgenomen uit de laatste status. Heeft de luchtreiniger die niet gemeld, dan wordt er niets verstuurd en zegt een melding dat. Probeer het na de volgende update opnieuw.

## Geluid dempen

Staat dit aan, dan maakt de luchtreiniger geen geluiden. De luchtreiniger moet al aan staan. Enkele minuten na een wijziging, totdat de cloud die bevestigt, wordt de omgekeerde wijziging met een melding geweigerd. Niet elke Eleva heeft deze bediening: zie de [tabel](compatibility.nl.md#modellen-en-functies).

## Nachtlicht (Core 200S)

Het lampje van de luchtreiniger: aan, gedimd of uit. Niet op een luchtreiniger geprobeerd.

## Extra functies van de Eleva

Deze zes functies van de app hoeft u niet meer te koppelen: ze staan op de pagina van de luchtreiniger, bij de configuratie-entiteiten. **Op de 300X (EU) zijn alle zes vanuit Home Assistant geprobeerd**, Adaptieve start met de schakelaar die bij het koppelen is aangemaakt; **Volgens schema** van de stille periode is niet geprobeerd.

| Functie | Wat u kunt kiezen |
| --- | --- |
| **Automatisch profiel** | Dagelijks comfort, Gerichte zuivering, Geavanceerde verzorging |
| **Adaptieve start** | aan / uit |
| **Dynamisch handmatig** | aan / uit |
| **Dynamische slaap** | aan / uit |
| **Lichtring** (niet op `LAP-C342S-WUSR`) | Helder, Gedimd |
| **Stille periode** | Uit, Volgt het omgevingslicht, Volgens schema |

- **De begin- en eindtijd van de stille periode stelt u in de VeSync-app in.** Home Assistant toont ze niet en stuurt ze ongewijzigd terug. Meldt de luchtreiniger geen geldige tijden, dan wordt **Volgens schema** geweigerd en vraagt een melding u ze in de app in te stellen. Ook **Uit** kan worden geweigerd, als in de app een stille periode volgens schema zonder geldige tijden is ingesteld.
- Het profiel en de drie schakelaars horen bij elkaar. Vóór een wijziging leest de integratie de luchtreiniger opnieuw en stuurt ze de andere waarden ongewijzigd terug. Ontbreekt er een, dan wordt er niets verstuurd en zegt een melding dat.
- Wacht na een wijziging in de app een paar minuten voordat u een van deze functies in Home Assistant wijzigt: de cloud kan nog de oude waarden tonen.
- **Het automatische profiel kan alleen worden gewijzigd als de luchtreiniger aan staat in de modus Automatisch.** In de andere modi en als hij uit staat, is het niet beschikbaar: een automatisering moet eerst Automatisch kiezen.
- **“Dynamisch handmatig” kan alleen worden gewijzigd als de luchtreiniger aan staat in de modus Handmatig (niet in Turbo), en “Dynamische slaap” alleen als de luchtreiniger aan staat in de modus Slaap.** Anders zijn ze niet beschikbaar: een automatisering moet eerst de modus kiezen. De instelling zelf blijft zoals die was.
- **In de modus Slaap kunt u de lichtring, het display en het dempen van het geluid op de Eleva niet wijzigen**, net als in de VeSync-app: de drie bedieningen zijn niet beschikbaar tot u een andere modus kiest.
- Had u een van deze functies al gekoppeld, dan blijft uw entiteit met naam en geschiedenis bestaan en wordt de nieuwe niet toegevoegd.

## Metingen

De PM-sensoren meten in µg/m³. **Luchtkwaliteitsindex van het apparaat** (Eleva) is het getal dat de luchtreiniger geeft. **Luchtkwaliteitsniveau** is zijn oordeel: op de Eleva in woorden (Optimaal, Redelijk, Slecht, Zeer slecht), op de andere modellen als getal van 1 (best) tot 4 (slechtst). Een ontbrekende of onmogelijke waarde wordt als onbekend getoond, nooit als een verzonnen getal. De filtersensoren geven het resterende percentage: **Levensduur HEPA-filter** en **Levensduur koolstoffilter** op de Eleva, **Levensduur filter** op de andere modellen. Een model heeft alleen sensoren voor de waarden die het meldt.

Bij elke PM-waarde hoort ook een sensor in woorden: **PM 1.0 · Kwaliteit**, **PM 2.5 · Kwaliteit** en **PM 10 · Kwaliteit**. Ze volgen de grenzen hieronder, die voor deze integratie zijn gekozen en geen officiële luchtkwaliteitsindex zijn.

| PM | Uitstekend | Redelijk | Slecht | Zeer slecht |
| --- | --- | --- | --- | --- |
| PM 1.0 | 0–4 | 5–42 | 43–76 | ≥77 |
| PM 2.5 | 0–5 | 6–50 | 51–90 | ≥91 |
| PM 10 | 0–15 | 16–120 | 121–195 | ≥196 |

## Voorfilter, licht en firmware

Deze sensoren verschijnen alleen als de luchtreiniger of VeSync de waarde meldt. **Resterende filterdagen**, **Omgevingslicht** en **Firmware** zijn geprobeerd op de Eleva 300X (EU). De app toont **Levensduur voorfilter** niet, dus vergelijken was niet mogelijk.

- **Levensduur voorfilter** (Eleva): het percentage dat volgens de berekening van VeSync over is voordat het voorfilter aandacht nodig heeft.
- **Resterende filterdagen** (Eleva): de gebruiksdagen die er volgens de schatting van VeSync nog over zijn. Het getal daalt door gebruik, niet elke dag met één.
- **Omgevingslicht** (Eleva, EverestAir en Vital): “Licht gedetecteerd” als de luchtreiniger licht in de kamer ziet, “Geen licht” als de kamer donker is. Als **Lichtdetectie** uit staat, is de waarde onbekend, omdat de luchtreiniger die niet meer bijwerkt. Het kan enkele minuten duren voordat u een verandering ziet, en licht dat maar een paar minuten brandt, wordt mogelijk niet opgemerkt. Op de EverestAir waarop dit is geprobeerd, gaf deze sensor altijd “Licht gedetecteerd” aan, ook in het donker: vertrouw er bij dat model niet op.
- **Firmware**: laat u weten wanneer VeSync nieuwere firmware voor de luchtreiniger aanbiedt. Heeft de luchtreiniger twee soorten firmware, dan staat de versie van de tweede tussen haakjes, net als in de app. Er wordt niets geïnstalleerd: werk de luchtreiniger bij in de VeSync-app. Daarna kan de melding nog maximaal een dag blijven staan.
