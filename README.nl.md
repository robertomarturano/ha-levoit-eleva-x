# Levoit Eleva X

Home Assistant-integratie voor luchtreinigers van Levoit, die via de VeSync-cloud worden bediend.

🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md) · 🇵🇹 [Português](README.pt.md)

> Geprobeerd op echte luchtreinigers: **Eleva 300X** `LAP-C341S-WEU` en **EverestAir** `LAP-EL551S-AEUR`. Zie voor alle andere modellen [Ondersteunde luchtreinigers](docs/guides/compatibility.nl.md). Home Assistant 2026.7.0 of nieuwer.

## Wat u krijgt

- **Ventilator**: aan en uit, de standen en de modi van uw model.
- **Metingen**: PM 1.0, PM 2.5, PM 10, luchtkwaliteit en levensduur van de filters.
- **Instellingen**: display, schermvergrendeling, lichtdetectie, geluid dempen, hoek van de luchtuitlaat en de extra functies van de Eleva.
- **Timer** van de luchtreiniger zelf: die werkt ook als Home Assistant uit staat.
- **Functies koppelen**: voegt een functie van de app toe die de integratie nog niet kent.

Wat u ziet, hangt af van de functies van uw model: ze staan in de [tabel met modellen](docs/guides/compatibility.nl.md).

## Wat u ermee kunt doen

- De luchtreiniger sneller laten draaien als de lucht slecht is, en ’s nachts stil.
- Hem na een bepaalde tijd uitschakelen, ook als Home Assistant uit staat.
- PM-waarden en luchtkwaliteit in de tijd volgen en kamers vergelijken.
- Een melding krijgen voordat een filter op is.
- Eén dashboard en één spraakassistent gebruiken voor de luchtreiniger en de rest van het huis.

