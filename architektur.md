# Architektur der NIBE-Integration v1.0.2

## Verbindung und Geräte

Die Integration nutzt die ausgelesenen Modbus-Register der [Referenzanlage](COMPATIBILITY.md). Die Integration gruppiert Messwerte nach drei physischen Geräten. Die VVM S320 bleibt für die Anlagenregelung verantwortlich. Die Integration schreibt nur die nachfolgend aufgeführten Einstellungen und Befehle. Sie implementiert keinen eigenen Regelkreis.

Ein Konfigurationseintrag beschreibt einen NIBE-Regler mit Host, TCP-Port und Unit-ID. Die Kombination aller drei Werte bildet die eindeutige ID. Der Einrichtungsdialog prüft I1 über eine temporäre Modbus-Unit. Die Integration nutzt anschließend die native Verbindung über `async_get_unit`. Home Assistant verwaltet die gemeinsame Verbindung. Das Zielsystem ist Core 2026.12.4. [Home Assistant zur Modbus-Anbindung](https://contributors.home-assistant.io/core/internals/modbus/)

Jeder Eintrag enthält einen Coordinator in `runtime_data`. Die Plattformen teilen sich seine Daten. Die drei logischen Geräte verwenden die Kombination aus Eintrags-ID und Geräteschlüssel. Registerentitäten behalten die Kombination aus Eintrags-ID, Registertyp, Adresse und fachlichem Schlüssel. Dadurch bleiben etwa I141 und H141 getrennt. Für lokale und berechnete Entitäten gibt es eigene stabile IDs. [Home Assistant zu Laufzeitdaten](https://contributors.home-assistant.io/core/quality-scale/runtime-data/)

Beim Einrichten und Neuladen erzeugt `nibe_device_info` die [Geräteinformationen](https://developers.home-assistant.io/docs/device_registry_index/) aus dem ersten Messstand. Die F2050 behält den Namen „NIBE F2050“ und die bestehende Kennung. Alle Geräte verwenden den Hersteller „Nibe Energy Systems“. Die Modelltexte lauten „VVM S320, Inneneinheit Hydraulikmodul“ und „ERS10-400, Kontrollierte Wohnraumlüftung“. Die Namen und Kennungen der drei Geräte bleiben gleich. I1453 ergänzt das Modell bei 6 oder 10, I1452 ergänzt bei 21 die Geräteart „Luft-Wasser-Wärmepumpe“. Bei unbekannten oder fehlenden Werten entfällt der jeweilige Zusatz. I1452 bleibt eine interne Datenquelle. Die Bereinigung entfernt nur die bisherige Sensor-ID dieses Eintrags. Alle F2050-Entitäten verwenden dieselbe Zuordnung. Der reguläre Sensor „Verdichterleistung Werksangabe“ verwendet I1453 für die Nennleistung der Varianten 6 und 10 in kW. Unbekannte Typgrößen liefern keinen Leistungswert. I1806 bleibt die Quelle der momentanen Leistung.

## Aufbau unter `custom_components/nibe`

| Datei | Aufgabe |
| --- | --- |
| `__init__.py`, `manifest.json` | Abhängigkeit von Modbus, Aufbau, Plattformimport außerhalb der Ereignisschleife, Entladen und Optionsänderungen |
| `config_flow.py`, `const.py` | Verbindung, Geräte, Standardwerte, Diagnoseoption und gemeinsame Zustandsbezeichnungen |
| `climate.py`, `water_heater.py` | BT50-Raumthermostat und Brauchwasserspeicher auf der VVM, reine Lüftung auf der ERS |
| `registers.py`, `modbus.py` | Registerdefinitionen, Breite, Leseplan, Typen, Vorzeichen und Skalierung |
| `coordinator.py` | Gemeinsames Lesen, Fehler je Block, Tageszähler, Alarmprüfung, Grenzen und Rücklesen |
| `entity.py` | Gerätezuordnung, lokale und registergebundene Entitäten, Rohdaten und Prüfstatus |
| `sensor.py`, `binary_sensor.py` | Messwerte, Enum-Anzeigen, Zustände, Filteralarm und Berechnungen |
| `number.py`, `select.py`, `switch.py`, `button.py` | Lokale Konfiguration, Sollwerte, Moduswahl und Einmalaktion |
| `image.py` | Heizkurvenbild aus demselben Messstand, lokale SVG-Ausgabe ohne Fremdskripte |
| `strings.json`, `translations/`, `brand/` | Einrichtungstexte, deutsche und englische Optionen, Icon und Logo |

## Leseplan und Fehlerverhalten

1. `REGISTERS` enthält 88 Registerdefinitionen. Der reguläre Leseplan `POLL_REGISTERS` enthält 87 davon. I1493 wird getrennt von I1489 und I1491 gelesen, damit eine fehlende Brauchwasserlaufzeit die bestätigten Gesamtzähler nicht beeinträchtigt. H206 wird ausschließlich unmittelbar nach einem Schreibbefehl zur Bestätigung gelesen. `CURVE_LIMITS` ergänzt zwei Vorlaufgrenzen. Nur bei Kurve 0 folgt ein eigener Leseblock `CURVE_POINTS` mit den sieben Stützpunkten. H22 wird ausschließlich beim manuellen Filterreset angesprochen. Die [vollständige Matrix](registermatrix.csv) dient als Nachweis. Sie wird zur Laufzeit nicht geladen.
2. Der Leseplan sortiert nach Registertyp und Adresse. Benachbarte Wörter bilden Blöcke von höchstens 120 Wörtern. Zwischenräume werden übersprungen. 32-Bit-Werte belegen zwei Wörter.
3. Der Coordinator liest alle 30 Sekunden. Er erhält die Rohwörter, bildet den vorzeichenrichtigen Zahlenwert und wendet erst dann den Divisor an. Bei 8-Bit-Werten zählt das niedrige Byte. Bei 32-Bit-Werten ist das niedrigere Wort zuerst die bestätigte Voreinstellung. [Hinweise zum Abfrageintervall](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/)
4. Falsche Blocklängen und Übertragungsfehler betreffen den jeweiligen Block. Bekannte ungültige Rohwerte sperren die einzelne Quelle. Wenn kein Block erfolgreich ist, meldet der Coordinator `UpdateFailed`. Die nächste Abfrage nutzt wieder die gemeinsame Modbus-Unit.
5. Die Plattformen verwenden einen gemeinsamen Messstand. Die Diagnoseoption ändert die Sichtbarkeit zusätzlicher Registersensoren. Die Betriebszustände und Berechnungen bleiben unabhängig davon verfügbar, wenn ihre Quellen gültig sind.

## Lokale Einstellungen

| Option | Vorgabe und Wirkung |
| --- | --- |
| `show_diagnostics` | Aktiv. Zeigt zusätzliche Rohwerte und lesbare Einstellungen. |
| `word_order` | `little`. Betrifft nur die Reihenfolge der zwei Wörter eines 32-Bit-Werts. |
| `compressor_runtime_offset_hours` | 0 h. Die Eingabe akzeptiert ganze Stunden von 0 bis 1.000.000. Der Betrag gilt lokal für I1491. |
| `compressor_dhw_runtime_offset_hours` | 0 h. Unabhängiger lokaler Zuschlag von 0 bis 1.000.000 ganzen Stunden für I1493. |

Frühere Schreiboptionen für VVM und ERS bleiben wirkungslos und entfallen beim Speichern der Einstellungen. Änderungen an Diagnose oder Wortreihenfolge laden die Plattformen neu. Eine reine Korrektur benachrichtigt die Entitäten sofort ohne erneutes Lesen.

Die Integration verwendet den [Optionsdialog von Home Assistant](https://contributors.home-assistant.io/core/integrations/options-flow/). Unter „Korrektur Verdichterbetriebszeit“ folgt „Korrektur Verdichterbetriebszeit Brauchwasser“. Beide zeigen den aktuellen Zuschlag über einem leeren Eingabefeld. OK legt den Entwurf nur im laufenden Dialog ab. „Ja“ übernimmt den absoluten Wert in die aktuellen Optionen. „Abbrechen“ verwirft den Entwurf und öffnet ein leeres Feld. Eine bestehende Korrektur bleibt bei Installation oder Abbruch erhalten.

## Zulässige Schreibbefehle

VVM und ERS stellen die nachfolgenden Einstellungen unabhängig von der Diagnoseoption bereit. Die zentrale Schreibmethode akzeptiert ausschließlich die festgelegten Holding-Adressen und Ganzzahlen. Für die beiden Auswahlfelder sind die Codes explizit hinterlegt. Die F2050 hat keinen Modbus-Schreibzugriff.

| Gerät | Holding-Register | Zulässige Werte |
| --- | --- | --- |
| VVM S320 | 26 Heizkurve, 30 Heizkurve Offset | 0 bis 15 und −10 bis +10 |
| VVM S320 | 56 Warmwasserkomfort über Boiler und Auswahl | 0 Niedrig, 1 Mittel, 2 Hoch, 4 Smart Control |
| VVM S320 | 58–60 Start und 62–64 Stopp für Brauchwasser | 5 bis 70 °C in ganzen Grad, abhängig von den Nachbarstufen |
| VVM S320 | 140 NAT / Norm Außentemperatur und 141 NAT / Delta T | −40,0 bis +20,0 °C und 1,0 bis 25,0 °C, jeweils Schritt 0,1 °C |
| VVM S320 | 202 Raumeinfluss und 206 Raumsollwert | 0 oder 1 und bei aktivem Raumeinfluss 16,0 bis 25,0 °C in Schritten von 0,1 °C. Heizen → Auto setzt zuerst 20 °C |
| VVM S320 | 210 Raumeinfluss Faktor | 0,0 bis 6,0 in Schritten von 0,1. Einheitenlos, u8 mit Faktor 10 |
| VVM S320 | 697 Mehr Brauchwasser | Einmalig 1 pro Tastendruck. H225 ist die nur lesbare Restdauer. |
| VVM S320 | 1069 und 1070 PV-Einfluss | 0 oder 1. Voraussetzung ist eine am Hauptgerät konfigurierte PV-Quelle. Die Integration prüft deren Einrichtung nicht selbst. |
| ERS10-400 | 104 Ventilationsstufe | 0 Normal, 1 bis 4 für Stufe 1 bis 4 |
| ERS10-400 | 1044 Bypasstemperatur | 2 bis 10 °C in ganzen Grad |
| ERS10-400 | 119 Filterintervall | 1–24 Monate |
| ERS10-400 | 1021–1024 und 1038–1041 | 0–100 % für Stufe 4 bis 1 in absteigender Reihenfolge |
| ERS10-400 | 1025 und 1042 | 1–100 % für Normalbetrieb |

Jede Einstellung belegt ein Wort. Die Grenzen in `CONTROL_WRITE_RANGES` beziehen sich auf die ganzzahligen Rohwerte. `setting_raw_value` prüft Bereich und Schrittweite vor der Umrechnung. Ein angezeigter Wert von −17,4 °C an H140 ergibt −174, übermittelt als `0xFF52`. H30 nutzt weiterhin das niederwertige Byte mit Vorzeichen. Der Controllerzugriff hält Schreibbefehl und Rücklesen zusammen, auch wenn zwei Bedienelemente gleichzeitig dasselbe Register adressieren. Nach erfolgreicher Prüfung fordert die Integration eine Aktualisierung an. Sie wiederholt keine Befehle. Bei Abweichungen vor einer erneuten Bedienung zuerst am Gerät nachsehen. Einrichtung, Polling, Neustart und Änderung der Optionen senden keine Schreibbefehle.

Die sechs bestätigten BW-Felder berechnen ihre Grenzen aus den letzten gültigen Werten. Die Untergrenze wird auf ganze Grad aufgerundet und die Obergrenze abgerundet. Eingaben mit Nachkommastellen werden auch im direkten Schreibpfad abgewiesen. Das Registerformat s16 ÷ 10 bleibt für vorhandene Zehntelgrade erhalten. Vor dem Schreiben prüft der Coordinator beide Dreiergruppen unter derselben Sperre wie den Schreibbefehl. H61 bleibt außen vor. Ungültige Werte oder unvollständige Antworten verhindern das Schreiben. Die Integration passt keine zweite Stufe an. Die [Registerübersicht](registeruebersicht.md) beschreibt die bestätigten Grenzen.

### Raumthermostat, Boiler und Lüftung

Der Thermostatmodus in Home Assistant beschreibt ausschließlich den Raumeinfluss für Heizkreis 1. In Auto verwendet die VVM ihre witterungsgeführte Heizkurve einschließlich H30. In Heizen gewichtet der Regler die Abweichung zwischen H206 und BT50 mit H210 und korrigiert die Heizanforderung. Der Regler berechnet den Vorlauf-Sollwert. Home Assistant liest ihn an I1017 und schreibt ihn nicht. [Bedienung](README.md#raumthermostat)

- Die [Klimaentität](https://contributors.home-assistant.io/core/entities/climate/) liest BT50 an I26. H202 = 0 steht für Auto, H202 = 1 für Heizen mit Raumeinfluss. „Raumtemperatur Soll“ ist ein reines Eingabefeld mit `mdi:home-thermometer-outline`. Es liefert keinen Wert und ist nur mit aktivem Raumeinfluss und gültigem BT50 verfügbar. Die [optionale Karte](docs/nibe-room-target.js) akzeptiert den leeren HA-Zustand und leert die Eingabe nach dem Absenden. Die Klimaentität kann im Heizbetrieb den zuletzt bestätigten Befehl der laufenden Sitzung anzeigen. Änderungen am Regler werden nicht nachgeführt.
- Bei Auto → Heizen prüft der Coordinator zunächst den aktuellen Modus H202 unter der Schreibsperre. Er liest BT50 an I26 frisch und prüft den Bereich 16 bis 25 °C. Erst nach gültiger Messung schreibt und bestätigt er H202 = 1 und danach H206 = BT50 in Zehntelgrad. Bei einer fehlenden zweiten Bestätigung wird der Teilzustand gemeldet. Die leere Zahleneingabe bleibt getrennt vom Sollwert des Thermostats.
- Bei Heizen → Auto liest der Coordinator H202 unter derselben Schreibsperre wie die Temperaturbefehle. Bei 1 schreibt er H206 = 200 und prüft das Ergebnis. Erst dann schreibt er H202 = 0 und prüft erneut. Ein abweichender erster Rücklesewert stoppt den Wechsel. Schlägt die zweite Bestätigung fehl, können bereits 20 °C gelten. Die Integration meldet den Teilzustand und fordert eine Aktualisierung an. Bei bereits aktivem Auto, bei der Einrichtung und im normalen Abfragezyklus erfolgt keine Rückstellung. Die anlagenweite Betriebsart bleibt unberührt.
- H202 ist zusätzlich als bestätigter regulärer Sensor mit „nein“ und „ja“ sichtbar. H202 wird nur über die Moduswahl gesteuert. Die Zahleneingabe für H210 zeigt den Reglerwert an. Sie schreibt nur H210 und prüft das Ergebnis durch Rücklesen. Das Thermostat behält das Attribut `room_factor_h210`. H181, H237 und H2743 bleiben lesende Thermostatattribute. Sie sind von Schreibzugriffen ausgeschlossen. Die Thermostatmodi beziehen sich auf den Raumeinfluss. Sie treffen keine Aussage über den Verdichterlauf. Eine Abschaltung über den HA-Thermostat ist nicht vorgesehen.
- Der [Brauchwasserspeicher](https://contributors.home-assistant.io/core/entities/water-heater/) verwendet BT7 als Istwert. Nur die Betriebsarten von H56 sind wählbar. Die ERS stellt den Modus `fan_only` mit H104 als Lüftungsprofil und BT22 als Isttemperatur bereit. Beide Geräte verwenden mit den bestehenden Auswahllisten dieselbe Zuordnung von Registercodes und denselben Messstand. Neue Abfragen für die beiden Auswahllisten entfallen.

### Filterreset als Sonderfall

Die ERS10-400 ist im Betrieb bestätigt. Ihre Schreibgrenzen und die Sperren für den Filterreset bleiben bestehen.

Der Taster bleibt bei zwei gültigen Alarmnummern verfügbar. Das Attribut `reset_allowed` ist nur bei isolierter Filtermeldung wahr. Der Taster zeigt unabhängig von der Freigabe `mdi:alarm-light-off-outline`. Ein Tastendruck bei zwei Nullen bleibt ohne Modbus-Befehl. Die [optionale Dashboard-Karte](docs/nibe-filter-reset.js) deaktiviert die Schaltfläche bei fehlender Freigabe und während einer laufenden Anfrage.

H22 fehlt bewusst in der allgemeinen Schreibfreigabe. Der ERS-Taster nutzt eine eigene Methode mit Sperre gegen parallele Aufrufe. Er verlangt einen erfolgreichen Messstand mit zwei gültigen Alarmnummern, mindestens einmal 222 und sonst nur 0 oder 222. Vor jedem der beiden Impulswerte 0 und 1 liest die Methode I1975 und I1976 erneut und bricht bei Abweichung ab. Danach fordert sie eine Aktualisierung an. Die Register liefern keine vollständige Alarmliste. Der allgemeine Reset ist deshalb nur nach Sichtprüfung der Anlage sinnvoll. Es gibt keine automatische Quittierung. [Impulsfolge im HA-NIBE-Modul](https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/nibe_heatpump/button.py)

### Heizkurve als Bildentität

`NibeHeatingCurveImage` verbindet [ImageEntity](https://contributors.home-assistant.io/core/entities/image/) mit der vorhandenen VVM-Gerätezuordnung. Die Grafik wird bei einer Bildanfrage lokal als SVG erzeugt. Ihr Zeitstempel ändert sich bei geänderten Eingangsdaten. I1 markiert die Außentemperatur und I1017 den Sollwert aus dem Regler. Fehlt einer dieser Messwerte, entfällt der jeweilige Marker. Fehlen Kurvennummer, Offset oder erforderliche eigene Kurvenpunkte, bleibt das Bild nicht verfügbar.

Die Werkskurven sind eine ausdrücklich gekennzeichnete **Näherung**. Für Kurve 9 zeigt das [VVM-Handbuch](https://assetstore.nibe.se/hcms/v2.3/entity/document/875878/storage/ODc1ODc4LzAvbWFzdGVy#page=32) bei außen 0 °C und Offset 0 etwa 41 °C Vorlauf. Für die Vorschau wird die Steigung von einem angenommenen Bezugspunkt 20/20 °C proportional auf die anderen Kurven übertragen. Das ergibt `20 + (20 − BT1) × 21/20 × Kurve/9`. Für Kurve 0 interpoliert die Darstellung stattdessen zwischen den sieben eigenen Vorgaben, außerhalb der Stützstellen gilt der jeweilige Randwert. Anschließend kommen 2,5 °C je Offset-Schritt hinzu. Die Grafik begrenzt beide Linien mit H34 und H38, sofern gültig. Die Gerätesteuerung verwendet keine Ergebnisse dieser Modellrechnung.

## Abgeleitete Werte und Speicherung

- „Verdichter Laufzeit gesamt“ (I1491) und „Verdichter Laufzeit gesamt Brauchwasser“ (I1493) verwenden `total_increasing`. Der zweite Wert ist eine Teilmenge des ersten. Die Korrektur addiert den gespeicherten Betrag genau einmal zur Anzeige. „Verdichter Laufzeit gesamt korrigiert“ und „Verdichter Laufzeit gesamt Brauchwasser korrigiert“ verwenden `total`. Beide lassen sich unabhängig verringern. Fehlt ein Quellwert, ist nur die betreffende Korrekturanzeige nicht verfügbar.
- Die F2050 zeigt vorhandene Energiezähler I3821 und I3823 direkt in kWh. Beide verwenden `total_increasing`. Für den aktuellen COP bleiben I1806 und I2305 maßgeblich. „COP aktuell“ nutzt `measurement`. Im Stillstand bleibt der Messwert leer und `status_text` liefert „inaktiv“. `cop_numeric` liefert die Zahl oder null.
- „COP Langzeit“ auf der F2050 nutzt I3821 ÷ I3823 aus einer gemeinsamen Abfrage. Der Verbrauch muss positiv sein. Das alte Verfahren über I2166 und die beiden lokalen Energiezähler entfällt. Alte Daten im Energieverlaufsspeicher werden nicht weiter ausgewertet.
- `nibe_<entry_id>_daily_runtime` speichert den Tagesbeginn sowie die letzten gültigen Stunden und Starts. Erste gültige Messung, lokaler Tageswechsel, Wortwechsel oder Zählerrückgang setzen den Bezugspunkt. Es wird nur bei Änderung gespeichert. Ein fehlender Messwert lässt den gespeicherten Stand unberührt. Nur der Zuschlag für I1491 beeinflusst den Gesamtmittelwert. Der Zuschlag für I1493 bleibt auf den korrigierten Brauchwassersensor beschränkt. Der Tagesmittelwert verwendet die ursprünglichen Stände. Beide Mittelwerte zeigen zum Beispiel `1h 15min` und bieten `average_minutes` für Automationen an.
- Bei der Einrichtung werden ausschließlich veraltete Entitäten dieses Eintrags anhand von Plattform und eindeutiger ID aus der Registry entfernt. Dazu zählen die bisherigen Sensoren H140, H141, H210 und H1044, der entfernte Sensor I2128 sowie die Diagnosekopien H697, H1069 und H1070. Die Zahlenfelder, Taster und Schalter derselben Adressen bleiben erhalten. Die Gerätekennung `f2050_6` bleibt für die umbenannte F2050 bestehen.
- „BT2/BT3 Spreizung“ zeigt I5 minus I7 mit Vorzeichen und einer Nachkommastelle in °C. Bei einem fehlenden oder ungültigen Messwert bleibt sie unverfügbar.
- Die ERS berechnet den Temperaturwirkungsgrad aus I42, I19 und I107. Der Filteralarm wertet die gemeinsamen Alarmnummern I1975 und I1976 aus. Details zu fehlenden Werten und den Quellen stehen in der [Registerübersicht](registeruebersicht.md).
- Der Binärsensor „Zusatzheizung aktiv“ behält die Zustände `on` und `off` für Automationen. Die deutschen Zustandsübersetzungen und das Attribut `status_text` zeigen „ja“ bzw. „nein“. Die [Prüfliste](KNOWN_ISSUES.md) dokumentiert die ausstehenden Vergleiche.

## Symbole und Farben

[icons.py](custom_components/nibe/icons.py) ordnet die Standardsymbole den stabilen Registerschlüsseln zu. Die Klimaentität der ERS verwendet für H104 einen Lüfter, während Sensor und Auswahl einen Lüfter mit Automatikzeichen zeigen. Berechnete Entitäten legen ihr Symbol in ihrer Klasse fest. Lokale Umbenennungen verändern die Zuordnung nicht.

Die beiden VVM-Alarme werten ihren eigenen gültigen Code aus. Der ERS-Filteralarm übernimmt den bestehenden binären Zustand aus beiden Alarmplätzen. Bei einem fehlenden oder ungültigen Zustand gibt es keine Entwarnung. Die Symbolwechsel lösen keine zusätzlichen Registerabfragen aus.

Die [optionale Karte](docs/nibe-icons.js) nutzt die [Entitäten und Zustände der HA-Oberfläche](https://developers.home-assistant.io/docs/frontend/data/). Sie unterscheidet die Fühler anhand des Symbols und bei Bedarf der Registeradresse. Bei der Abtauung verwendet sie den binären Zustand oder den Rohwert von I1805. Die Karte öffnet beim Anklicken die Entitätsdetails. Sie verändert weder das globale Theme noch die Steuerung der Anlage.

## Störungen der Lüftung

Der Coordinator liefert I1975 und I1976 aus derselben Abfrage. Der Binärsensor „Störung Wohnraumlüftung“ wertet [sechs Codes für ERS 1](registeruebersicht.md#störungen-der-ers10-400) aus und übergibt die Treffer über `ers_fault_codes` an die Dashboard-Karte. Filterwartung und der Schutz vor einem unbeabsichtigten Reset bleiben unabhängig davon. Es gibt keine zusätzlichen Modbus-Zugriffe.
