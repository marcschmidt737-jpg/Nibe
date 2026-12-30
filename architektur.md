# Architekturentwurf – NIBE Custom Integration

**Phase:** 3 – Architektur  
**Status:** Phase 4 umgesetzt; Praxisprüfung an der Anlage steht aus  
**Zielversion Home Assistant Core:** 2026.12.4
**Grundlage:** `registermatrix.csv` und `registeruebersicht.md` aus Phasen 1–2

## 1. Architekturziele

- Eine private Home-Assistant-Integration unter Domain `nibe`, eingerichtet über den Config Flow.
- Ein Modbus-TCP-Gerät und eine Unit-ID pro Config Entry; drei Home-Assistant-Geräte werden logisch dem Anlagencontroller zugeordnet: VVM S320, F2050-6 und ERS10-400.
- Register werden ausschließlich über das Paar `(Registertyp, Adresse)` identifiziert. Input- und Holding-Register mit derselben Zahl bleiben unabhängig.
- Es werden nur ausgewählte Register gelesen. Der gesamte Export mit 893 Zeilen dient als Nachschlage- und Prüfquelle, nicht als Entitätenliste.
- Lese- und Schreibpfad bleiben getrennt. Ungeprüfte Register bleiben read-only oder werden nicht als Entität angeboten.
- Keine Verdichterlaufzeit-Korrektur-Templates in der Integration. Es werden nur NIBE-Rohwerte ausgegeben.

## 2. Geplante Paketstruktur

```text
custom_components/nibe/
├── __init__.py             # Config-Entry setup/unload, runtime data, Plattformen
├── manifest.json           # Domain, Version, Config Flow, Abhängigkeiten
├── config_flow.py          # Setup, Verbindungstest, Options Flow
├── const.py                # Domain, Defaults, Plattformen, IDs
├── coordinator.py          # Gebündeltes periodisches Lesen
├── modbus.py               # ModbusUnit-Adapter, Lesepläne, sichere Schreibroutine
├── registers.py            # Zentrale geprüfte Registerdefinitionen
├── decoding.py             # Vorzeichen, Skalierung, 32-Bit-Dekodierung
├── models.py               # Typisierte Schlüssel und Snapshot-Daten
├── derived.py              # Abgeleitete Zustände; COP erst nach Freigabe
├── entity.py               # Gemeinsame Entity- und Geräteinformationen
├── sensor.py
├── binary_sensor.py
├── number.py
├── select.py
├── strings.json
└── translations/en.json
```

Die CSV bleibt das prüfbare Registerinventar. `registers.py` enthält die ausgewählten Daten- und Diagnosequellen sowie technisch nötige Zustandsquellen. Jede Definition referenziert den Matrixeintrag mit Registertyp, Adresse und Prüfstatus. Die Originalspalten werden in Code nicht umbenannt oder überschrieben.

## 3. Modbus- und Home-Assistant-API

