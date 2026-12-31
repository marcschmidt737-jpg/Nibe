# Architektur der NIBE-Integration v0.6.0

## Verbindung und Geräte

Ein Konfigurationseintrag beschreibt einen NIBE-Regler mit Host, TCP-Port und Unit-ID. Die Kombination aller drei Werte bildet die eindeutige ID. Der Einrichtungsdialog prüft I1 über eine temporäre Modbus-Unit. Die Integration nutzt anschließend die native Verbindung über `async_get_unit`. Home Assistant verwaltet die gemeinsame Verbindung. Das Zielsystem ist Core 2026.12.4. [Home Assistant zur Modbus-Anbindung](https://contributors.home-assistant.io/core/internals/modbus/)

Jeder Eintrag enthält einen Coordinator in `runtime_data`. Die Plattformen teilen sich seine Daten. Die drei logischen Geräte verwenden die Kombination aus Eintrags-ID und Geräteschlüssel. Registerentitäten behalten die Kombination aus Eintrags-ID, Registertyp, Adresse und fachlichem Schlüssel. Dadurch bleiben etwa I141 und H141 getrennt. Für lokale und berechnete Entitäten gibt es eigene stabile IDs. [Home Assistant zu Laufzeitdaten](https://contributors.home-assistant.io/core/quality-scale/runtime-data/)

## Aufbau unter `custom_components/nibe`

| Datei | Aufgabe |
| --- | --- |
| `__init__.py`, `manifest.json` | Abhängigkeit von Modbus, Aufbau, Plattformimport außerhalb der Ereignisschleife, Entladen und Optionsänderungen |
| `config_flow.py`, `const.py` | Verbindung, Geräte, Standardwerte, Checkboxen und gemeinsame Zustandsbezeichnungen |
| `registers.py`, `modbus.py` | Registerdefinitionen, Breite, Leseplan, Typen, Vorzeichen und Skalierung |
| `coordinator.py` | Gemeinsames Lesen, Fehler je Block, Energieverlauf, Schreibfreigabe, Grenzen und Rücklesen |
| `entity.py` | Gerätezuordnung, lokale und registergebundene Entitäten, Rohdaten und Prüfstatus |
| `sensor.py`, `binary_sensor.py` | Messwerte, Enum-Anzeigen, Zustände, Filteralarm und Berechnungen |
| `number.py`, `select.py`, `switch.py`, `button.py` | Lokale Konfiguration, Sollwerte, Moduswahl und Einmalaktion |
| `strings.json`, `translations/`, `brand/` | Einrichtungstexte, deutsche und englische Optionen, Icon und Logo |

## Leseplan und Fehlerverhalten

1. Die Liste `REGISTERS` definiert 80 aktive Quellen. Die [vollständige Matrix](registermatrix.csv) dient als Nachweis. Sie wird zur Laufzeit nicht geladen.
2. Der Leseplan sortiert nach Registertyp und Adresse. Benachbarte Wörter bilden Blöcke von höchstens 120 Wörtern. Zwischenräume werden übersprungen. 32-Bit-Werte belegen zwei Wörter.
3. Der Coordinator liest alle 30 Sekunden. Er erhält die Rohwörter, bildet den vorzeichenrichtigen Zahlenwert und wendet erst dann den Divisor an. Bei 8-Bit-Werten zählt das niedrige Byte. Bei 32-Bit-Werten ist das niedrigere Wort zuerst die bestätigte Voreinstellung. [Hinweise zum Abfrageintervall](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/)
4. Falsche Blocklängen und Übertragungsfehler betreffen den jeweiligen Block. Bekannte ungültige Rohwerte sperren die einzelne Quelle. Wenn kein Block erfolgreich ist, meldet der Coordinator `UpdateFailed`. Die nächste Abfrage nutzt wieder die gemeinsame Modbus-Unit.
5. Die Plattformen verwenden einen gemeinsamen Messstand. Die Diagnoseoption ändert die Sichtbarkeit zusätzlicher Registersensoren. Die Betriebszustände und Berechnungen bleiben unabhängig davon verfügbar, wenn ihre Quellen gültig sind.

## Lokale Einstellungen

| Option | Vorgabe und Wirkung |
| --- | --- |
| `show_diagnostics` | Aktiv. Zeigt zusätzliche Rohwerte und lesbare Einstellungen. |
| `word_order` | `little`. Betrifft nur die Reihenfolge der zwei Wörter eines 32-Bit-Werts. |
| `vvm_write_enabled`, `ers_write_enabled` | Jeweils aus bei Neueinrichtung. Die Schalter „Schreiben und Lesen“ auf den Geräteseiten und die Checkboxen im Optionsdialog verwenden dieselben Werte. |
| `compressor_runtime_offset_hours` | 0 h. Die Eingabe akzeptiert ganze Stunden von 0 bis 1.000.000. Der Betrag wird pro Eintrag gespeichert und nur in Home Assistant verrechnet. |

Für jedes noch nicht gesetzte Geräteflag gilt beim Update die bisherige Option `enable_verified_controls`. Der Optionsdialog überführt beide Werte in die neuen Felder und bewahrt die Stundenkorrektur. Änderungen an Freigaben, Diagnosen oder Wortreihenfolge laden die Plattformen neu. Eine reine Änderung der Stundenkorrektur benachrichtigt die Entitäten sofort ohne erneutes Lesen. Die Korrektur und die Zugriffsschalter lassen sich nach erfolgreicher Einrichtung auch bei einer unterbrochenen Verbindung bearbeiten.

## Zulässige Schreibbefehle

Die Gerätefreigabe bestimmt, welche Steuerelemente geladen werden. Die einzige Schreibmethode ordnet bei jedem Aufruf die Holding-Adresse dem Gerät zu und prüft dessen aktuelle Freigabe und die ganzzahligen Grenzen erneut. Das verhindert auch Schreibzugriffe über ein altes Bedienelement nach Entzug der Freigabe. Die F2050-6 hat keinen Modbus-Schreibzugriff.

| Gerät | Holding-Register | Zulässige Werte |
| --- | --- | --- |
| VVM S320 | 56 Warmwasserkomfort | 0 Klein, 1 Mittel, 2 Groß |
| VVM S320 | 225 Dauer, 697 Mehr Brauchwasser | 30–120 Minuten, einmalig 1 pro Tastendruck |
| VVM S320 | 1069 und 1070 PV-Einfluss | 0 oder 1 |
| ERS10-400 | 104 Ventilationsstufe | 0 Normal, 1 bis 4 für Stufe 1 bis 4 |
| ERS10-400 | 119 Filterintervall | 1–24 Monate |
| ERS10-400 | 1021–1024 und 1038–1041 | 0–100 % für Stufe 4 bis 1 in absteigender Reihenfolge |
| ERS10-400 | 1025 und 1042 | 1–100 % für Normalbetrieb |
| ERS10-400 | 1043 Minimale Fortlufttemperatur | 0–10 °C |

Ein Bedienvorgang schreibt ein einzelnes Register. Nach dem Schreiben liest die Integration genau diese Adresse zurück und fordert bei Übereinstimmung eine Aktualisierung an. Ein Fehler oder eine Abweichung führt zu einer Fehlermeldung. Die Integration wiederholt die Aktion nicht. Der Regler kann den Wert trotz Fehler bereits übernommen haben. Vor einem weiteren Tastendruck ist der Zustand am Gerät zu prüfen. Einrichtung, Polling, Neustart und Änderung einer Freigabe senden keine Schreibbefehle.

## Abgeleitete Werte und Speicherung

- Die bestehende Verdichterbetriebszeit bleibt unangetastet. Die Korrektur addiert den gespeicherten Betrag genau einmal zur Anzeige. Die korrigierte Entität vermeidet die Zählerklasse `total_increasing`, da eine manuelle Verringerung sonst als Zählerneustart erscheinen könnte.
- Die F2050-6 zeigt vorhandene Energiezähler I3821 und I3823 direkt in kWh. Beide verwenden `total_increasing`. Für den aktuellen COP bleiben I1806 und I2305 maßgeblich.
- Der Langzeit-COP seit Integrationsbeginn verwendet den eintragsbezogenen Speicher `nibe_<entry_id>_energy_tracking`. Der Coordinator berücksichtigt dieselben gültigen Intervalle für die Änderungen von I1575 und I1577 und die trapezförmige Integration von I2166. Bei Lücken über 120 Sekunden, fehlenden Quellen oder Rücksprüngen wird das Intervall übersprungen.
- Die ERS berechnet den Temperaturwirkungsgrad aus I42, I19 und I107. Der Filteralarm wertet die gemeinsamen Alarmnummern I1975 und I1976 aus. Details zu fehlenden Werten und den Quellen stehen in der [Registerübersicht](registeruebersicht.md).
- Ein Generic Thermostat bleibt zurückgestellt, bis die Temperaturquelle und ein geeigneter Heizausgang bestätigt sind. Die [Prüfliste](KNOWN_ISSUES.md) dokumentiert den Stand der Geräteprüfung.
