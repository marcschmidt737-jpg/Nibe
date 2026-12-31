# NIBE Custom Integration

> **Frühe Entwicklungsphase:** Diese Integration ist experimentell. Die Installation wird derzeit nicht empfohlen. Registerbedeutungen, Skalierungen und Schreibfunktionen müssen noch am konkreten Anlagen- und Firmwarestand geprüft werden.

Private NIBE-Integration für Home Assistant Core **2026.12.4**. Lesen ist Standard; Schreibfunktionen sind ausdrücklich per Option freizuschalten.

## Kompatibilität

- NIBE F2050 (live geprüft: F2050-6)
- NIBE VVM S320
- NIBE ERS10-400

Die Integration verwendet Home Assistants native `modbus`-Integration und deren gemeinsame Modbus-Unit. Sie öffnet keine eigene Verbindung.

## Installation und Einrichtung

1. `custom_components/nibe` in das Home-Assistant-Konfigurationsverzeichnis unter `custom_components/nibe` kopieren.
2. Home Assistant Core 2026.12.4 neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** die Integration **NIBE** auswählen.
4. Host, Port (normalerweise 502) und Unit-ID eintragen.

Der Einrichtungsdialog prüft die Verbindung durch eine einzelne Leseabfrage. Danach liest der Coordinator die ausgewählten Register alle 30 Sekunden. Fehlerhafte Blöcke werden getrennt angezeigt; die übrigen Sensoren können weiter aktualisieren.

## Entitäten und aktueller Stand

- **VVM S320:** Raumtemperatur 26, gedämpfte Außentemperatur 37, BT63-Zusatzheizungstemperatur 72, Gradminuten sowie kumulierte Wärmeenergie für Warmwasser 1575 und Heizung 1577.
- **Zusatzheizung:** Gesamtbetriebszeit 1025 in Stunden, Zusatzheizungsstufen 1029 als Rohwert und ein daraus abgeleiteter Status „Zusatzheizung aktiv“ bei mindestens einer Stufe. Die Zuordnung von Matrixzeile 24 wurde nicht als Ein/Aus interpretiert: Sie ist laut CSV der Temperatursensor BT63.
- **F2050-6:** Verdichterstatus 141 (0=Aus, 1=An), aktuelle und angeforderte Verdichterfrequenz sowie Leistungswerte. „Elektrische Leistung aktuell“ 2305 ist dem F2050-6 zugeordnet; der gemeldete Wert war unplausibel und bleibt offen.
- **ERS10-400:** Vier Temperaturwerte, Ventilatorleistungen und Ventilationsmodus 104 mit den bestätigten Texten Normal und Stufe 1–4. Der Sensor „Wärmerückgewinnung (berechnet)“ schätzt den Wirkungsgrad aus Zu-, Ab- und Außenlufttemperatur.
- **Energie:** 2180 wird als „Gesamtenergie EME20“ gezeigt. Laut NIBE gehört dieser Zähler zur EME20/Solar-PV-Gruppe und ist kein elektrischer Verbrauchszähler. Register 1575/1577 sind kumulierte thermische Zähler. Ein zusätzlicher Sensor liest die elektrische Leistungsaufnahme 2166; daraus werden Energie und „COP Langzeit (seit Integration)“ ab der ersten gültigen Messung berechnet.

Sensoren enthalten Attribute für Registertyp, Adresse, Datentyp, Faktor, Rohwörter, Rohwert und Prüfhinweise. Register 364 (S135-BT77) verwendet weiterhin den Faktor 10; der Rohwert `-32768` wird als ungültig behandelt statt als `-3276,8 °C` angezeigt. Er kann auf einen nicht installierten S135 oder einen nicht verfügbaren Fühler hinweisen.

## Schreibfunktionen

Schreibfunktionen sind standardmäßig aus. Sie werden über **NIBE-Steuerungen aktivieren** in den Integrationsoptionen eingeschaltet. Jede Eingabe wird auf einen festen Bereich begrenzt und nach dem Schreiben zurückgelesen.

- PV für Heizung und PV für Brauchwasser: Schalter mit 0/1.
- „Mehr Brauchwasser“: Taste. Jeder Druck schreibt genau einmal den Wert 1; es gibt kein periodisches oder gehaltenes Schreiben und kein Rücksetzen aus Home Assistant. Die Anlage soll den Wert selbst nach Ablauf ihrer Zeit ändern.
- ERS-Sollwerte: Normalbetrieb und Stufen 1–4 für Abluft/Zuluft sowie minimale Fortlufttemperatur als Box-Eingaben.
- Filterwechsel-Erinnerungsintervall: Eingabefeld in Monaten, Bereich 1–24, Standardwert 3.
- Bypasstemperatur 1044 bleibt vorerst read-only.

Das Einschalten der Option schaltet die angebotenen Steuerungen frei, bestätigt aber nicht deren praktische Wirkung. Bitte jeweils nur einen Wert gezielt am eigenen System prüfen. Die detaillierte Checkliste steht in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).

## Weitere Hinweise

Die Energieprotokollsensoren 2283 und 2285 heißen „letzte Stunde“. Es sind Stundenwerte und sie können zwischen den Log-Aktualisierungen unverändert bleiben, obwohl die Modbus-Abfrage alle 30 Sekunden erfolgreich ist.

„COP aktuell (vorläufig)“ bleibt ein Diagnosewert aus 1806 / 2305. Beide Leistungsquellen sind noch nicht ausreichend bestätigt; der Sensor ist nicht für Regelung oder Leistungsbewertung geeignet. Der Langzeit-COP summiert die Änderungen der Wärmezähler 1575/1577 und integriert NIBEs Leistungsaufnahme 2166 trapezförmig. Der Tracker bleibt über Home-Assistant-Neustarts gespeichert, beginnt bei der ersten gültigen Messung und lässt Messintervalle über zwei Minuten aus; er ist daher kein Anlagen-Lebenszeitwert. Ein rückwärts laufender Wärmezähler verwirft das betroffene Intervall. Ein Generic Thermostat bleibt zurückgestellt, bis ein geeigneter Temperatursensor und ein bestätigter schaltbarer Heizausgang feststehen.

## Projektdateien

- [CHANGELOG.md](CHANGELOG.md): menschenlesbare Versionshistorie ab `v0.0.1a`.
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md): offene Prüfungen und bekannte Einschränkungen.
- [registermatrix.csv](registermatrix.csv): vollständiges Registerinventar mit Prüfstatus.
- [registeruebersicht.md](registeruebersicht.md): Einordnung und Quellen.
- [architektur.md](architektur.md): Integrationsaufbau.