Für aktuelle Home-Assistant-Versionen wird **kein eigener pymodbus-TCP-Client** und kein selbst geöffneter Socket vorgesehen. Die dokumentierte Richtung ist `modbus-connection` zusammen mit `homeassistant.components.modbus.async_get_unit`, damit Integrationen Verbindungen mit gleichen Linkparametern gemeinsam nutzen. Für den temporären Setup-Test ist `async_get_temporary_unit` vorgesehen. Die eigentliche Register-/Gerätebibliothek spricht über `ModbusUnit` und bleibt vom konkreten Backend getrennt. [Home Assistant: Modbus-Geräte](https://contributors.home-assistant.io/core/internals/modbus/)

Home Assistant Core 2026.9 führte `async_get_unit` und `async_get_temporary_unit` ein. Die Integration hängt deshalb von der nativen Core-Integration `modbus` ab und öffnet keinen eigenen Modbus-Socket. Zielversion ist Core 2026.12.4. `modbus.get_hub` ist seit Core 2026.10 deprecated und soll in Core 2027.10 entfernt werden. [Home Assistant: Modbus-Geräte](https://contributors.home-assistant.io/core/internals/modbus/), [Home Assistant: Modbus-Änderung](https://contributors.home-assistant.io/blog/2026/09/02/modbus-get-hub-deprecation/)

Der Config Flow fragt Host, TCP-Port (Standard 502) und Unit-ID (Standard 1) ab. Die Validierung führt ausschließlich sichere Leseabfragen über eine temporäre Unit durch. Sie schreibt niemals Register. Eine doppelte Anlage wird über eine stabile eindeutige ID aus Host und Unit-ID verhindert. Das `ConfigEntry` hält laufende Objekte in `runtime_data`; Setup und Unload verwalten den Coordinator und dessen Ressourcen. [Home Assistant: Integrationskonzept](https://contributors.home-assistant.io/core/integrations/concepts/), [Runtime Data](https://contributors.home-assistant.io/core/quality-scale/runtime-data/)

## 4. Registerzugriff und Dekodierung

### Registerschlüssel

```text
RegisterKey = (Registertyp, Adresse)
```

Die Definition enthält mindestens: Originaltitel, Registertyp, Adresse, CSV-Rohdatentyp, Divisionsfaktor, Einheit, Min/Max/Default, Gerät, Kategorie, Lese-/Schreibstatus, Entity-Typ, Prüfstatus und Evidenzhinweis.

### Leseplan

1. Nur freigegebene Sensor-, Diagnose- und Zustandsquellen in den Plan aufnehmen.
2. Nach Registertyp und Unit-ID gruppieren.
3. Zusammenhängende Adressbereiche zu Blockabfragen verbinden; keine Lücke zwischen Input- und Holding-Registern überbrücken.
4. Größere Lücken in getrennte Blöcke aufteilen, damit nicht versehentlich reservierte oder unlesbare Adressen mitgelesen werden.
5. 32-Bit-Werte benötigen zwei 16-Bit-Register; dafür muss die Wortreihenfolge aus NIBE-/Anlagenkonfiguration bekannt sein.

Jeder Snapshot bewahrt den Rohwert und den skalierten Wert. Der Rohwert bleibt für Diagnose und Statuscodierungen verfügbar. Vorzeichen- und Breitenumwandlung geschieht anhand des CSV-Datentyps; der Divisionsfaktor wird erst auf den dekodierten Zahlenwert angewendet. Typ `-` bleibt unbekannt und wird nicht automatisch interpretiert.

### Schreibpfad

Schreiben ist standardmäßig deaktiviert. Alle Einträge mit offener Semantik oder ungeprüfter Quelle werden ausschließlich lesend als Sensoren veröffentlicht. Als einziger optionaler Schreibpfad ist Register 56 für die dokumentierten Werte 0–2 hinter einer Opt-in-Option vorgesehen; Werte 3/4 bleiben gesperrt. Die Operation prüft den Wert, schreibt über die gemeinsame ModbusUnit und liest unmittelbar zurück. Setup und Wiederverbindung schreiben nie.

## 5. Coordinator und Fehlerbehandlung

Ein `DataUpdateCoordinator` pro Config Entry holt alle geplanten Daten einmal pro Zyklus und verteilt einen unveränderlichen Snapshot an die Plattformen. So fragt nicht jede Entität einzeln ab. Ein Startwert von **30 Sekunden** ist ein Architekturvorschlag für Live-Messwerte; der reale Intervall wird gegen Controllerlast und Aktualisierungsrate in Phase 5 geprüft. Energieprotokollwerte mit Stundenfenster werden im Coordinator mit ihren tatsächlichen Semantiken behandelt und nicht als Live-Leistung missverstanden.

Verbindungsabbruch und Modbus-Exception führen zu `UpdateFailed`; die betroffenen Entities werden durch Coordinator-Fehlerbehandlung unavailable. Eine Verbindung wird nicht per Entry-Reload repariert; der nächste Request nutzt das Wiederverbindungsverhalten der gemeinsamen Modbus-Unit. Teilweise fehlende Daten sollen nach Registerblock isoliert werden, damit ein einzelnes ungültiges Feld nicht zwangsläufig alle Geräte entwertet.

## 6. Geräte und Entitäten

Für jede Entität wird `device_info` mit NIBE als Hersteller, passendem Modell und stabiler, entry-spezifischer Gerätekennung gesetzt. Entity-Unique-IDs basieren auf `(entry, register type, address, semantic suffix)`; unterschiedliche Registertypen derselben numerischen Adresse können daher keine Kollision verursachen.

- **VVM S320:** Temperatursensoren, Gradminuten, Register-56-Auswahl ausschließlich 0–2, bestätigte Einstellkandidaten erst nach Schreibprüfung. Der zusammengefasste Modus kombiniert QN10 2196, Verdichterstatus 1484 und Abtauung 1805; keine Codierung von 1484 erfinden.
- **F2050-6:** EB101/EP14-Temperaturen, 1801/1802-Druckwerte mit dokumentierter Namensabweichung bei 1802, Frequenz, Starts, Betriebsstunden und Ventilatorwerte. Enteisung 1805 wird als Rohzustandssensor plus Binary Sensor vorgesehen.
- **ERS10-400:** Vier AZ30-Temperaturen, Ist-Drehzahlen 2251/2252 und Prozent-Sollwerte für Abluft/Zuluftstufen. Register 104 bleibt ohne Enum; keine UI-Select-Stufen daraus ableiten, bis Codierung belegt ist.
- **COP:** sechs vorgesehene abgeleitete Sensoren bleiben in der Architektur als späterer Bereich notiert. Keine Berechnungsformel wird festgelegt, bis 1806, 2305/2408 und die Energiebilanzgrenzen überprüft sind.

Eine Entity-Plattform veröffentlicht die ausgewählten relevanten Register auch dann als read-only Sensor, wenn die Verifikation noch offen ist. Der Status und Evidenzhinweis erscheinen in Entity-Attributen. `excluded`-Register bleiben ausgeschlossen. Unbekannte Enum-Werte werden als Zahlen angezeigt und nicht interpretiert.

## 7. Config Flow und Options Flow

### Config Flow

- Host, Port und Unit-ID erfassen.
- Temporäre, read-only Verbindung prüfen.
- Nur nach erfolgreichem Test einen Entry erzeugen.
- Kein harter Zwang, dass alle optionalen Register erreichbar sind; Modelle können Optionen ausblenden.

### Options Flow

- Aktivierte Funktionsgruppen auswählen (VVM, F2050, ERS, Diagnose).
- Verifizierte Schreibentitäten separat aktivieren; Standard ist aus.
- Kein frei konfigurierbares Pollingintervall im ersten Entwurf. Die Abfragefrequenz bleibt eine Entwicklerentscheidung, die anhand des Geräts validiert wird.
- Aktualisierung der Optionen lädt Entity-Auswahl sauber neu, ohne Verbindungsobjekte zu duplizieren.

## 8. Verzeichnis- und Releaseplanung

Phase 4 implementiert Config Flow, gemeinsame native Modbus-Unit, Registerdecoder, Coordinator sowie read-only Sensoren für offene Datenquellen. Der Options-Flow schaltet Diagnosewerte ein/aus und enthält eine standardmäßig deaktivierte Option für Register 56, Codes 0–2. Kombinierter Betriebszustand und abgeleiteter COP bleiben aus, bis ihre Datenquellen praktisch verifiziert sind. Als Nächstes folgt die Praxisprüfung am VVM S320/F2050-6/ERS10-400; dabei werden Registeradresse, Rohwert, Skalierung, Wortreihenfolge und Anlagenanzeige verglichen.

## 9. Offene Punkte für die Praxisprüfung

1. Verbindungsaufbau über Core 2026.12.4 und die native `modbus`-Integration.
2. NIBE Modbus-40 Host, Port und Unit-ID werden im Config Flow zur Laufzeit abgefragt; keine Adressen oder Zugangsdaten ins Repository schreiben.
3. 32-Bit-Wortreihenfolge prüfen, besonders bei Registern 1491, 2305 und 2408.
4. Register 1802 BP8/BP2-Bezeichnerkonflikt und Register 1491 Datentyp/Faktor mit Modell- und Firmwarestand abgleichen.
5. Rohwerte von 104/694/1484 sowie ERS-Werte und COP-Quellen mit Anlagenanzeige und Datenquelle vergleichen. Offene Codes bleiben bis zum Ergebnis Zahlenwerte ohne erfundene Semantik.

## Quellen

- [Home Assistant Modbus devices](https://contributors.home-assistant.io/core/internals/modbus/)
- [Home Assistant Modbus `get_hub` deprecation](https://contributors.home-assistant.io/blog/2026/09/02/modbus-get-hub-deprecation/)
- [Home Assistant integration concepts](https://contributors.home-assistant.io/core/integrations/concepts/)
- [Home Assistant runtime data](https://contributors.home-assistant.io/core/quality-scale/runtime-data/)
- [Home Assistant appropriate polling](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/)

---

**Entscheidung:** Phase 4 ist als read-only Integrationsgrundlage umgesetzt. Die konkrete Datenquelle und Skalierung sind noch nicht an der Anlage verifiziert; daraus werden bis zur Praxisprüfung keine weitergehenden Zustände oder COP-Sensoren abgeleitet.
