# Changelog

Dieses Changelog fasst die Änderungen in verständlicher Form und in zeitlicher Reihenfolge zusammen. Der erste Eintrag `v0.0.1a` dokumentiert rückblickend den Start der Alpha-Arbeit. Die erste im Integrationsmanifest verwendete Version war `0.1.0`.

## v0.0.1a — Projektstart und Registerprüfung

**Ausgangslage:** Aufbau einer privaten NIBE-Integration für Home Assistant. Zielgeräte sind NIBE VVM S320, F2050 und ERS10-400.

- Der bereitgestellte Modbus-Export wurde als Registermatrix mit 893 Einträgen aufbereitet.
- Register wurden nach Registertyp und Adresse unterschieden, damit gleich nummerierte Input- und Holding-Register nicht verwechselt werden.
- Gerätezuordnungen und Registerbedeutungen wurden als vorläufig, wahrscheinlich oder bestätigt dokumentiert.
- Unbekannte Datenformate, Skalierungen und Enum-Codes wurden als offene Prüfstellen festgehalten.
- Die Architektur legte einen lesenden Standardbetrieb über Home Assistants native Modbus-Integration fest.

## v0.1.0 — Erste lauffähige Integrationsbasis

- Einrichtungsdialog für Modbus TCP mit Host, Port und Unit-ID ergänzt.
- Die Integration verwendet Home Assistants native Modbus-Integration und öffnet keine eigene TCP-Verbindung.
- Register werden gebündelt gelesen und als Home-Assistant-Sensoren bereitgestellt.
- Rohwörter, dekodierter Wert, Registeradresse und Prüfhinweise bleiben an den Sensoren nachvollziehbar.
- Unbekannte Registercodes bleiben Zahlenwerte; ungeprüfte Bedeutungen werden nicht automatisch erfunden.
- Ein optionaler Schreibpfad für den Warmwassermodus wurde auf die dokumentierten Werte 0 bis 2 beschränkt und standardmäßig deaktiviert.
- HACS- und Marketplace-Metadaten sowie Installations- und Kompatibilitätshinweise wurden ergänzt.

## v0.2.0 — Korrekturen nach Live-Prüfung

- Die Wortreihenfolge `little` wurde anhand von Register 1489 (Verdichterstarts: 3880) und Register 11 (Gradminuten: -105,2 GM) bestätigt.
- Ungültige Rohwerte für Sauggastemperatur 1481 und Niederdruck 1802 werden als nicht verfügbar behandelt, statt extreme Messwerte als plausible Temperaturen oder Drücke auszugeben.
- Register 2305 wurde als Kandidat für aktuelle elektrische Leistung in kW geführt. Der separat gemeldete Wert 2842,0 kWh ist damit noch nicht derselben Datenquelle zugeordnet.
- Die NIBE-Geräte ERS10-400, F2050-6 und VVM S320 wurden anhand des Praxistests in der Kompatibilitätsdokumentation erfasst.
- Für den ERS-Ventilationsmodus wurde trotz Rohwert 0 keine unbelegte Zustandsbedeutung festgelegt.

## v0.3.0 — Branding und F2050-Zuordnung

- Quadratisches NIBE-Symbol und breites NIBE-Logo unter `custom_components/nibe/brand/` ergänzt.
- Die Sensoren für erzeugte Heizenergie (2283), erzeugte Warmwasserenergie (2285) und deren Summe wurden dem F2050-Gerät zugeordnet.
- Die genannten Energiesensoren tragen auf Wunsch die Bezeichnung „heute“. NIBE-Unterlagen beschreiben die Quellregister jedoch als Energie der letzten bzw. aktuellen Stunde; die Tagesperiode muss am Regler bestätigt werden.
- Angeforderte Verdichterfrequenz 301 wurde dem F2050 zugeordnet und auf den dokumentierten Faktor 10 gestellt.
- Angeforderte Verdichterfrequenz 302 wurde dem F2050 zugeordnet. Typ und Faktor aus der CSV bleiben vorerst unverändert, weil dazu noch kein passender NIBE-Beleg gefunden wurde.
- README und Registerübersicht nennen F2050, VVM S320 und ERS10-400 als Kompatibilitätsziele.

## v0.4.0 — Stundenwerte, neue Register und vorläufiger COP

