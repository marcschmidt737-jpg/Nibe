# Architekturentwurf – NIBE Custom Integration

**Phase:** 5 – Implementierung und Praxisprüfung  
**Status:** v0.5.0 implementiert; Hardware-Verifikation der neuen Eingaben und Statusquellen steht aus  
**Zielversion Home Assistant Core:** 2026.12.4
**Grundlage:** `registermatrix.csv` und `registeruebersicht.md` aus Phasen 1–2

## 1. Architekturziele

- Eine private Home-Assistant-Integration unter Domain `nibe`, eingerichtet über den Config Flow.
- Ein Modbus-TCP-Gerät und eine Unit-ID pro Config Entry; drei Home-Assistant-Geräte werden logisch dem Anlagencontroller zugeordnet: VVM S320, F2050-6 und ERS10-400.
- Register werden ausschließlich über das Paar `(Registertyp, Adresse)` identifiziert. Input- und Holding-Register mit derselben Zahl bleiben unabhängig.
- Es werden nur ausgewählte Register gelesen. Der gesamte Export mit 893 Zeilen dient als Nachschlage- und Prüfquelle, nicht als Entitätenliste.
- Lese- und Schreibpfad bleiben getrennt. Ungeprüfte Register bleiben read-only oder werden nicht als Entität angeboten.
- Keine Verdichterlaufzeit-Korrektur-Templates in der Integration. Es werden nur NIBE-Rohwerte ausgegeben.

## 2. Umgesetzte Paketstruktur

