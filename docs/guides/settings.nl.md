# Instellingen

🇬🇧 [English](settings.md) · 🇮🇹 [Italiano](settings.it.md) · 🇪🇸 [Español](settings.es.md) · 🇫🇷 [Français](settings.fr.md) · 🇩🇪 [Deutsch](settings.de.md) · 🇵🇹 [Português](settings.pt.md)

Open Instellingen → Apparaten en diensten → Levoit Eleva X → Configureer. Elke pagina heeft de knop **Hoofdmenu**: die gaat terug zonder die pagina op te slaan.

Er zijn zeven pagina’s:

- **Cloudregistratie**: opnieuw aanmelden bij VeSync ([VeSync-account](#vesync-account)).
- **Cloudbevestiging**: hoe lang Home Assistant op de cloud wacht.
- **Standnummers voor Alexa**: 1, 2, 3 zeggen in plaats van een percentage.
- **Taal**: de taal van namen, modi en meldingen ([zo werkt het](automations.nl.md)).
- **Nieuwe versies**: een melding als er een is ([hoe](#nieuwe-versies-van-de-integratie)).
- **Ondersteuning en discovery**: vastleggen wat er gebeurt, om een probleem te vinden.
- **Functie koppelen (begeleid)**: een functie van de app toevoegen ([zo doet u dat](support.nl.md#functies-koppelen)).

## Updates en bevestigingstermijn

Open Configureer → **Cloudbevestiging**. Er is één waarde om te kiezen, de bevestigingstermijn:

- **Elke 120 seconden** wordt de volledige status van elke luchtreiniger gelezen. Deze tijd is door de integratie vastgelegd en kan niet worden gewijzigd.
- Op de **Eleva** worden aan/uit, modus, stand, PM en luchtkwaliteitsindex ook elke 30 seconden gelezen. Een wijziging in de app ziet u binnen ongeveer 30 seconden. De andere instellingen en de filters worden binnen ongeveer 120 seconden bijgewerkt, plus de vertraging van de cloud.
- **Eén keer per dag** vraagt de integratie aan VeSync of er nieuwere firmware is, met één verzoek voor alle luchtreinigers. Het eerste wordt vijf minuten na het starten verstuurd.
- **Bevestigingstermijn voor opdrachten (seconden, 150–600)**: standaard 240. Hoe lang Home Assistant blijft tonen wat u hebt gevraagd, zolang de cloud nog achterloopt. Loopt de termijn eerder af, dan ziet u weer de waarde van de cloud. Een melding noemt de betrokken bedieningen en verdwijnt vanzelf als de wijziging later alsnog verschijnt. Als u een bediening wijzigt en terugzet voordat de cloud de eerste wijziging heeft getoond, wacht dan tot de termijn voorbij is: tot dan toont Home Assistant een wijziging uit de app mogelijk niet, en op de Eleva kan **Display inschakelen** nog een tijdje niet beschikbaar zijn nadat u lichtdetectie hebt uitgezet.

**Houd de termijn langer dan de vertraging van uw cloud.** Op de EverestAir had de cloud tot 185 seconden nodig om een wijziging te tonen. Met een termijn van 150 seconden kan de oude modus een tijdje op het scherm terugkomen, hoewel de luchtreiniger al is omgeschakeld. Laat 240 staan of kies een hogere waarde.

Heeft de cloud een korte storing, dan blijven de laatste waarden hoogstens 90 seconden staan. Daarna zijn de entiteiten niet beschikbaar tot de volgende geslaagde uitlezing. Meldt VeSync te veel verzoeken, dan zijn ze meteen niet beschikbaar: de integratie wacht 1 minuut, daarna steeds langer, tot maximaal 15 minuten, en probeert het vanzelf opnieuw.

## Nieuwe versies van de integratie

Open Configureer → **Nieuwe versies**. **Automatisch op updates controleren** staat standaard aan. Eén keer per dag vraagt Home Assistant aan GitHub of er een nieuwe versie is, en de entiteit **Update van Levoit Eleva X** laat het zien: die verschijnt ook in Instellingen → Systeem → Updates, bij de updates die daar niet kunnen worden geïnstalleerd. Er wordt niets gedownload: volg voor het bijwerken de stappen in de [README](../../README.nl.md#bijwerken).

Dit is bedoeld voor wie de bestanden handmatig heeft gekopieerd. Gebruikt u de Marketplace of HACS, dan geven die al een melding en bestaat deze entiteit niet. De eerste controle komt vijf minuten na de start. Als GitHub niet antwoordt, gebeurt er niets en probeert Home Assistant het de volgende dag opnieuw.

## Verlopen aanmelding

Af en toe laat VeSync de aanmelding verlopen. De integratie meldt zich vanzelf opnieuw aan. Gebeurt dat net terwijl u de timer, het dempen van het geluid, de hoek van de luchtuitlaat, ECO, een extra functie van de Eleva, een gekoppelde functie of een bediening van een Vital Pet gebruikt, dan wordt de opdracht niet herhaald en toont Home Assistant: “De aanmelding bij VeSync was verlopen en de opdracht is niet uitgevoerd. Probeer het opnieuw.” Geef de opdracht opnieuw. U hoeft uw wachtwoord niet in te vullen. Home Assistant vraagt u alleen opnieuw aan te melden als VeSync de nieuwe aanmelding weigert.

## VeSync-account

In de VeSync-app verschijnt de integratie als een apparaat met de naam `HA-` gevolgd door de naam van de Home Assistant-beheerder. Wilt u de integratie opnieuw aanmelden, druk dan op de knop **Opnieuw aanmelden bij de cloud**, of open Configureer → **Cloudregistratie**, vink **Nu opnieuw in de cloud registreren** aan en verzend het formulier. De knop hoort bij het account: u vindt hem bij de entiteiten van de integratie, niet op de pagina van de luchtreiniger. Oude vermeldingen verdwijnen door een nieuwe aanmelding niet uit de lijst van VeSync. Uw wachtwoord blijft in de configuratievermelding van Home Assistant.

**E-mailadres, wachtwoord of land gewijzigd?** Open in Instellingen → Apparaten en diensten → Levoit Eleva X het menu met drie puntjes van de vermelding (die heet **VeSync Cloud**) en kies **Herconfigureer**. Het moet hetzelfde VeSync-account zijn. Entiteiten, namen, geschiedenis en instellingen blijven. Voeg voor een ander account een nieuwe vermelding toe.