- Die Namen der erzeugten Energie für Heizung, Warmwasser und thermische Summe wurden von „heute“ auf **„letzte Stunde“** zurückgestellt. Es sind Stundenwerte; unveränderte Messwerte zwischen Log-Updates sind möglich.
- Die Register 511/512 der Matrix (Modbus 1069/1070) wurden als PV-Schalter für Heizung und Warmwasser ergänzt. Der optionale Schreibzugriff ist auf 0/1 begrenzt.
- Register 421 der Matrix (Modbus 697) wurde als „Mehr Brauchwasser“-Schalter ergänzt; Register 413 (Modbus 225) als Minuten-Eingabe mit dem angeforderten Bereich 30–120.
- Register 433/434 der Matrix (Modbus 783/799) erscheinen als read-only Rohwert-Sensoren für die UWP-Betriebsmodi. Das Generic Thermostat bleibt zurückgestellt, bis Temperaturquelle und Heiz-Ausgang festgelegt sind.
- Register 352 der Matrix (Modbus 119) erscheint als Filterwechsel-Erinnerungsintervall mit dem Matrixbereich 1–24. Der VVM-S320-Guide bestätigt die Filter-Erinnerung in Menü 1.2.6; ein eigenes Modbus-Alarmsignal für Filterwechsel wurde nicht belegt.
- F2050-Frequenzen 1803 (aktuell) und 1854 (angefordert) bleiben aktiv; die zuvor ergänzten Register 301/302 (Matrixzeilen 72/73) wurden entfernt.
- Register 364 wurde als S135-Eintrittsluft BT77 eingeordnet. NIBE führt BT77 als Eintrittsluftsensor; der Verdampferfühler ist BT16/1622.
- Register 551 (BP9-Taupunkt), 1481 (Sauggas), 1802 (Niederdruck) und 1902 (Niederdruckfühler-Rohwert) wurden wegen doppelter, ungültiger oder nicht nutzbarer Werte aus der aktiven Integration entfernt.
- Fan-RPM 557 bleibt enthalten. Rohwertkandidaten 556, 1968 und 1974 wurden zur Prüfung des dauerhaft angezeigten 0-rpm-Werts ergänzt.
- Leistungssensoren wurden zu **„Thermische Leistung aktuell“** (1806) und **„Elektrische Leistung aktuell“** (2305) umbenannt. **„COP aktuell (vorläufig)“** berechnet 1806 / 2305 und weist die offene Systemgrenze bzw. Skalierung als Hinweis aus.
- Eine letzte erfolgreiche Coordinator-Aktualisierung und fehlgeschlagene Registerblöcke sind nun an Registersensoren als Attribute sichtbar.
- README warnt sichtbar vor der Installation im frühen Entwicklungsstadium. Manifestversion auf `0.4.0` angehoben.

## v0.4.1 — Plattformimport für Home Assistant 2026.12

- Sensor-, Schalter-, Zahlen- und weitere Plattformmodule werden vor dem Weiterleiten des Config Entry im Executor vorgeladen. Das vermeidet den von Python 3.14/Home Assistant 2026 gemeldeten synchronen `import_module`-Dateizugriff im Event-Loop.
- Die RPM-Entität verwendet keine nicht vorhandene Home-Assistant-Sensorklasse mehr; der Wert bleibt mit Einheit `rpm` sichtbar.
- Der Options Flow nutzt die von Home Assistant bereitgestellte read-only Eigenschaft `self.config_entry` statt sie selbst zu setzen.
- Die Integration bleibt auf die native gemeinsame Modbus-Unit ausgerichtet; Registerzugriff, Polling und Sensorlogik ändern sich nicht.
- Manifestversion auf `0.4.1` angehoben. Der Start auf dem konkreten Home-Assistant-System muss nach Update weiterhin praktisch bestätigt werden.

## v0.5.0 — Registerkorrekturen, ERS-Eingaben und erste Schreibaktionen

**Voraussetzung:** Schreibfunktionen bleiben standardmäßig ausgeschaltet und erscheinen nur nach Aktivierung der Opt-in-Option. Alle neu freigegebenen Schreibwerte müssen am konkreten Regler- und Firmwarestand einzeln geprüft werden.