```text
custom_components/nibe/
├── __init__.py             # Config-Entry setup/unload und native Modbus-Unit
├── manifest.json           # Domain, Version, Config Flow, Abhängigkeiten
├── config_flow.py          # Verbindungstest und Options Flow
├── const.py                # Defaults, Geräte und Plattformen
├── coordinator.py          # Gebündeltes periodisches Lesen und Schreib-Readback
├── modbus.py               # Registerblöcke und Dekodierung
├── registers.py            # Ausgewählte Registerdefinitionen
├── entity.py               # Gemeinsame Entity- und Geräteinformationen
├── sensor.py               # Register-, Stundenenergie- und COP-Sensoren
├── binary_sensor.py
├── button.py               # Einmalaktion für Mehr Brauchwasser
├── number.py               # Begrenzte Eingaben, Schreibzugriff nur Opt-in
├── select.py
├── switch.py               # Begrenzte Schalter, Schreibzugriff nur Opt-in
├── brand/                  # Quadrat-Icon und Integrationslogo
└── translations/           # Deutsch und Englisch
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

Jeder Snapshot bewahrt den Rohwert und den skalierten Wert. Der Rohwert bleibt für Diagnose und Statuscodierungen verfügbar. Vorzeichen- und Breitenumwandlung geschieht anhand des CSV-Datentyps; der Divisionsfaktor wird erst auf den dekodierten Zahlenwert angewendet. Für bestätigte 32-Bit-Werte ist `little` die Anlagenvoreinstellung (Live-Test: Register 1489=3880 und Gradminuten=-105,2). Typ `-` bleibt unbekannt und wird nicht automatisch interpretiert. Die früher ungültigen Rohwerte bei 1481 und 1802 sind aus den aktiven Entities entfernt; die Matrix bewahrt die Prüfnotiz.

### Schreibpfad

Schreiben ist standardmäßig deaktiviert. Eine Opt-in-Option schaltet den Warmwassermodus 56, die Dauer 225, PV-Schalter 1069/1070, die Einmalaktion 697 sowie ERS-Sollwerte 1021–1025, 1038–1043 und Filterintervall 119 frei. Numerische Werte werden gegen feste Bereiche geprüft und direkt per Modbus zurückgelesen. Die Taste 697 sendet pro Druck genau einen Wert 1 und kein Rücksetzen. Bypasstemperatur 1044 bleibt read-only. Setup und Wiederverbindung schreiben nie.

## 5. Coordinator und Fehlerbehandlung

Ein `DataUpdateCoordinator` pro Config Entry holt alle geplanten Daten einmal alle **30 Sekunden** und verteilt einen unveränderlichen Snapshot an die Plattformen. So fragt nicht jede Entität einzeln ab. Energieprotokollwerte mit Stundenfenster bleiben Stundenwerte und werden nicht als Live-Leistung missverstanden. Registersensoren und abgeleitete Summen zeigen Zeitstempel des letzten erfolgreichen Updates sowie fehlgeschlagene Registerblöcke.

Verbindungsabbruch und Modbus-Exception führen zu `UpdateFailed`; die betroffenen Entities werden durch Coordinator-Fehlerbehandlung unavailable. Eine Verbindung wird nicht per Entry-Reload repariert; der nächste Request nutzt das Wiederverbindungsverhalten der gemeinsamen Modbus-Unit. Teilweise fehlende Daten sollen nach Registerblock isoliert werden, damit ein einzelnes ungültiges Feld nicht zwangsläufig alle Geräte entwertet.

## 6. Geräte und Entitäten

Für jede Entität wird `device_info` mit NIBE als Hersteller, passendem Modell und stabiler, entry-spezifischer Gerätekennung gesetzt. Entity-Unique-IDs basieren auf `(entry, register type, address, semantic suffix)`; unterschiedliche Registertypen derselben numerischen Adresse können daher keine Kollision verursachen.

- **VVM S320:** Raumtemperatur 26, mittlere/gedämpfte Außentemperatur 37, BT63-Temperatur 72, Gradminuten, Zusatzheizungsstunden 1025 und Stufenstatus 1029. Matrixzeile 24 ist BT63-Temperatur und wird nicht als Binärzustand ausgegeben. Die thermischen Gesamtzähler 1575/1577 sind read-only. PV-Schalter, Mehr-Brauchwasser-Taste und ERS-Eingaben bleiben Opt-in.
- **F2050-6:** EB101/EP14-Temperaturen, BP8-Taupunkt 550, Verdichterstatus 141 (0/1), Frequenz 1803/1854, Starts, Betriebsstunden und Ventilatorwerte. „Elektrische Leistung aktuell“ 2305 wurde zum F2050-6 verschoben, aber der live gemeldete Wert bleibt unplausibel. BP9 551, Sauggas 1481 und Niederdruck 1802/1902 sind entfernt.
- **ERS10-400:** Vier AZ30-Temperaturen, Ist-Drehzahlen 2251/2252, bestätigter Enum für Ventilationsmodus 104 und Prozent-Eingabefelder für Normal- sowie Stufenwerte 1021–1025/1038–1042. Minimale Fortlufttemperatur 1043 ist ebenfalls eine begrenzte Eingabe. Bypasstemperatur 1044 wird read-only angezeigt.
- **Berechnete ERS-Wärmerückgewinnung:** live aus Zuluft BT22, Abluft BT20 und Außenluft BT23 nach `100*(Zuluft-Außenluft)/(Abluft-Außenluft)`. Bypass, Nachheizung und Sensorlage begrenzen die Aussagekraft.
- **Energie/COP:** Register 2180 wird als Gesamtenergie EME20 gezeigt. NIBE ordnet es der EME20/Solar-PV-Gruppe zu. 1575/1577 sind kumulierte thermische Zähler; Register 2166 liefert elektrische Leistungsaufnahme in W. Ein persistenter Tracker summiert Zähleränderungen und integriert 2166 über matched samples, um einen COP seit dem ersten gültigen Sample zu bilden. Intervalle über 120 Sekunden werden ausgelassen. Der aktuelle COP aus 1806/2305 bleibt vorläufig.

Eine Entity-Plattform veröffentlicht die ausgewählten relevanten Register auch dann als read-only Sensor, wenn die Verifikation noch offen ist. Der Status und Evidenzhinweis erscheinen in Entity-Attributen. `excluded`-Register bleiben ausgeschlossen. Unbekannte Enum-Werte werden als Zahlen angezeigt und nicht interpretiert.

## 7. Config Flow und Options Flow

### Config Flow

- Host, Port und Unit-ID erfassen.
- Temporäre, read-only Verbindung prüfen.
- Nur nach erfolgreichem Test einen Entry erzeugen.
- Kein harter Zwang, dass alle optionalen Register erreichbar sind; Modelle können Optionen ausblenden.

### Options Flow

- Diagnosesensoren und opt-in Schreibsteuerungen separat aktivieren; Schreibzugriff ist standardmäßig aus.
- Kein frei konfigurierbares Pollingintervall im ersten Entwurf. Die Abfragefrequenz bleibt eine Entwicklerentscheidung, die anhand des Geräts validiert wird.
- Aktualisierung der Optionen lädt Entity-Auswahl sauber neu, ohne Verbindungsobjekte zu duplizieren.

## 8. Verzeichnis- und Releaseplanung

Version 0.5.0 ergänzt die Home-Assistant-Fehlerkorrekturen aus v0.4.1 um neue Sensoren, ERS-Eingaben und die erste Einmalaktion. Plattformmodule werden vor dem Weiterleiten im Executor vorgeladen. Der Options Flow liest den Config Entry über die von Home Assistant bereitgestellte Eigenschaft. Die Integration benötigt nun auch die Button-Plattform.

## 9. Offene Punkte für die Praxisprüfung

Die abarbeitbare Liste mit Prioritäten, konkreten Prüfschritten und Protokollvorlage steht in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md). Die nachfolgenden Punkte sind die kurze Architektur-Zusammenfassung und werden dort ausführlicher behandelt.

1. Verbindungsaufbau über Core 2026.12.4 und die native `modbus`-Integration; Plattformmodule werden vor dem Forwarding im Executor vorgeladen.
2. NIBE Modbus-40 Host, Port und Unit-ID werden im Config Flow zur Laufzeit abgefragt; keine Adressen oder Zugangsdaten ins Repository schreiben.
3. Die `little`-Wortreihenfolge ist an 11 und 1489 bestätigt; noch mit 1491, 2305 und 2408 abgleichen.
4. BP9 551, Sauggas 1481, Niederdruck 1802 und Rohwert 1902 wurden aus den aktiven Entities entfernt. Eine spätere Wiederaufnahme benötigt eine neue, plausible Live-Quelle und eine bestätigte Zuordnung.
5. Den gemeldeten 2842,0-kWh-Wert seiner Controlleranzeige und seinem Register zuordnen. 2305 ist als aktuelle Leistungsaufnahme in kW separat geführt.
6. Ventilationsmodus 104 ist laut Nutzer-Livetest 0=Normal, 1–4=Stufe 1–4; die ERS-Eingaben und die Mehr-Brauchwasser-Einmalaktion stehen weiterhin vor dem Praxistest.
7. Register 364 maskiert Rohwert -32768 als ungültig. S135-Installation und echter BT77-Wert sind zu prüfen.
8. Register 2180 ist EME20/PV-Gesamtenergie. Der Langzeit-COP integriert Register 2166 und vergleicht es mit Zählerdifferenzen 1575/1577; die Leistungsquelle und das Auslassen langer Messpausen müssen live geprüft werden.

## Quellen

- [Home Assistant Modbus devices](https://contributors.home-assistant.io/core/internals/modbus/)
- [Home Assistant Modbus `get_hub` deprecation](https://contributors.home-assistant.io/blog/2026/09/02/modbus-get-hub-deprecation/)
- [Home Assistant integration concepts](https://contributors.home-assistant.io/core/integrations/concepts/)
- [Home Assistant runtime data](https://contributors.home-assistant.io/core/quality-scale/runtime-data/)
- [Home Assistant appropriate polling](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/)

---

**Entscheidung:** Die Integration bleibt im frühen Entwicklungsstadium. Unbestätigte Zustände werden als Rohwerte angezeigt und nur ausdrücklich angeforderte Steuerelemente können nach Opt-in schreiben. `COP aktuell (vorläufig)` bleibt unbestätigt; `COP Langzeit (seit Integration)` verwendet gespeicherte Zählerdifferenzen ab der ersten gültigen Messung. Das Generic-Thermostat-Element bleibt bis zur Bestätigung eines Temperatursensors und eines schaltbaren Heizausgangs zurückgestellt.