Kant-en-klare automatiseringen staan bij [Voorbeelden van automatiseringen](docs/guides/automations.nl.md#voorbeelden-van-automatiseringen).

## Installeren en bijwerken

U hebt Home Assistant 2026.7.0 of nieuwer nodig, een internetverbinding en een luchtreiniger die al aan de VeSync-app is toegevoegd, met een account met e-mailadres en wachtwoord. Zoek voordat u begint de exacte code van uw luchtreiniger op in de [tabel met modellen](docs/guides/compatibility.nl.md#modellen-en-functies).

### 1. De integratie downloaden

[![Levoit Eleva X](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=robertomarturano&repository=ha-levoit-eleva-x&category=integration)

**Home Assistant 2026.11 of nieuwer, met de Marketplace:**

1. Druk op de knop hierboven en bevestig. Of open Instellingen → Marketplace → **Via link toevoegen** en vul `https://github.com/robertomarturano/ha-levoit-eleva-x` in. Home Assistant kan u vragen een GitHub-account te verbinden.
2. Open **Levoit Eleva X** en druk op **Installeren**. De eerste keer vraagt Home Assistant u een melding over de risico’s van communityprojecten te accepteren.
3. Herstart Home Assistant.

**Home Assistant 2026.7 tot en met 2026.10, met HACS al geïnstalleerd:**

Gebruik dezelfde knop, of voeg `https://github.com/robertomarturano/ha-levoit-eleva-x` in HACS toe als aangepaste repository van het type integratie. Download daarna **Levoit Eleva X** en herstart Home Assistant.

**Handmatig, zonder Marketplace of HACS:**

1. Download `levoit_eleva_x-X.Y.Z-install.zip` van de [nieuwste versie](https://github.com/robertomarturano/ha-levoit-eleva-x/releases/latest).
2. Maak een kopie van de map `/config/custom_components/levoit_eleva_x`, als die er al is.
3. Pak de ZIP zo uit dat `/config/custom_components/levoit_eleva_x/manifest.json` bestaat.
4. Herstart Home Assistant en vernieuw daarna de browserpagina (Ctrl+F5).

### 2. Het VeSync-account verbinden

Open Instellingen → Apparaten en diensten → **Integratie toevoegen**, kies **Levoit Eleva X** en vul deze drie waarden in:

- **E-mailadres**: het adres van uw VeSync-account.
- **Wachtwoord**: het wachtwoord van hetzelfde account.
- **Land**: het land dat in het VeSync-account is gekozen. Het land dat in Home Assistant is ingesteld, wordt voorgesteld. Dit bepaalt welke VeSync-server wordt gebruikt.

Uw luchtreinigers verschijnen met hun entiteiten. Welke u ziet en wat ze doen, staat in [Bediening](docs/guides/controls.nl.md). Is iets niet beschikbaar, zie dan [Problemen](docs/guides/problems.nl.md).

Toont het formulier een fout:

- **“Aanmelden mislukt”**: controleer het e-mailadres en het wachtwoord door u in de VeSync-app aan te melden. Verificatie in twee stappen wordt niet ondersteund: is die in uw VeSync-account ingeschakeld, schakel die dan uit.
- **“Kan geen verbinding maken met VeSync of de verzoeklimiet van de cloud is bereikt”**: misschien klopt het wachtwoord gewoon. Wacht enkele minuten en probeer het opnieuw.
- **“Geen ondersteunde Levoit-luchtreiniger gevonden”**: controleer het land, en of de luchtreiniger in dit account en in de [tabel](docs/guides/compatibility.nl.md#modellen-en-functies) staat.

Home Assistant kan de luchtreiniger ook zelf vinden, als die op hetzelfde netwerk komt met een naam die met `levoit-` begint. De integratie verschijnt dan bij de gevonden integraties; de drie waarden vult u toch in. Dit is nog niet geprobeerd.

### Bijwerken

- **Met de Marketplace of HACS:** de update verschijnt in Instellingen. Installeer die en herstart Home Assistant.
- **Handmatig:** herhaal de stappen met het nieuwe ZIP-bestand. Lees in beide gevallen eerst de [lijst met wijzigingen](CHANGELOG.md).

**Waarom een GitHub-account:** deze integratie wordt via haar adres toegevoegd, dus vraagt Home Assistant aan GitHub of er een nieuwe versie is. U verbindt uw eigen gratis account maar één keer, en Home Assistant leest alleen openbare informatie. Als u de verbinding verbreekt, blijft de integratie werken, maar krijgt u geen updatemeldingen meer. Met het ZIP-bestand is geen account nodig: de integratie zoekt zelf één keer per dag naar een nieuwe versie ([hoe](docs/guides/settings.nl.md#nieuwe-versies-van-de-integratie)).

Behoud bij het bijwerken de bestaande vermelding: namen, entiteits-ID’s en instellingen blijven. Een nieuwe luchtreiniger die u aan de VeSync-app toevoegt, verschijnt vanzelf in Home Assistant, meestal binnen een minuut.

### Terug naar een eerdere versie

- **Met de Marketplace:** open **Levoit Eleva X**, kies **Installeer een andere versie** in het menu en herstart Home Assistant.
- **Handmatig:** zet de bewaarde map terug en herstart Home Assistant.

### Verwijderen

1. Verwijder de vermelding **Levoit Eleva X** in Instellingen → Apparaten en diensten.
2. Druk in de Marketplace op **Verwijderen**, haal de integratie uit HACS of verwijder de map `/config/custom_components/levoit_eleva_x`.
3. Herstart Home Assistant. De luchtreiniger blijft in uw VeSync-account.

## Bekende beperkingen

- De integratie werkt alleen via internet: als de VeSync-cloud of uw verbinding uitvalt, is er geen bediening. Lokale bediening bestaat niet.
- VeSync publiceert hiervoor geen officiële interface. Een wijziging aan hun kant kan de integratie stilleggen.
- Een wijziging kan pas na enkele minuten zichtbaar zijn ([waarom](docs/guides/settings.nl.md#updates-en-bevestigingstermijn)).
- VeSync beperkt de verzoeken van elk account; de app en de integratie delen die limiet.
- Alleen luchtreinigers worden ondersteund. Luchtbevochtigers, ventilatoren, stekkers en andere VeSync-producten worden genegeerd; mogelijk ondersteunt de officiële VeSync-integratie ze. Als u beide integraties met hetzelfde account gebruikt, verschijnt elke luchtreiniger twee keer en tellen de verzoeken van beide mee voor dezelfde limiet. Als u in Home Assistant een apparaat van een van de twee integraties uitschakelt, doet die integratie niet minder verzoeken.
- De tijden van de stille periode en de automatische reiniging van de Vital Pet-modellen zitten alleen in de app.

## Documentatie

Alle pagina’s staan in de [inhoudsopgave](docs/README.nl.md): bediening, timer, instellingen, Alexa, automatiseringen, functies koppelen, problemen en verwijderen.

## Licentie

Gratis gebruik voor niet-commerciële doeleinden, ook om aan te passen en te delen, volgens de [PolyForm Noncommercial License 1.0.0](LICENSE). Voor commercieel gebruik is schriftelijke toestemming van de auteur, Roberto Marturano, nodig. Het lettertype van de vlaggen in `frontend/assets` heeft een eigen licentie, de OFL.

## Met dank aan

De auteurs van [pyvesync](https://github.com/webdjoe/pyvesync) (MIT-licentie), de bibliotheek waarmee deze integratie met VeSync communiceert. Het is een apart project: problemen met deze integratie meldt u hier, niet daar.

Onafhankelijk project, niet gemaakt of ondersteund door Levoit of VeSync: zie de [disclaimer](DISCLAIMER.md).