- Register 364 (S135-BT77) behält die dokumentierte Temperatur-Skalierung durch 10. Der Rohwert `-32768` wird jetzt als ungültig behandelt und nicht mehr als `-3276,8 °C` angezeigt. Er ist ein nicht verfügbarer Sentinel; ein anderer Faktor wäre keine sinnvolle Korrektur. Ein vorhandener S135 muss separat bestätigt werden.
- VVM S320: Register 26 erscheint als Raumtemperatur, 37 als gedämpfte Außentemperatur und 72 als BT63-Zusatzheizungstemperatur. Matrixzeile 24 beschreibt BT63 als Temperaturfühler, nicht als 0/1-Zustand.
- Zusatzheizung: Register 1025 zeigt die aufsummierte Laufzeit in Stunden. Register 1029 wird als Rohwert der Zusatzheizungsstufen gezeigt; ein abgeleiteter Status ist „aktiv“, wenn mindestens eine Stufe anliegt. Die genaue Zuordnung auf der installierten Firmware bleibt live zu bestätigen.
- „Komponenten-Unterzähler“ 2408 heißt jetzt „Inneneinheit Unterzähler“. Die vom Nutzer bestätigte elektrische Leistung 2305 ist dem Gerät F2050-6 zugeordnet; der gemeldete unplausible Wert bleibt als offener Skalierungs-/Quellenpunkt gekennzeichnet.
- Register 141 wird gemäß Live-Test als Verdichterstatus auf F2050-6 angezeigt (0=Aus, 1=An), nicht als Frequenz. Die frühere Hz-Interpretation entfällt.
- „Mehr Brauchwasser“ ist eine Taste. Ein Tastendruck schreibt genau einmal den Wert 1. Es wird kein Rücksetzschreiben gesendet; die Anlage soll nach der eingestellten Zeit selbst zurücksetzen. Die Taste ist nur bei aktivierten Schreibfunktionen verfügbar.
- PV-Einfluss für Heizung und Brauchwasser bleibt als 0/1-Schalter umgesetzt.
- ERS10-400: Ventilationsmodus 104 zeigt die live bestätigten Zustände Normal und Stufe 1–4. Abluft- und Zuluftventilatoren heißen jetzt „Leistung Abluftventilator“ bzw. „Leistung Zuluftventilator“.
- ERS-Sollwerte für Normalbetrieb und Stufen 1–4 sowie die minimale Fortlufttemperatur erscheinen als Eingabefelder im Box-Modus. Das Filterintervall ist ein Eingabefeld in Monaten (1–24, Vorgabewert 3). Die Bypasstemperatur 1044 bleibt auf Wunsch read-only.
- Neuer Sensor „Wärmerückgewinnung (berechnet)“ schätzt den Wirkungsgrad aus den ERS-Temperaturen von Zu-, Ab- und Außenluft. Bypass, Nachheizung und Sensorlage können den Schätzwert beeinflussen.
- Register 1575 und 1577 werden als kumulierte Wärmeenergie für Warmwasser bzw. Heizung angeboten. Register 2180 heißt „Gesamtenergie EME20“; NIBE ordnet es der Solar-PV/EME20-Gruppe zu, daher ist es kein bestätigter elektrischer Gesamtverbrauch.
- NIBEs Leistungsaufnahme 2166 (W, Verdichter und Zusatzheizung) wird zusätzlich angezeigt. „Thermische Energie seit Integration“, „Elektrische Energie seit Integration“ und „COP Langzeit (seit Integration)“ werden aus den Wärmezähleränderungen 1575/1577 und der trapezförmig integrierten Leistung 2166 berechnet. Messpausen über zwei Minuten fließen in keine der beiden Summen ein; der Wert beginnt bei der ersten gültigen Messung und ist kein Lebenszeit-COP.
- Register 2305 bleibt als „Elektrische Leistung aktuell“ am F2050-6 sichtbar, aber der live gemeldete Wert war unplausibel. „COP aktuell (vorläufig)“ bleibt deshalb separat gekennzeichnet.
- Versionsnummer auf `0.5.0` angehoben.

## Geplante nächste Schritte

Die offenen Punkte sind einzeln mit Prüfschritten und Feldern für Messergebnisse in [KNOWN_ISSUES.md](KNOWN_ISSUES.md) beschrieben.
