![NIBE](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/custom_components/nibe/brand/logo.png)

# NIBE für Home Assistant · v1.0.2

## Deutsch

[English](#english) · [Installation](#installation-und-update) · [Raumthermostat](#raumthermostat) · [Kompatibilität](COMPATIBILITY.md) · [Änderungen](CHANGELOG.md)

**Entwicklungsstand im Hauptzweig** · [Energie-Dashboard einrichten](#energie-dashboard)

**Optionale Anlagenübersicht** · Das [NIBE Dashboard](https://github.com/marcschmidt737-jpg/nibe-Dashboard#in-home-assistant-einrichten) zeigt F2050, VVM S320, Heizkreis und ERS10-400 mit animierten Gerätegrafiken, Verläufen und frei zuweisbaren Entitäten. Die separate Karte lässt sich über den [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=nibe-Dashboard&category=plugin) oder HACS als benutzerdefiniertes Dashboard hinzufügen. Schreibaktionen sind anfangs deaktiviert.

Diese unabhängige Integration basiert auf den ausgelesenen Modbus-Registern der NIBE-Geräte in der [Kompatibilitätsliste](COMPATIBILITY.md). Über eine lokale Modbus-TCP-Verbindung zur VVM S320 erhältst du detaillierte Messwerte. Home Assistant ordnet sie den drei physischen Geräten zu.

**Die NIBE-Anlage regelt weiterhin selbstständig.** Die Schreibzugriffe dienen vor allem dem Bedienkomfort, etwa für mehr Brauchwasser, die Wunschraumtemperatur oder die Lüftungsstufe. Sie sind nicht invasiv. Home Assistant ändert ausgewählte Einstellungen am Regler, ohne die grundlegende Regelung zu ersetzen oder den Verdichter direkt zu schalten. Manche Einstellungen bleiben gespeichert und beeinflussen Komfort und Energieverbrauch. Prüfe deshalb vor dem Update deine Automationen.

Die Referenzanlage nutzt **Home Assistant Core 2026.12.4** mit der integrierten Modbus-Anbindung. Als Mindestversion ist 2026.9.0 hinterlegt. Die F2050-6 ist im Betrieb getestet. Bei der F2050-10 wurde bislang nur die Modellerkennung simuliert.

| Gerät | Messwerte und Funktionen |
| --- | --- |
| NIBE VVM S320 | Raumthermostat mit BT50, Brauchwasserspeicher mit BT7, Heizkurve, Vorlauf-Sollwert, Frostschutz, Wassertemperaturen, Volumenstrom BF1, Pumpendrehzahl GP1, Gradminuten, Zusatzheizung und elektrische Leistung der Inneneinheit |
| NIBE F2050, getestet mit der F2050-6 | Verdichterstatus, mittlere Laufzeit pro Start heute und insgesamt, Kältekreis, Abtauung, aktueller und langfristiger COP sowie stündliche und kumulierte Energiemengen |
| NIBE ERS10-400 | Lüftungsanlage mit fünf Profilen, Zulufttemperatur, einstellbare Bypasstemperatur, Lüfterleistung, berechnete Wärmerückgewinnung und abgesicherter Filterreset |

## Lizenz und Rückmeldungen

Der Projektcode und die eigene Dokumentation stehen unter der [MIT-Lizenz](LICENSE). Du darfst sie auch kommerziell nutzen, ändern und weitergeben. Behalte den Urheberrechts- und Lizenzhinweis in Kopien und wesentlichen Auszügen bei. Für Herstellerdaten, Logos, Marken und fremde Komponenten gelten die jeweiligen Rechte. Der Projektinhaber betreut das Repository allein. [Fehlerberichte](https://github.com/marcschmidt737-jpg/Nibe/issues), Funktionswünsche und Pull Requests aus Forks sind willkommen. Siehe [Mitwirkung](CONTRIBUTING.md) und [bekannte Einschränkungen](KNOWN_ISSUES.md).

## Installation und Update

[![NIBE im Home Assistant Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration)

### Marketplace ab Home Assistant 2026.11

1. Aktiviere Modbus TCP am NIBE-Regler. Notiere die Adresse, den TCP-Port (meist 502) und die Unit-ID (meist 1).
2. Öffne den Marketplace über die Schaltfläche oben oder gehe zu **Einstellungen → Marketplace → Über Link hinzufügen**. Verbinde GitHub, falls du dazu aufgefordert wirst. Gib bei **GitHub-Link** die Adresse `https://github.com/marcschmidt737-jpg/Nibe` ein. Wähle **Hinzufügen** und gegebenenfalls den Typ **Integration**.
3. Öffne NIBE und wähle **Installieren** oder **Aktualisieren**. Prüfe die angebotene Versionsnummer. Vorabversionen kannst du deaktiviert lassen. [Marketplace-Anleitung](https://www.home-assistant.io/integrations/marketplace/)
4. Starte Home Assistant neu. Öffne bei einer Erstinstallation **Einstellungen → Geräte & Dienste → Integration hinzufügen → NIBE** und gib die Verbindungsdaten ein.
5. Behalte beim Update den vorhandenen Eintrag. Prüfe anschließend die Version auf der NIBE-Seite. Eigene Namen und bestehende Entitäts-IDs können ältere Bezeichnungen enthalten.

### Weitere Installationswege

- **HACS auf älteren unterstützten Versionen.** Öffne HACS → ⋮ → **Benutzerdefinierte Repositories**, trage `https://github.com/marcschmidt737-jpg/Nibe` ein und wähle **Integration → Hinzufügen**. Lade NIBE herunter und starte Home Assistant neu. [HACS-Anleitung](https://www.hacs.xyz/docs/faq/custom_repositories/)
- **Manuelle Installation.** Kopiere den vollständigen Ordner `custom_components/nibe` aus dem gewünschten Release nach `/config/custom_components/nibe`. Starte Home Assistant neu und füge NIBE unter Geräte & Dienste hinzu.

### Hinweise zum Update

- **Von RC5.** Der vorhandene Eintrag bleibt erhalten. Entitäts-IDs, Laufzeitkorrekturen und die Bedienung sind unverändert. Alle [Symbole](#symbole-und-dashboard-farben) sind im Betrieb bestätigt.
- **Von früheren Kandidaten.** Aktualisiere die verwendeten optionalen Kartendateien in `/config/www/`. Die [Brauchwasserkorrektur](#verdichterlaufzeit-korrigieren) beginnt bei null. Auto → Heizen übernimmt BT50, Heizen → Auto setzt den Sollwert auf 20 °C zurück. „Raumtemperatur Soll“ dient nur zur Eingabe. Nutze beim aktuellen COP im Stillstand das Attribut `status_text`.

- **Vor RC1.** Ersetze den H210-Diagnosesensor durch das Eingabefeld für den Raumeinflussfaktor unter **Konfiguration**. Der nicht verfügbare GP6-Sensor entfällt. Gerätenamen und Kennungen bleiben erhalten. Alle Geräte nennen Nibe Energy Systems als Hersteller. VVM und ERS zeigen zusätzlich den Gerätetyp.
- **Vor 0.9.2.** Der Gerätename bleibt **NIBE F2050**. I1453 ergänzt das Modell um die Größe 6 oder 10, I1452 mit Code 21 um den Typ Luft-Wasser-Wärmepumpe. Entferne Verweise auf den früheren Diagnosesensor I1452. Prüfe Automationen für ganze Brauchwassertemperaturen und die Ja/Nein-Anzeige von H202.
- **Vor 0.9.1.** Ersetze den ERS-Bypasssensor durch das Eingabefeld H1044. Prüfe Vorlagen für Alarme, Abtauung und aktuellen COP. Die Rohcodes von Alarmen und Abtauung stehen in `raw_value`.
- Aktualisiere Verweise auf beide NAT-Felder. Sie sind jetzt einstellbar. Die PV-Schalter und der Taster für mehr Brauchwasser ersetzen die drei früheren Diagnoseanzeigen. Status und Restdauer bleiben als Sensoren erhalten.

Bei der Einrichtung liest die Integration Input-Register 1. Danach fragt sie die Anlage alle 30 Sekunden ab. Fällt ein Registerblock aus, bleiben die übrigen verfügbar. Bei 32-Bit-Werten kommt standardmäßig das niederwertige Wort zuerst (**little**). Vergleiche die Anzeige vor einer Umstellung mit dem Regler. Die Diagnoseoption blendet zusätzliche Rohwerte ein. Die Registerattribute enthalten Adresse, Rohwörter, Skalierung und Prüfhinweise.

## Raumthermostat

Das Thermostat steuert den **Raumeinfluss für Heizkreis 1**. In beiden Modi berechnet die VVM selbstständig die Vorlauftemperatur und entscheidet, wann die Wärmepumpe läuft. Die Auswahl „Heizen“ in Home Assistant lässt die Betriebsart der Gesamtanlage unverändert.

| Modus | So regelt die VVM |
| --- | --- |
| **Auto** | Der Raumeinfluss ist aus (H202 = 0). Die Anlage heizt witterungsgeführt nach der eingestellten Heizkurve einschließlich ihrer Parallelverschiebung. Home Assistant greift im laufenden Betrieb nicht ein. BT50 zeigt weiterhin die Raumtemperatur an. |
| **Heizen** | Der Raumeinfluss ist aktiv (H202 = 1). Unter „Raumtemperatur Soll“ (H206) gibst du deine Wunschtemperatur ein. Die VVM vergleicht sie mit BT50 (I26) und korrigiert den Vorlauf-Sollwert der Heizkurve. „Raumeinfluss Faktor“ (H210) bestimmt die Stärke der Korrektur. |

Bei 22 °C Wunschtemperatur und 21 °C an BT50 liegt die gemessene Temperatur 1 °C unter dem Sollwert. Der Regler gewichtet diese Abweichung mit dem Einflussfaktor. Ist der Raum zu kühl, erhöht er die Heizanforderung, ist er zu warm, senkt er sie. Bei Faktor 0 entfällt diese Korrektur. Den Faktor kannst du in beiden Modi von 0,0 bis 6,0 in 0,1-Schritten einstellen. Die Einstellung **Heizkurve Offset** (H30) verschiebt die Heizkurve unabhängig davon. [NIBE-Raumfühlereinstellungen](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=40) · [Registerliste](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=42)

**Auto → Heizen.** Die Integration liest BT50 neu ein. Liegt die Temperatur zwischen 16 und 25 °C, aktiviert sie den Raumeinfluss und übernimmt die gemessene Temperatur als ersten Sollwert. Danach kannst du ihn in 0,1-°C-Schritten anpassen. Fehlende oder außerhalb des Bereichs liegende Werte verhindern den Wechsel. Erneutes Auswählen von „Heizen“ behält deinen Sollwert bei.

**Heizen → Auto.** Beim Umschalten über Home Assistant setzt die Integration zuerst den Sollwert auf **20 °C**, prüft die Übernahme und schaltet dann den Raumeinfluss aus. Fehlt die Bestätigung, bricht der Wechsel ab. Ein Neustart oder das erneute Auswählen von „Auto“ löst keine weitere Rückstellung aus. Prüfe bei einem unvollständigen Wechsel beide Einstellungen am Regler.

**Sollwert und Rückmeldung.** Das Eingabefeld H206 bleibt leer. Es kann bei möglicher Eingabe „Unbekannt“ und in Auto „Nicht verfügbar“ anzeigen. Das Thermostat zeigt beim Heizen den zuletzt in der laufenden Sitzung bestätigten Sollwert. H206 wird nur nach einem Befehl gelesen. Änderungen direkt am Gerät erscheinen daher nicht automatisch. Der Sensor „Raumeinfluss aktiv“ zeigt `nein` (0) oder `ja` (1).

**Optionales leeres Eingabefeld.** Die Karte leert das Feld nach dem Absenden und deaktiviert es in Auto. Kopiere [nibe-room-target.js](docs/nibe-room-target.js) nach `/config/www/`, [registriere das Modul](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/) als `/local/nibe-room-target.js` und setze deine H206-Entitäts-ID in die manuelle Karte ein.

```yaml
type: custom:nibe-room-target
entity: number.nibe_vvm_s320_raumtemperatur_soll
```

**Aus ist nicht verfügbar.** Das Thermostat ändert weder die Anlagenbetriebsart noch die Freigaben für Heizung, Kühlung oder Zusatzheizung. H181, H237 und H2743 sind ausschließlich lesbare Attribute. [NIBE-Betriebsarten](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=12)

## Bedienung der Geräte

Die Bedienelemente der VVM und ERS sind auch nach einem Update von einer Version mit abgeschalteten Schreibzugriffen aktiv. Die Diagnoseoption betrifft nur zusätzliche Lesewerte. Einrichtung, zyklische Abfragen, Änderungen der Integrationsoptionen und Neustarts senden keine Stellbefehle. Die F2050 wird ausschließlich ausgelesen.

| Gerät | Einstellung | Zulässige Werte |
| --- | --- | --- |
| VVM S320 | Heizkurve und Offset | 0–15 und −10 bis +10 in ganzen Schritten |
| VVM S320 | Norm-Außentemperatur (H140) und Temperaturdifferenz bei NAT (H141) | −40,0 bis +20,0 °C und 1,0 bis 25,0 °C, jeweils in 0,1-°C-Schritten |
| VVM S320 | Raumeinfluss Faktor (H210) | 0,0–6,0 in 0,1-Schritten mit Rücklesen |
| VVM S320 | Raumthermostat | Auto oder Heizen. Im Heizbetrieb 16,0–25,0 °C in 0,1-°C-Schritten. Heizen → Auto setzt den Sollwert auf 20 °C zurück. |
| VVM S320 | Start- und Stopptemperaturen für Brauchwasser | Sechs Felder, 5–70 °C in ganzen Grad. Die zulässigen Grenzen hängen von den übrigen Stufen ab. |
| VVM S320 | Warmwasserkomfort | Niedrig (0), Mittel (1), Hoch (2), Smart Control (4) |
| VVM S320 | Mehr Brauchwasser | Ein Tastendruck sendet einmal den Wert 1. Der Regler beendet die Funktion. Der Sensor zeigt die Restdauer in Minuten an, bei 0 oder leerem Wert „Inaktiv“. |
| VVM S320 | PV für Heizung und PV für Brauchwasser | Zwei unabhängige Schalter. Beide benötigen eine konfigurierte PV-Quelle am Hauptgerät. |
| ERS10-400 | Bypasstemperatur (H1044) | 2–10 °C in ganzen Grad unter Konfiguration |
| ERS10-400 | Lüftungsstufe | Normal oder Stufe 1–4. Der Regler kann zeitgesteuert zurückschalten. |
| ERS10-400 | Sollwerte für Zu- und Abluft, Filterintervall | Normal 1–100 %, Stufen 1–4 jeweils 0–100 %, Intervall 1–24 Monate |
| ERS10-400 | Filtermeldung zurücksetzen | Manuell, wenn 222 der einzige gemeldete Alarm in beiden Alarmregistern ist |

**Voraussetzung für die PV-Schalter.** „PV für Heizung aktiv“ (H1069) und „PV für Brauchwasser aktiv“ (H1070) sind nur steuerbar, wenn am Regler des Hauptgeräts eine PV-Quelle eingerichtet ist. Die Schalter können auch ohne diese Konfiguration sichtbar sein. Sie legen fest, wo NIBE PV-Energie berücksichtigen darf. Sie zeigen keinen aktuellen Überschuss an.

Die Integration prüft die Einstellwerte und liest sie nach dem Schreiben zur Bestätigung zurück. Prüfe bei einem Fehler zuerst den Zustand am Regler, bevor du den Befehl wiederholst.

**Filteralarm zurücksetzen.** H22 ist ein allgemeiner Alarmreset. Prüfe nach dem Filterwechsel zuerst am Gerät, ob weitere Meldungen anstehen. Vor jedem Teil des Impulses 0 → 1 liest die Integration I1975 und I1976 erneut. Fehlende Daten, eine fehlende Filtermeldung oder ein anderer Alarm sperren den Reset. Weitere Meldungen können verdeckt sein. Prüfe das Ergebnis am Regler. Das Intervall H119 bleibt unverändert. [NIBE-Registerliste, S. 11](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11) · [Resetfolge in Home Assistant](https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/nibe_heatpump/button.py)

**Optionaler, ausgegrauter Filtertaster.** Bei zwei gültigen Nullen bleibt der Taster verfügbar und zeigt eine durchgestrichene Alarmleuchte. Ein Tastendruck bleibt wirkungslos. Fehlen Alarmdaten, ist er nicht verfügbar. Für einen ausgegrauten Taster ohne Warnsymbol kopiere [nibe-filter-reset.js](docs/nibe-filter-reset.js) nach `/config/www/`. Registriere `/local/nibe-filter-reset.js` als JavaScript-Modul und ergänze die manuelle Karte mit deiner Entitäts-ID. [Standardverhalten in Home Assistant](https://github.com/home-assistant/frontend/blob/dev/src/panels/lovelace/entity-rows/hui-button-entity-row.ts)

```yaml
type: custom:nibe-filter-reset
entity: button.nibe_ers10_400_alarm_filterwechsel_zurucksetzen
```

## Brauchwasser und Lüftung

**Brauchwasserspeicher.** Der [Boiler](https://contributors.home-assistant.io/core/entities/water-heater/) zeigt die Temperatur oben im Speicher (BT7). Er nutzt dieselben vier Komfortprofile wie die Auswahl H56. Die VVM regelt die Wassertemperatur. Der Boiler bietet keinen eigenen Ein-/Aus-Schalter oder direkten Sollwert.

**Temperaturgrenzen.** Die sechs Felder zeigen die Starttemperaturen H58–60 und Stopptemperaturen H62–64 für Hoch, Normal und Niedrig. Je Stufe gilt Start < Stopp, für beide Gruppen Niedrig < Normal < Hoch. Bei 42 °C Stopp Niedrig sind mindestens 44 °C Stopp Normal erforderlich. Bei 48 °C Stopp Hoch sind höchstens 47 °C Stopp Niedrig möglich. Die mittlere Stufe kann die Grenze weiter senken. Bestehende Zehntelgrade bleiben lesbar. Neue Eingaben erfolgen in ganzen Grad. Die Integration liest beide Gruppen neu, ändert nur den ausgewählten Wert und prüft das Ergebnis. H61 bleibt unberührt.

**Lüftungsanlage.** Die ERS10-400 ist im Betrieb geprüft. Die Klimaentität im Lüftermodus bietet Normal und Stufe 1–4. Die Profile für Zu- und Abluft verwenden gemeinsam mit der Auswahlliste H104. Normal (0) lässt die Lüftung weiterlaufen. Die Isttemperatur stammt von BT22 hinter dem Wärmetauscher. BT20 misst die Abluft für die Wärmerückgewinnung. Für die elektrische Leistung wurde kein eigenes Register gefunden. Ein externer Zigbee-Zähler zeigte an der Referenzanlage rund 37 W.

Die NAT-Werte sind Auslegungseinstellungen der Heizungsverteilung. Vergleiche sie vor einer Änderung mit Menü 7.1.6.2. [VVM S320, Installateurhandbuch, S. 55](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=55)

## Symbole und Dashboard-Farben

Für alle drei Geräte sind [Entitätssymbole](https://contributors.home-assistant.io/core/entities/entity-class/) hinterlegt. Eigene Symbole in Home Assistant haben Vorrang. Entferne die eigene Auswahl, wenn du das Standardsymbol sehen möchtest. In der Geräteansicht legt Home Assistant die Farben über das Theme und den Zustand fest.

Die optionale [NIBE-Karte](docs/nibe-icons.js) verwendet die folgenden Farben. Sie liest lokal vorhandene Zustände. Ein Klick öffnet die Entitätsdetails. Die Karte selbst sendet keine Steuerbefehle.

| Messwert | Darstellung auf der optionalen Karte |
| --- | --- |
| ERS-Temperaturen | BT20 und BT22 mit rotem, BT21 und BT23 mit blauem Thermometer |
| F2050-Temperaturen | BT12 rot, BT14 violett, BT15 blau, BP8 und BT16 hellblau. Die Farbe bezeichnet den Fühler und bleibt unabhängig vom Messwert. |
| VVM-Heizkreis | BT2 Vorlauf rot, BT3 Rücklauf blau. Ein Häkchen kennzeichnet den Sollwert. |
| Thermische Leistung, Produktion und Wärmerückgewinnung | Orange Wärmewellen |
| Elektrische Leistung und Verbrauch | Gelber Blitz mit Kontur |
| Lüftung | Türkiser Lüfter. Beide Lüfterleistungen tragen einen Pfeil nach unten, der Ventilationsmodus ein A. |
| Anlagenalarme und Filterwechsel | Grüne Kontur bei Entwarnung, rote Leuchte bei Alarm, Grau bei unbekannten oder fehlenden Daten. Nur Code 222 löst die Filtermeldung aus. |
| Abtauung und Detailanzeige | Schmelzende Schneeflocke, inaktiv blau, bei aktiver oder passiver Abtauung rot. Die Detailanzeige nennt die Art. |

### Farbkarte hinzufügen

1. Speichere [nibe-icons.js](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/docs/nibe-icons.js) als `/config/www/nibe-icons.js`. Die Installation der Integration kopiert die Dateien aus `docs` nicht automatisch.
2. Registriere `/local/nibe-icons.js` als JavaScript-Modul in den [Dashboard-Ressourcen](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/) und lade das Dashboard neu.
3. Füge eine manuelle Karte hinzu. Ersetze die Beispiel-ID durch eine vorhandene Entität des gewünschten Geräts. Wiederhole dies für jedes weitere Gerät. Die Zuordnung läuft über das Geräteverzeichnis und funktioniert auch mit eigenen Gerätenamen.

```yaml
type: custom:nibe-icons
device_entity: sensor.nibe_ers10_400_bt22_zulufttemperatur
```

Für eine kürzere Liste oder mehrere Geräte auf einer Karte verwende `entities`. Übernimm die tatsächlichen IDs aus deiner Installation. Sie können nach einem Update von den Beispielen abweichen.

```yaml
type: custom:nibe-icons
title: NIBE
entities:
  - sensor.nibe_vvm_s320_alarm
  - binary_sensor.nibe_ers10_400_alarm_filterwechsel
  - binary_sensor.nibe_f2050_abtauung
```

## Heizkurve im Dashboard

Stelle Heizkurve und Offset am VVM-Gerät unter **Konfiguration** ein. Die Grafik zeigt die Außentemperatur BT1 und den aktuellen Vorlauf-Sollwert I1017. Der gelbe Punkt markiert die Vorgabe des Reglers. Die türkise Linie enthält den Offset. Bei einem Offset ungleich null zeigt die gestrichelte Linie den Verlauf ohne Verschiebung. Ein Offset von +2 erhöht die Referenz vor Anwendung der Vorlaufgrenzen um 5 °C. [VVM S320, Installateurhandbuch, S. 32–33](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=32)

![Heizkurve mit simulierter Außentemperatur, Vorlauf-Sollwert und Offset +2](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/docs/heating-curve.png)

*Beispiel mit simulierten Werten. Die Integration erzeugt die aktuelle Grafik lokal.*

Wähle in einer [Bildentitätskarte](https://www.home-assistant.io/dashboards/picture-entity/) die Heizkurvengrafik der VVM. Passe die Beispiel-ID bei Bedarf an.

```yaml
type: picture-entity
entity: image.nibe_vvm_s320_heizkurve_grafik
show_entity_picture: true
show_name: false
show_state: false
```

**Grafik verstehen.** Die Anzeige wurde an der Referenzanlage auf Plausibilität geprüft. Für die Werkskurven 1–15 verwendet die Integration eine gekennzeichnete lineare Näherung nach dem Handbuchbeispiel für Kurve 9. Die vollständigen Werkstabellen liegen nicht vor. Bei Kurve 0 interpoliert sie zwischen den sieben eigenen Punkten H39–45. Beide Ansichten berücksichtigen die verfügbaren Vorlaufgrenzen H34 und H38. Raumeinfluss, Punktverschiebungen und Reglerlogik können den tatsächlichen Sollwert verändern. Die Grafik dient zur Anzeige und benötigt keine zusätzliche Dashboard-Erweiterung.

## Verdichterlaufzeit korrigieren

1. Öffne **Einstellungen → Geräte & Dienste → NIBE → Konfigurieren**. Wähle **Korrektur Verdichterbetriebszeit** für die gesamte Laufzeit oder direkt darunter **Korrektur Verdichterbetriebszeit Brauchwasser**. Über dem leeren Feld steht der gespeicherte Zuschlag.
2. Gib die **insgesamt fehlenden Stunden** als ganze Zahl ein und wähle **OK**. Kontrolliere den Betrag im Bestätigungsdialog.
3. **Ja** ersetzt den Zuschlag. **Abbrechen** verwirft den Entwurf. Das Eingabefeld ist danach wieder leer. Eine bestätigte 0 entfernt ausschließlich den ausgewählten Zuschlag.

Home Assistant speichert beide Zuschläge getrennt. Reglerzähler und historische Messwerte bleiben unverändert. Zweimaliges Speichern desselben Betrags zählt ihn nur einmal. Die Brauchwasserstunden sind bereits in der Gesamtlaufzeit enthalten. Addiere die beiden Zähler nicht.

| Korrigierter Sensor | Berechnung |
| --- | --- |
| Verdichter Laufzeit gesamt korrigiert | I1491 + Gesamtzuschlag |
| Verdichter Laufzeit gesamt Brauchwasser korrigiert | I1493 + Brauchwasserzuschlag |

Fehlt ein Zählerwert, ist der zugehörige korrigierte Sensor nicht verfügbar. Der Brauchwasserzuschlag beeinflusst keinen der beiden Mittelwerte.

- **Verdichter Laufzeit Ø** teilt die korrigierten Gesamtstunden durch alle Starts. Beide Mittelwerte zeigen auf Minuten gerundete Zeiten wie `1h 15min`. Das Attribut `average_minutes` liefert eine Zahl für Automationen.
- **Verdichter Laufzeit heute Ø** teilt den Zuwachs der gemessenen Stunden durch die neuen Starts seit dem ersten gültigen Messwert des lokalen Tages. Der Wert umfasst Heizung und Brauchwasser, ignoriert manuelle Zuschläge und bleibt über Neustarts erhalten. Ein Zählerrückgang oder ein Wechsel der Wortreihenfolge setzt den Bezugspunkt zurück. `tracking_since` zeigt den Beginn.
- Ohne gültige Starts oder bei null Starts ist kein Mittelwert verfügbar. Der Zähler liefert ganze Stunden. Zu Tagesbeginn kann die Anzeige bis zum nächsten Stundensprung `0h 00min` betragen.

Bei 1.000 erfassten Stunden, 200 Stunden Zuschlag und 2.400 Starts ergeben sich `0h 30min` pro Start. Korrigiere nur dauerhaft verlorene Stunden.

## Energie-Dashboard

Öffne **Einstellungen → Dashboards → Energie → Strom** und füge die Wärmepumpe als Einzelgerät hinzu. Die Zuordnung legst du dort fest. Beim Update von 1.0.0 bleiben die bisherigen Entitäten und Einheiten erhalten.

| Einzelgerät | Leistung (kW) | Energieverbrauch (kWh) |
| --- | --- | --- |
| Wärmepumpe gesamt · F2050 | Aktuelle elektrische Leistung (I2305) | Energy log - Gesamtverbrauch (I3823) |
| Inneneinheit · VVM S320, optional | Aktuelle elektrische Leistung Inneneinheit (I2408) | Beim Speichern den von Home Assistant vorgeschlagenen Integralsensor anlegen oder wiederverwenden. |

**Doppelzählung vermeiden.** Auf der Referenzanlage ist die Inneneinheit in der Gesamtleistung enthalten. Wähle für sie die Wärmepumpe als [übergeordnetes Gerät](https://www.home-assistant.io/docs/energy/individual-devices/#upstream-devices-and-hierarchies). Wenn du nur den Gesamtverbrauch auswerten möchtest, genügt die erste Zeile.

**Wärmeerzeugung separat anzeigen.** Die F2050 liefert „Aktuelle thermische Leistung“ (I1806, kW) und „Energy log - Gesamtproduktion“ (I3821, kWh). Beide messen Wärme. Eine Zuordnung als Solarerzeugung würde die Strombilanz verfälschen. Zeige beide Werte auf einer Entitätenkarte oder im [NIBE Dashboard](https://github.com/marcschmidt737-jpg/nibe-Dashboard) an.

**Ein Sensor fehlt in der Auswahl?** Prüfe zuerst das Feld. Alle drei Leistungswerte verwenden `power` und `measurement` in kW. Die beiden Zähler verwenden `energy` und `total_increasing` in kWh. Prüfe unter **Entwicklerwerkzeuge → Zustände** die Attribute und unter **Statistik** mögliche Fehler. [Home Assistant erklärt die Voraussetzungen und die Berechnung aus Leistung](https://www.home-assistant.io/docs/energy/faq/).

## Messwerte verstehen

- **Heizkreis.** Die Spreizung ist Vorlauf minus Rücklauf (BT2 − BT3) in °C. I1975 zeigt bei 0 keinen Alarm, bei 221 Niederdruckalarm und sonst die Alarmnummer. Der [GP6-Status I2128](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=34) war an der Referenzanlage nicht verfügbar und wird nicht abgefragt.
- **Außeneinheit.** [Typ und Größe an I1452/I1453](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=24) bestimmen die Modellangabe. Die thermische Werksleistung beträgt je nach Variante 6 oder 10 kW. Unbekannte Codes bleiben ohne Leistungsangabe. Die aktuelle thermische Leistung steht in I1806. Code 6 ist bestätigt, Code 10 wartet auf einen Feldtest.
- **Abtauung.** Alle drei Zustände sind bestätigt. 0 bedeutet inaktiv, 1 aktive und 2 passive Abtauung. Der Binärsensor ist bei 1 und 2 eingeschaltet. [NIBE-Registerliste, S. 10](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=10)
- **Verdichterlaufzeit.** I1491 zählt die Gesamtstunden und I1493 den Brauchwasseranteil. Beide haben einen eigenen [lokalen Zuschlag](#verdichterlaufzeit-korrigieren).
- **VVM-Anzeigen.** Gradminuten werden ganzzahlig gerundet, bei halben Werten von null weg. Der ungerundete Wert steht in `scaled_value`. I1976 zeigt bei 0 „nein“, sonst den Alarmcode ohne Modulbezug.
- **Energiezähler.** Die F2050 zeigt die vorhandenen kWh-Stände von I3821 (Produktion) und I3823 (Verbrauch). I1577 und I1575 erfassen Wärme für Heizung und Brauchwasser getrennt. [NIBE-Versionshistorie](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12)
- **COP aktuell.** Der bestätigte Quotient aus thermischer Leistung I1806 und elektrischer Leistung I2305 nutzt die Zustandsklasse `measurement`. Bei Ergebnis oder elektrischer Leistung null bleibt der Zustand unbekannt und `status_text` meldet „inaktiv“. So gehen Stillstandszeiten nicht als Nullmessung in den Mittelwert ein. `cop_numeric` ist dann null. Fehlende Messwerte bleiben nicht verfügbar. Die Stundenwerte für Produktion (I2283 und I2285) und Verbrauch (I2291 und I2293) können zwischen den Protokollaktualisierungen unverändert bleiben.
- **COP Langzeit.** Gesamtproduktion I3821 geteilt durch Gesamtverbrauch I3823. Beide Zähler müssen gültig sein und denselben Zeitraum betreffen. Der Verbrauch muss positiv sein. Die früheren lokalen Energiezähler und I2166 entfallen.
- **PV-Energie.** I2180 erscheint im Energy log der F2050. Die historischen Werte der Referenzanlage sprechen für einen PV-bezogenen Wärmemengenzähler in kWh. Beide COP-Berechnungen lassen ihn außen vor. [NIBE-Registerliste, S. 15](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=15)
- **Ventilatorstufe.** I1968 liefert an der getesteten Anlage die Stufen 0–10, dargestellt als 0–100 %. **Verdichter Status Detail** zeigt Standby (20), Abtauung (40) oder Heizbetrieb (60). Andere Codes bleiben unbekannt.
- **Verdichter Status.** I141 wird durch 100 geteilt. Das Ergebnis 0 bedeutet Aus, 1 bedeutet An. Auch der Rohwert 1 gilt als An. Bei anderen Werten oder einem Lesefehler dient I1803 als Ersatz. 0 Hz bedeutet Aus, eine positive Frequenz An. Das Attribut `status_register` nennt die Quelle. NIBE führt I141 als Frequenzgrenze. Die Zustandsanzeige ist an der F2050-6 bestätigt. [NIBE-Registerliste](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3)
- **Störung Wohnraumlüftung** meldet für ERS 1 die [dokumentierten Codes](registeruebersicht.md#störungen-der-ers10-400) 113, 114, 115, 130, 270 und 388 aus I1975 und I1976. Das Dashboard ab 0.4.1 erkennt den Binärsensor anhand von `ers_fault_codes`. „Aus“ bedeutet, dass keiner dieser Codes sichtbar ist. Die zwei Alarmplätze können weitere Meldungen verdecken.
- **Filtermeldung.** Code 222 an I1975 oder I1976 aktiviert die Erinnerung. Das Attribut `Wartung` folgt dem Alarm und bleibt bei unklarem Zustand leer. Weitere Alarme können die Meldung verdecken. [NIBE-Alarmcodes](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59)
- **Wärmerückgewinnung.** Der Schätzwert beträgt 100 × (Zuluft − Außenluft) ÷ (Abluft − Außenluft), sofern der Nenner positiv ist. Bypass und Nachheizung können den Wert beeinflussen.

## Offline-Prüfungen

In einer Home-Assistant-Entwicklungsumgebung mit Modbus-Abhängigkeiten startet `python -m unittest discover -s tests` die Tests mit simulierter Modbus-Einheit. Eine Verbindung zur Wärmepumpe ist nicht erforderlich. `node --test tests/nibe-icons.test.cjs` prüft die Farbregeln der Karte.

## Projektdokumentation

[Änderungen](CHANGELOG.md) · [Prüfplan](KNOWN_ISSUES.md) · [Registermatrix](registermatrix.csv) · [Register und Quellen](registeruebersicht.md) · [Architektur](architektur.md) · [Release-Checkliste](docs/RELEASE.md)

---

## English

[Deutsch](#deutsch) · [Install or update](#install-or-update) · [Room thermostat](#room-thermostat) · [Compatibility](COMPATIBILITY.md) · [Changelog](CHANGELOG.md)

**NIBE for Home Assistant · v1.0.2 · Main branch** · [Set up the Energy dashboard](#energy-dashboard)

**Optional system overview** · The [NIBE Dashboard](https://github.com/marcschmidt737-jpg/nibe-Dashboard#in-home-assistant-einrichten) brings the F2050, VVM S320, heating circuit and ERS10-400 together with animated equipment, history charts and configurable entity mappings. Add the separate card as a custom dashboard repository in the [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=nibe-Dashboard&category=plugin) or HACS. Controls are off by default. The dashboard interface and setup instructions are in German.

This independent integration is based on Modbus registers read from the NIBE equipment in the [compatibility list](COMPATIBILITY.md). It groups detailed readings by the three physical devices, all reached over one local Modbus TCP connection to the VVM S320.

**The NIBE controller runs the system.** The integration offers non-invasive convenience controls such as extra hot water, room temperature and ventilation profiles. Home Assistant writes selected settings to the controller without replacing its control logic or directly switching the compressor. Some settings persist and affect comfort and energy use. Check existing automations before an upgrade.

The reference system uses **Home Assistant Core 2026.12.4** and its native Modbus integration. The declared minimum is 2026.9.0. The F2050-6 was tested in the field. Only model detection was simulated for the F2050-10.

| Equipment | What you can see |
| --- | --- |
| NIBE VVM S320 | Room thermostat with BT50, hot water tank with BT7, heating curve, supply target, frost protection, water temperatures, BF1 flow, GP1 pump speed, degree minutes, auxiliary heating and indoor unit power |
| NIBE F2050, tested with the F2050-6 | Compressor operation, average runtime per start for today and overall, refrigerant readings, defrost, current and long-term COP, hourly and cumulative energy |
| NIBE ERS10-400 | Ventilation climate entity with five profiles, supply air temperature, adjustable bypass setting, fan output, estimated heat recovery and a guarded filter reset |

## License and feedback

The [MIT license](LICENSE) allows use, modification and redistribution of the project's own code and documentation, including commercial use. Retain the copyright and permission notices in copies or substantial portions. Third-party components, manufacturer data, trademarks and logos remain subject to their own terms. The owner maintains the repository. [Issue reports](https://github.com/marcschmidt737-jpg/Nibe/issues), feature requests and pull requests from forks are welcome. See the [contribution policy](CONTRIBUTING.md) and [known limitations](KNOWN_ISSUES.md).

## Install or update

[![Open NIBE in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration)

### Marketplace · Home Assistant 2026.11 and later

1. Enable Modbus TCP on the controller. Record its host, TCP port (usually 502) and unit ID (usually 1).
2. Use the Marketplace button above or go to **Settings → Marketplace → Add from link**. Connect GitHub if prompted. Paste the custom repository URL `https://github.com/marcschmidt737-jpg/Nibe` under **GitHub link**. Select **Add**. If asked for the type, choose **Integration**.
3. Open NIBE and choose **Install** or **Update**. Check the version offered. Pre-release updates are optional. [Marketplace guide](https://www.home-assistant.io/integrations/marketplace/)
4. Restart Home Assistant. For a new installation, open **Settings → Devices & services → Add integration → NIBE** and enter the connection details.
5. When updating, keep the existing configuration entry. Check the version on the NIBE page. User-defined names and existing entity IDs may retain previous wording.

### Other installation options

- **Earlier Home Assistant versions with HACS installed.** Open HACS → ⋮ → **Custom repositories**, enter `https://github.com/marcschmidt737-jpg/Nibe`, choose **Integration** and select **Add**. Download NIBE and restart Home Assistant. [HACS custom repositories](https://www.hacs.xyz/docs/faq/custom_repositories/)
- **Manual installation.** Copy the full `custom_components/nibe` directory from the chosen release into `/config/custom_components/nibe`. Restart Home Assistant and add NIBE under Devices & services.

### Upgrade notes

- **From RC5.** Keep the existing entry. Version 1.0.0 preserves entity IDs, runtime corrections and control behavior. All icons passed field testing. See [icons and dashboard colors](#icons-and-dashboard-colors).
- **From earlier candidates.** Update any optional dashboard files you use in `/config/www/`. Hot water has a separate [runtime correction](#correct-compressor-hours), initially zero. Auto → Heat starts at BT50. Heat → Auto resets the target to 20 °C. Room target is input-only. For idle COP use the `status_text` attribute.

- **Upgrading from before 1.0.0-rc.1.** Replace any reference to the old H210 diagnostic sensor with the new room influence factor number under **Configuration**. The unavailable GP6 sensor has been removed. The device names and identifiers stay unchanged. All three devices list Nibe Energy Systems as their manufacturer. The ERS and VVM model descriptions now include the device type.
- **Upgrading from before 0.9.2.** The device name stays **NIBE F2050**. Setup now uses I1453 to show the model suffix for sizes 6 and 10. Type 21 in I1452 adds the air-to-water description. Remove references to the retired I1452 diagnostic sensor. Check automations for whole-degree hot water settings and the new yes/no states of H202.
- **Upgrading from before 0.9.1.** Replace references to the ERS bypass sensor with the new number entity H1044. Check templates that expect numeric states for alarms, defrost details or current COP. The raw alarm and defrost codes remain available as `raw_value`.
- Update dashboard and automation references to the two design temperature sensors. Their values now appear as editable number entities. The PV switches and the extra hot water button replace their three duplicate diagnostic readings. The separate boost status and countdown remain available as sensors.

Setup reads input register 1. Normal polling runs every 30 seconds. A failed block leaves the other blocks available. The default 32-bit word order is **little** (low word first). Confirm this against the controller before changing it. The diagnostic option controls additional raw sensors. Register attributes include the address, original words, scaling and verification notes.

## Room thermostat

The thermostat controls **room influence for heating circuit 1**. The VVM calculates the supply temperature and decides when to run the heat pump in both modes. Selecting Heat in Home Assistant leaves the plant's operating mode unchanged.

| Mode | How the VVM controls heating |
| --- | --- |
| **Auto** | Room influence is off (H202 = 0). Heating follows the configured outdoor temperature curve and its offset. Home Assistant sends no ongoing room corrections. BT50 still reports the room temperature. |
| **Heat** | Room influence is on (H202 = 1). Set **Raumtemperatur Soll** (H206) to the desired temperature. The VVM compares this with BT50 (I26) and adjusts the curve-based supply target. **Raumeinfluss Faktor** (H210) determines the strength of the correction. |

For example, at a target of 22 °C and a BT50 reading of 21 °C, the room is 1 °C below target. The controller weights this difference by the influence factor. A cooler room calls for more heat and a warmer room for less. A factor of zero removes that correction. You can set the factor from 0.0 to 6.0 in 0.1 steps in either mode. The **heating curve offset** (H30) shifts the curve independently. [NIBE room sensor settings](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=40) · [Register reference](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=42)

**Auto → Heat.** The integration reads BT50 again. A valid reading between 16 and 25 °C becomes the initial target after room influence is enabled. You can then change it in 0.1 °C steps. A missing or out-of-range reading blocks the switch. Selecting Heat again preserves your target.

**Heat → Auto.** When switching through Home Assistant, the integration first sets and verifies **20 °C**, then disables room influence. An unconfirmed reset stops the switch. Starting Home Assistant or selecting Auto again does not repeat the reset. If either transition fails partway through, check both settings at the controller.

**Room target and readback.** The H206 field stays blank. It can show *unknown* while ready for input and *unavailable* in Auto. The thermostat shows the last target confirmed during the current session in Heat. H206 is read only after a command, so the display does not track changes made directly on the controller. The read-only H202 sensor shows `nein` (0) or `ja` (1).

**Optional blank dashboard field.** This card clears the box after submission and disables it in Auto. Copy [nibe-room-target.js](docs/nibe-room-target.js) to `/config/www/`, [register the JavaScript module](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/) as `/local/nibe-room-target.js` and add a manual card. Substitute your actual H206 entity ID.

```yaml
type: custom:nibe-room-target
entity: number.nibe_vvm_s320_raumtemperatur_soll
```

**Off is unavailable.** The integration leaves the plant operating mode, manual heating permission, cooling and auxiliary heat settings untouched. H181, H237 and H2743 are read-only thermostat attributes for observing the manual operating mode. [NIBE operating modes](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=12)

## Device controls

The VVM and ERS controls are enabled on installation and upgrade, even if an older version had writes disabled. The diagnostics option only affects extra read-only sensors. Setup, polling, changing integration options and restarting do not send commands. The F2050 remains read-only.

| Device | Control | Allowed values |
| --- | --- | --- |
| VVM S320 | Heating curve and offset | 0–15 and −10 to +10, in whole steps |
| VVM S320 | Design outdoor temperature (H140) and temperature difference at design conditions (H141) | −40.0 to +20.0 °C and 1.0 to 25.0 °C, both in 0.1 °C steps |
| VVM S320 | Room influence factor (H210) | 0.0–6.0 in 0.1 steps. Changes are read back from the controller. |
| VVM S320 | Room thermostat | Auto or Heat. Enter 16.0–25.0 °C in 0.1 °C steps in Heat mode. Heat → Auto resets the target to 20 °C. |
| VVM S320 | Hot water start and stop temperatures | Six configuration boxes, 5–70 °C in 1 °C steps, subject to the other thresholds |
| VVM S320 | Hot water comfort | Low (0), medium (1), high (2), Smart Control (4) |
| VVM S320 | Extra hot water | One press sends 1 once. The controller handles expiry. Remaining minutes are a read-only sensor. Zero or an empty timer displays as inactive. |
| VVM S320 | PV influence on heating and domestic hot water | Two independent switches. Both require a PV source configured on the main controller. |
| ERS10-400 | Bypass temperature (H1044) | 2–10 °C in whole degrees, current setting shown under Configuration |
| ERS10-400 | Ventilation stage | Normal or stage 1–4. The controller can return to normal on its own timer. |
| ERS10-400 | Supply and extract fan targets, filter reminder interval | Normal 1–100%, stages 1–4 0–100%, interval 1–24 months |
| ERS10-400 | Reset filter reminder | Manual action only while alarm 222 is the sole reported code in the two shared alarm registers |

**PV prerequisite.** Configure a PV source on the main NIBE controller before using **PV für Heizung aktiv** (H1069) or **PV für Brauchwasser aktiv** (H1070). A switch can be visible even when the source has not been configured. These settings specify where NIBE may use PV energy. They do not measure present surplus.

The integration validates settings and checks the value read back from the device. If a command fails, check the controller before trying again.

**Filter reset requires special care.** The matrix provides only the general alarm reset H22. After servicing the filter, check the controller for other alarms before pressing the button. The integration checks I1975 and I1976 again before each part of the 0 → 1 pulse. Missing readings, an absent filter reminder or a competing code block the action. The slots can mask other alarms. Verify the result on the controller. It leaves the interval H119 unchanged. [NIBE register reference, p. 11](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11) and [Home Assistant reset sequence](https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/nibe_heatpump/button.py)

**Optional disabled reset button.** When both alarm slots report zero, the integration keeps the button available with the outlined alarm-off icon. Pressing it does nothing. Missing alarm data still makes it unavailable. The [standard Home Assistant button row](https://github.com/home-assistant/frontend/blob/dev/src/panels/lovelace/entity-rows/hui-button-entity-row.ts) uses the unavailable state to disable the button. For a greyed-out dashboard button without an error indicator, copy [nibe-filter-reset.js](docs/nibe-filter-reset.js) to `/config/www/`, add `/local/nibe-filter-reset.js` as a JavaScript module under dashboard resources and add a manual card with your actual reset entity ID.

```yaml
type: custom:nibe-filter-reset
entity: button.nibe_ers10_400_alarm_filterwechsel_zurucksetzen
```

## Hot water and ventilation

**Hot water tank.** A native [water heater entity](https://contributors.home-assistant.io/core/entities/water-heater/) displays the temperature at the top of the tank (BT7). Its four comfort profiles share H56 with the existing selector. The controller manages the actual water temperature. The tank has no separate power or setpoint command.

**Hot water thresholds.** Configuration reads the high, normal and low starts from H58–60 and stops from H62–64. Each start must be below its stop. Both sets increase from low to normal to high. Based on the reported limits, a low stop of 42.0 °C requires a normal stop of at least 44 °C with whole-degree input. With a high stop of 48 °C, the low stop is at most 47 °C and the normal setting can reduce that limit further. The operator verified all six controls. Existing fractional readings are preserved. New values must be whole degrees. The integration rereads both groups, changes just the selected setting and checks its readback. H61 is excluded.

**Ventilation.** The operator verified its readings, controls and configuration fields. It is now in regular use. The ERS appears as a climate entity in fan-only mode. Choose Normal or stage 1–4 using its fan mode control. These are supply and extract profiles sharing H104 with the existing selector. Normal is code 0 and keeps ventilation running. The displayed temperature is supply air after the heat exchanger (BT22). BT20 remains the extract air measurement for heat recovery. The export has fan percentages but no identified ERS electrical power register. The separate Zigbee meter measured about 37 W.

The design temperatures are installer settings for the heating distribution system. Compare them against menu 7.1.6.2 before making any change. [VVM S320 installer manual, p. 55](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=55)

## Icons and dashboard colors

The integration sets the default [Home Assistant entity icons](https://contributors.home-assistant.io/core/entities/entity-class/) for all three devices. An icon you previously assigned in Home Assistant can override the default. Clear that override to see the new symbol. Native pages use Home Assistant's theme and state colors.

For the colors below, add the optional [NIBE dashboard card](docs/nibe-icons.js). It reads existing states locally. Selecting a row opens Home Assistant's entity details. The card sends no commands.

| Reading | Symbol and color on the optional card |
| --- | --- |
| ERS temperatures | Red high thermometer for BT20 and BT22. Blue low thermometer for BT21 and BT23. |
| F2050 temperatures | Red for BT12, violet for BT14, blue for BT15 and light blue for BP8 and BT16. Colors identify the probe, independent of the reading. |
| VVM heating circuit | Red for BT2 supply, blue for BT3 return. A check mark identifies the target. |
| Thermal output, production and heat recovery | Orange heat waves. |
| Electrical power and consumption | Amber outlined lightning bolt. |
| Ventilation | Teal fan. Both measured fan outputs use a downward chevron. Ventilation mode uses a fan marked A. |
| Controller alarms and filter reminder | Green outlined beacon when clear, red solid beacon when active. Unknown or unavailable readings are grey. Only code 222 triggers the filter reminder. |
| Defrost and defrost detail | Blue melting snowflake when idle, red during active or passive defrost. The detail sensor identifies the type. |

### Add the color card

1. Save [nibe-icons.js](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/docs/nibe-icons.js) as `/config/www/nibe-icons.js`. The integration installer does not copy files from `docs`.
2. Register `/local/nibe-icons.js` as a JavaScript module in [dashboard resources](https://developers.home-assistant.io/docs/frontend/custom-ui/registering-resources/). Reload the dashboard.
3. Add a manual card. Replace the example ID with any existing entity on the desired device. Repeat for the other devices. The card uses the device registry, so a custom device name is fine.

```yaml
type: custom:nibe-icons
device_entity: sensor.nibe_ers10_400_bt22_zulufttemperatur
```

For a shorter list or a mix of devices, use `entities` instead. Copy the actual IDs from your installation. Existing IDs can differ after an upgrade.

```yaml
type: custom:nibe-icons
title: NIBE
entities:
  - sensor.nibe_vvm_s320_alarm
  - binary_sensor.nibe_ers10_400_alarm_filterwechsel
  - binary_sensor.nibe_f2050_abtauung
```

## Heating curve on the dashboard

On the VVM device, set the curve and offset in the two number fields under **Configuration**. The image entity displays the outside temperature from BT1 and the live supply target from I1017. The yellow marker is the controller's actual target. The turquoise line includes the offset. When the offset is nonzero, the dashed line shows the reference without it. A +2 offset raises the reference by 5 °C before supply limits apply. [VVM S320 installer manual, pp. 32–33](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=32)

![Heating curve preview with simulated outdoor temperature, controller target and offset +2](https://raw.githubusercontent.com/marcschmidt737-jpg/Nibe/main/docs/heating-curve.png)

*Example with simulated data. The live image is generated locally by the integration.*

Use a [Picture entity card](https://www.home-assistant.io/dashboards/picture-entity/) and choose the heating curve image from the VVM device. This example uses the default entity ID. Replace it with the ID shown in your installation if necessary.

```yaml
type: picture-entity
entity: image.nibe_vvm_s320_heizkurve_grafik
show_entity_picture: true
show_name: false
show_state: false
```

**Reading the chart.** The operator has checked the chart against the installation and found the values plausible. Factory curves 1–15 use a labelled linear approximation based on the manual's example for curve 9. The full factory tables are unavailable. Curve 0 interpolates the seven custom points from H39–45. Both views use the available supply limits H34 and H38. Room feedback, point adjustments and controller logic may change the live target. The preview has no control function and requires no third-party dashboard card.

## Correct compressor hours

1. Open **Settings → Devices & services → NIBE → Configure**. Choose **Compressor runtime correction** for total hours or **Compressor runtime correction for hot water** directly below it for hot water only. The previously saved correction appears above an empty field.
2. Enter the **total missing hours** as a whole number and select **OK**. Review the value in the confirmation dialog.
3. Choose **Yes** to replace the correction, or **Cancel** to discard it. The field is blank on the next entry either way. Enter and confirm zero to clear only the selected correction.

Home Assistant saves the two corrections independently. Neither changes the controller or past readings. Saving the same amount twice has the same effect as saving it once. Hot water hours are already part of total hours. Never add the two counters together.

| Corrected sensor | Calculation |
| --- | --- |
| Verdichter Laufzeit gesamt korrigiert | I1491 + total correction |
| Verdichter Laufzeit gesamt Brauchwasser korrigiert | I1493 + hot water correction |

If a counter is unavailable, its corrected sensor is unavailable too. The hot water correction has no effect on either average.

- **Ø Compressor runtime** divides corrected total hours by the total start count. Both averages show hours and minutes (`1h 15min`), rounded to the nearest minute. The `average_minutes` attribute provides a numeric value for automations.
- **Ø Compressor runtime today** divides the increase in measured hours by the increase in starts since the first valid reading of the local day. It covers heating and hot water together. It ignores manual corrections and survives restarts. A counter rollback or word order change starts a fresh interval. The `tracking_since` attribute shows its start.
- Averages are unavailable without a valid start count or with zero starts. The source counts whole hours. Early in the day the displayed average can remain `0h 00min` until the next hour increment.

For example, 1,000 recorded hours plus a 200-hour correction and 2,400 starts give `0h 30min` per start. Only correct persistent counter drops.

## Energy dashboard

Go to **Settings → Dashboards → Energy → Electricity** and add the heat pump as an individual device. Assign the readings there. Upgrading from 1.0.0 preserves existing entities and units.

| Individual device | Power (kW) | Energy consumption (kWh) |
| --- | --- | --- |
| Heat pump total · F2050 | Aktuelle elektrische Leistung (I2305) | Energy log - Gesamtverbrauch (I3823) |
| Indoor unit · VVM S320, optional | Aktuelle elektrische Leistung Inneneinheit (I2408) | When saving, create or reuse the integral sensor suggested by Home Assistant. |

**Avoid double counting.** On the reference installation, the total includes the indoor unit. Select the heat pump as its [upstream device](https://www.home-assistant.io/docs/energy/individual-devices/#upstream-devices-and-hierarchies). For total consumption alone, use just the first row.

**Show heat output separately.** The F2050 reports “Aktuelle thermische Leistung” (I1806, kW) and “Energy log - Gesamtproduktion” (I3821, kWh). Both measure heat. Adding them as solar generation would distort the electricity balance. Display them on an entities card or the [NIBE Dashboard](https://github.com/marcschmidt737-jpg/nibe-Dashboard).

**Missing a sensor?** Check the selected field first. All three power readings use `power` and `measurement` in kW. The two meters use `energy` and `total_increasing` in kWh. Check **Developer tools → States** for the attributes and **Statistics** for errors. See [Home Assistant's requirements and power integration guide](https://www.home-assistant.io/docs/energy/faq/).

## Interpret the readings

- **Heating circuit** shows signed flow minus return temperature (BT2 − BT3) in °C. I1975 shows no alarm at 0, low pressure at 221 and the number for other codes. The [GP6 status input I2128](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=34) was unavailable on the tested unit and is no longer queried.
- **Outdoor unit** uses [EB101 type and compressor size I1452/I1453](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=24) for model information. The verified regular sensor for rated thermal capacity shows 6 kW or 10 kW according to the variant. Unknown codes leave the capacity unknown. Use I1806 for current thermal output. Size code 6 is confirmed. Code 10 is supported pending a field check.
- **Defrost** shows inactive (0), active (1) or passive (2) as a regular sensor. The operator verified all three states. Both active and passive defrost turn the binary sensor on. [NIBE register reference, p. 10](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=10)
- **Compressor runtime** uses I1491 for total hours and I1493 for the hot water subset. Each has a separate [local correction](#correct-compressor-hours).
- **VVM readings** round degree minutes to whole numbers, with exact halves rounded away from zero. The unrounded value is in `scaled_value`. The general alarm I1976 shows `nein` for zero and the code for other alarms.
- **Energy totals** on the F2050 show existing kWh readings from inputs 3821 (production) and 3823 (consumption). Separate thermal meters 1577 and 1575 cover heating and hot water. [NIBE S-series version history](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12)
- **Current COP** divides thermal power (1806) by electrical input power (2305). The operator verified this calculation. The state class is `measurement`. A zero result or zero electrical input leaves the value unknown with `status_text` set to `inaktiv`. This excludes idle periods from the average. Missing readings remain unavailable. For automations, `cop_numeric` is null when idle. Hourly output (2283 and 2285) and consumption (2291 and 2293) can stay unchanged between energy log updates.
- **Long-term COP** divides total production (3821) by total consumption (3823). The ratio uses the controller's full counter history and requires a common measurement period. Both counters must be valid and consumption must be positive. The old since-setup meters and unavailable input 2166 are retired.
- **PV energy** (I2180) appears in the F2050 energy log. Based on historical data, the operator identifies this as a PV-related heat meter in kWh on this installation. It is excluded from both COP calculations. [NIBE Modbus reference, page 15](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=15)
- **Fan level** converts I1968 steps 0–10 to 0–100% on the tested unit. The displayed percentage represents a stage setting. **Compressor details** are a verified regular sensor showing standby (20), defrost (40) or heating (60). Unrecognized codes remain unknown.
- **Compressor status** retains the original input 141 conversion (raw ÷ 100). A result of 0 means off and 1 means on. Raw 1 remains supported. For other values or a failed read, the sensor uses actual compressor frequency (1803), with 0 Hz off and positive frequency on. The `status_register` attribute identifies the source. NIBE describes 141 as a heating frequency limit. The operator confirmed the status on the F2050-6. [NIBE register list](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3)
- **Störung Wohnraumlüftung** reports [documented ERS 1 codes](registeruebersicht.md#störungen-der-ers10-400) 113, 114, 115, 130, 270 and 388 from I1975 and I1976. Dashboard 0.4.1 detects the binary sensor via `ers_fault_codes`. Off means no matching code is visible. The two slots can mask other alarms.
- **Filter reminder** checks alarm numbers 1975 and 1976 for code 222. The custom `Wartung` attribute mirrors the filter alarm and is null for an indeterminate state. The operator has verified the existing ERS functions, including stage selection. Other alarms can mask the reminder. [NIBE alarm codes](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59)
- **Heat recovery** estimates 100 × (supply air − outdoor air) ÷ (extract air − outdoor air) when the denominator is positive. Bypass and post-heating can affect this value.

## Offline checks

In a Home Assistant development environment with the Modbus dependency installed, run `python -m unittest discover -s tests`. The tests use a simulated Modbus unit and require no connection to a heat pump. Run `node --test tests/nibe-icons.test.cjs` to check the dashboard color rules.

## Project references

The detailed project notes are in German. See the [change log](CHANGELOG.md), [field checks and known issues](KNOWN_ISSUES.md), [register inventory](registermatrix.csv), [register guide and sources](registeruebersicht.md), [implementation notes](architektur.md) and the [release checklist](docs/RELEASE.md).

[Back to Deutsch](#deutsch)
