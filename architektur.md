# Architektur der NIBE-Integration v0.7.0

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

1. Die Liste `REGISTERS` definiert 75 aktive Quellen. Die [vollständige Matrix](registermatrix.csv) dient als Nachweis. Sie wird zur Laufzeit nicht geladen.
2. Der Leseplan sortiert nach Registertyp und Adresse. Benachbarte Wörter bilden Blöcke von höchstens 120 Wörtern. Zwischenräume werden übersprungen. 32-Bit-Werte belegen zwei Wörter.
3. Der Coordinator liest alle 30 Sekunden. Er erhält die Rohwörter, bildet den vorzeichenrichtigen Zahlenwert und wendet erst dann den Divisor an. Bei 8-Bit-Werten zählt das niedrige Byte. Bei 32-Bit-Werten ist das niedrigere Wort zuerst die bestätigte Voreinstellung. [Hinweise zum Abfrageintervall](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/)
4. Falsche Blocklängen und Übertragungsfehler betreffen den jeweiligen Block. Bekannte ungültige Rohwerte sperren die einzelne Quelle. Wenn kein Block erfolgreich ist, meldet der Coordinator `UpdateFailed`. Die nächste Abfrage nutzt wieder die gemeinsame Modbus-Unit.
5. Die Plattformen verwenden einen gemeinsamen Messstand. Die Diagnoseoption ändert die Sichtbarkeit zusätzlicher Registersensoren. Die Betriebszustände und Berechnungen bleiben unabhängig davon verfügbar, wenn ihre Quellen gültig sind.

## Lokale Einstellungen

| Option | Vorgabe und Wirkung |
| --- | --- |
| `show_diagnostics` | Aktiv. Zeigt zusätzliche Rohwerte und lesbare Einstellungen. |
| `word_order` | `little`. Betrifft nur die Reihenfolge der zwei Wörter eines 32-Bit-Werts. |
| `vvm_write_enabled` | Bei neuen Einträgen aus. VVM-Schalter und Checkbox im Optionsdialog ändern dieselbe Einstellung. Die ERS10-400 hat keine umschaltbare Freigabe. |
| `compressor_runtime_offset_hours` | 0 h. Die Eingabe akzeptiert ganze Stunden von 0 bis 1.000.000. Der Betrag wird pro Eintrag gespeichert und nur in Home Assistant verrechnet. |

Die VVM übernimmt eine ältere globale Freigabe, solange kein gerätespezifischer Wert gesetzt ist. Die frühere ERS-Option bleibt wirkungslos. Änderungen an VVM-Freigabe, Diagnose oder Wortreihenfolge laden die Plattformen neu. Eine reine Korrektur benachrichtigt die Entitäten sofort ohne erneutes Lesen.

Die Integration verwendet den [Optionsdialog von Home Assistant](https://contributors.home-assistant.io/core/integrations/options-flow/). Im Zweig „Korrektur Verdichterbetriebszeit“ startet das Stundenfeld leer. OK legt den Entwurf nur im laufenden Dialog ab. „Ja“ übernimmt den absoluten Wert in die aktuellen Optionen. „Abbrechen“ verwirft den Entwurf und öffnet ein leeres Feld. Eine bestehende Korrektur bleibt bei Installation oder Abbruch erhalten.

## Zulässige Schreibbefehle

Die VVM-Freigabe bestimmt, ob ihre Bedienelemente geladen werden. Die ERS bietet ihre zwölf freigegebenen Register immer zur Bedienung an. Die zentrale Schreibmethode prüft vor jedem Befehl Adresse, Geräteberechtigung und ganzzahlige Grenzen. Die F2050-6 hat keinen Modbus-Schreibzugriff.

| Gerät | Holding-Register | Zulässige Werte |
| --- | --- | --- |
| VVM S320 | 56 Warmwasserkomfort | 0 Klein, 1 Mittel, 2 Groß |
| VVM S320 | 225 Dauer, 697 Mehr Brauchwasser | 30–120 Minuten, einmalig 1 pro Tastendruck |
| VVM S320 | 1069 und 1070 PV-Einfluss | 0 oder 1 |
| ERS10-400 | 104 Ventilationsstufe | 0 Normal, 1 bis 4 für Stufe 1 bis 4 |
| ERS10-400 | 119 Filterintervall | 1–24 Monate |
| ERS10-400 | 1021–1024 und 1038–1041 | 0–100 % für Stufe 4 bis 1 in absteigender Reihenfolge |
| ERS10-400 | 1025 und 1042 | 1–100 % für Normalbetrieb |

Ein Bedienvorgang schreibt ein einzelnes Register. Nach dem Schreiben liest die Integration genau diese Adresse zurück und fordert bei Übereinstimmung eine Aktualisierung an. Ein Fehler oder eine Abweichung führt zu einer Fehlermeldung. Die Integration wiederholt die Aktion nicht. Der Regler kann den Wert trotz Fehler bereits übernommen haben. Vor einem weiteren Tastendruck ist der Zustand am Gerät zu prüfen. Einrichtung, Polling, Neustart und Änderung einer Freigabe senden keine Schreibbefehle.

## Abgeleitete Werte und Speicherung

- Die bestehende Verdichterbetriebszeit bleibt unangetastet. Die Korrektur addiert den gespeicherten Betrag genau einmal zur Anzeige. Die korrigierte Entität vermeidet die Zählerklasse `total_increasing`, da eine manuelle Verringerung sonst als Zählerneustart erscheinen könnte.
- Die F2050-6 zeigt vorhandene Energiezähler I3821 und I3823 direkt in kWh. Beide verwenden `total_increasing`. Für den aktuellen COP bleiben I1806 und I2305 maßgeblich.
- „COP Langzeit“ auf der F2050-6 nutzt I3821 ÷ I3823 aus einer gemeinsamen Abfrage. Der Verbrauch muss positiv sein. Das alte Verfahren über I2166 und die beiden lokalen Energiezähler entfällt. Alte Daten im Energieverlaufsspeicher werden nicht weiter ausgewertet.
- `nibe_<entry_id>_daily_runtime` speichert den Tagesbeginn sowie die letzten gültigen Stunden und Starts. Erste gültige Messung, lokaler Tageswechsel, Wortwechsel oder Zählerrückgang setzen den Bezugspunkt. Es wird nur bei Änderung gespeichert. Ein fehlender Messwert lässt den gespeicherten Stand unberührt. Die Korrektur gilt ausschließlich für die Gesamtbetriebszeit und deren Mittelwert. Beide Mittelwerte zeigen `h:mm` und bieten `average_minutes` für Automationen an.
- Bei der Einrichtung werden ausschließlich veraltete Entitäten dieses Eintrags anhand von Plattform und eindeutiger ID aus der Registry entfernt. Verschobene Energiezähler und der Langzeit-COP behalten ihre IDs. Die ehemaligen ERS-Diagnosekopien werden entfernt, die Eingabeentitäten derselben Register bleiben erhalten.
- Die ERS berechnet den Temperaturwirkungsgrad aus I42, I19 und I107. Der Filteralarm wertet die gemeinsamen Alarmnummern I1975 und I1976 aus. Details zu fehlenden Werten und den Quellen stehen in der [Registerübersicht](registeruebersicht.md).
- Ein Generic Thermostat bleibt zurückgestellt, bis die Temperaturquelle und ein geeigneter Heizausgang bestätigt sind. Die [Prüfliste](KNOWN_ISSUES.md) dokumentiert den Stand der Geräteprüfung.
