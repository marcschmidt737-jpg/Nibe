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

## v0.6.0 — Getrennte Schreibfreigaben, Verdichterlaufzeit und Energiezähler

### Bedienung und Update

- VVM S320 und ERS10-400 haben jeweils einen eigenen Schalter „Schreiben und Lesen“. In den Integrationsoptionen gibt es zwei entsprechende Kontrollkästchen. Änderungen gelten je Gerät und lösen selbst keinen Schreibbefehl aus.
- Bei neuen Einträgen sind beide Freigaben aus. Beim Update greift für jedes Gerät zunächst die bisherige gemeinsame Einstellung. Wer Schreibzugriff freigegeben hatte, sollte beide Schalter prüfen.
- Die Integration prüft Gerätezuordnung und Wertebereich vor jedem Schreiben. „Mehr Brauchwasser“ lässt ausschließlich den einmaligen Wert 1 zu. Ein fehlgeschlagenes Rücklesen löst keine Wiederholung aus.

### F2050-6

- „COP aktuell“ verliert nach der Praxisbestätigung den Zusatz „vorläufig“. Taupunkttemperatur, angeforderte Verdichterfrequenz, Abtauung, Kondensatordruck, Verdichterbetriebszeit und Starts bleiben auch bei ausgeblendeter Diagnose sichtbar.
- Beim Wechsel von der Frequenzanzeige zum Verdichterstatus in v0.5.0 ging Faktor 100 verloren. Der frühere Anzeigewert 1 kann dem Rohwert 100 entsprechen. Der Status versteht jetzt 0 als Aus sowie 100 und 1 als An. Weitere Codes bleiben unbekannt. Die Zuordnung zum tatsächlichen Verdichterlauf ist noch zu prüfen.
- Die Eingabe „Korrektur Verdichterbetriebszeit“ speichert einmalig die insgesamt fehlenden Stunden in Home Assistant. Sie ersetzt einen früheren Korrekturwert. „Verdichterbetriebszeit korrigiert“ addiert ihn zu I1491. Die durchschnittliche Laufzeit pro Verdichterstart verwendet die korrigierten Stunden und I1489. Es gibt keine automatische Übernahme von Rücksprüngen aus Verlaufsdateien.
- „Gesamtproduktion“ und „Gesamtverbrauch“ zeigen die bestehenden kWh-Zähler I3821 und I3823. Die bisherigen Werte seit Integrationsbeginn laufen getrennt weiter.
- I556, I557 und I1974 entfielen nach dauerhaftem Nullwert. I1968 bleibt als „Ventilatorstufe (Rohwert)“ in der Diagnose. Die beobachteten Werte bis 7 haben keine gesicherte Umrechnung in U/min.

### VVM S320

- Neu sind Volumenstrom BF1 in L/min, Vorlauftemperatur Soll, Drehzahl GP1 in Prozent und der unabhängige Status „Mehr Brauchwasser“. Gradminuten erscheinen unter Sensoren.
- „Zusatzheizung Status“ zeigt Aus, Stufe 1 oder Stufe 2. Die separate Anzeige „Zusatzheizung aktiv“ bleibt erhalten.
- Der nicht verfügbare S135-Eintrittsluftfühler BT77 entfällt. Für den Rohwert −32768 ergab die Gegenprüfung keine sinnvolle Temperaturskalierung.

### ERS10-400

- Die Anzeige des Ventilationsmodus bleibt erhalten. Nach Freigabe bietet „Ventilationsstufe“ Normal und Stufe 1 bis 4 über H104 an. Die Temperaturwerte, Ventilatorwerte und berechnete Wärmerückgewinnung wurden im Betrieb als plausibel bestätigt.
- „Alarm Filterwechsel“ wertet versuchsweise den allgemeinen Filtercode 222 in I1975 und I1976 aus. Beide Alarmnummern stehen als Diagnose am Regler bereit. Ein echter Filteralarm muss die Zuordnung noch bestätigen.

### Dokumentation

- Die README ist vollständig auf Englisch. Registerübersicht, Architektur, Prüfliste und Matrix sind auf v0.6.0 abgestimmt. Das ergänzte Register I2166 steht am Ende der Matrix, sodass die 893 ursprünglichen Zeilen wieder zum Export passen.

## v0.7.0 — Laufzeiten, Langzeit-COP und abgeschlossene ERS-Bedienung

### Hinweise zum Update

- Die ERS10-400 lässt die vorgesehenen Eingaben dauerhaft zu, auch bei bisher deaktivierter Schreibfreigabe. Die VVM S320 behält ihren eigenen Schalter. Durch das Update selbst wird kein Register geschrieben.
- Die direkte Stundeneingabe auf der F2050-6 ist durch einen Bestätigungsdialog in den NIBE-Optionen ersetzt. Ein bereits gespeicherter Korrekturbetrag bleibt erhalten.
- Die durchschnittliche Laufzeit wechselt von einer Zahl in Minuten zu einer Anzeige in Stunden und Minuten. Automationen können die Zahl aus dem Attribut `average_minutes` verwenden. Die entfernten Entitäten und ERS-Diagnosekopien werden anhand ihrer IDs aus der Registry dieses Eintrags entfernt.
- Das NIBE-Logo steht am Anfang der englischen README, die auch als Detailseite im Marketplace und in HACS dient. Das quadratische Integrationssymbol bleibt im Brand-Ordner.

### F2050-6

- Die erzeugte Wärmemenge für Heizung und Warmwasser sowie der stündliche Verbrauch beider Betriebsarten wechseln von der VVM auf die Außengerätekarte.
- „COP Langzeit“ wechselt ebenfalls zur F2050-6. Die Integration teilt den vorhandenen Zählerstand Gesamtproduktion I3821 durch Gesamtverbrauch I3823. Bei fehlenden Werten oder null Verbrauch bleibt der Sensor nicht verfügbar. Die Berechnung ab Installationszeitpunkt entfällt.
- Die Stundenkorrektur zeigt nach OK den eingegebenen Betrag. „Ja“ ersetzt den bisherigen Zuschlag und „Abbrechen“ verwirft den Entwurf. Das Eingabefeld ist danach leer. Die Korrektur bleibt lokal.
- „Ø Verdichterlaufzeit“ und „Ø Verdichterlaufzeit heute“ zeigen die durchschnittliche Laufzeit pro Start in `h:mm`. Der tägliche Mittelwert verwendet beide Betriebsarten gemeinsam und übersteht Neustarts. Grundlage sind die unveränderten Zählerdifferenzen seit dem ersten gültigen Messpaar des lokalen Tages.
- „Verdichterstatus“ behält die frühere Umrechnung in Hz bei. 0 bedeutet Aus und 1 An. Wenn I141 keine eindeutige Aussage liefert, zieht die Integration die aktuelle Verdichterfrequenz I1803 heran. Das Attribut `status_register` zeigt die verwendete Quelle.

### VVM S320

- „Umschaltventil“ zeigt Heizung oder Brauchwasser. „Inneneinheit Unterzähler“ ist ebenfalls als regulärer Sensor bestätigt.
- „Gesamtenergie EME20“ wechselt in die Diagnose. Das Register gehört zur PV-Anbindung. Die Zuordnung zum Eigenverbrauch der Wärmepumpe ist offen.
- Die nicht verfügbaren Energiezähler seit Integrationsbeginn, die Leistungsaufnahme I2166, BT63, die zusätzliche Stufenanzeige sowie die beiden stündlichen Zusatzheizungsverbräuche entfallen. „Zusatzheizung aktiv“ bleibt erhalten.

### ERS10-400

- Zugriffsschalter, Freigabeoption und doppelte Diagnoseanzeigen entfallen. Sollwerte und Filterintervall lassen sich direkt bearbeiten. H1043 für die minimale Fortlufttemperatur ist vollständig entfernt. Die Bypasstemperatur H1044 bleibt als regulärer, nur lesbarer Sensor sichtbar.

## v0.8.0 — Heizkurve, Warmwasser und Filterwechsel

### Hinweise zum Update

- Die VVM-Bedienelemente stehen nach dem Update auch dann bereit, wenn „Schreiben und Lesen“ bisher ausgeschaltet war. Der Freigabeschalter und die zugehörige Option entfallen. Installation, Neustart und Abfragen senden keine Befehle an die Heizung.
- Die bisherigen Sensoren für Heizkurve und Parallelverschiebung werden durch Zahleneingaben ersetzt. Automationen und Dashboards, die auf die alten Sensoren oder das Eingabefeld für die Brauchwasserdauer zugreifen, müssen angepasst werden. Die lokale Stundenkorrektur bleibt erhalten.

### VVM S320

- „Heizkurve“ akzeptiert 0 bis 15 und „Heizkurve Offset“ −10 bis +10. Die Bildentität zeigt Außenlufttemperatur, Vorlauf-Sollwert des Reglers und die Verschiebung der Linie. Bei Kurve 0 liest sie sieben eigene Punkte. Die Werkskurven 1 bis 15 sind als Näherung markiert. Die README enthält eine Bildkarte zum Einfügen.
- Die beiden PV-Schalter und der Taster für mehr Brauchwasser sind dauerhaft verfügbar. Der Taster sendet pro Druck einmal 1. „Mehr Brauchwasser Restdauer“ zeigt unter Diagnose die verbleibenden Minuten mit einem Timersymbol oder „Inaktiv“ an. H225 kann nicht mehr beschrieben werden.
- „Warmwasserkomfort“ zeigt im Sensor und in der Auswahl Niedrig, Mittel, Hoch und Smart Control an. Der Reglerwert 4 bleibt beim Wechsel an der Anlage sichtbar. Eine Einstellung 3 wird nicht angeboten.
- „BT5 Brauchwasserstart“ und „Frostschutz Status“ kommen als lesbare Sensoren hinzu. „BF1 Volumenstromsensor“ zeigt eine Nachkommastelle. Der Unterzähler heißt „Elektrische Leistung Inneneinheit aktuell“.
- Die Diagnosewerte für die Betriebsmodi beider Umwälzpumpen sowie die zusätzlichen Rohwerte H694 und I1129 entfallen.

### F2050-6

- Die Namen der fünf Kältekreissensoren beginnen mit BT12, BT14, BT15, BT16 oder BP4. „Verdichter Frequenz aktuell“ und „Verdichter Frequenz angefordert“ sowie „Aktuelle elektrische Leistung“ und „Aktuelle thermische Leistung“ stehen beim Sortieren jeweils zusammen.
- Die bisherigen stündlichen Wärmemengen, ihr Gesamtwert, die beiden Wärmemengenzähler und beide stündlichen Verbrauchswerte beginnen mit „Energy log - “. Der anhand der Betreiberhistorie zugeordnete PV-Wärmemengenzähler I2180 wechselt von der VVM-Diagnose auf die F2050-6 und heißt „Energy Log - Energie durch PV erzeugt“. Alle acht Anzeigen verwenden ein Blitzsymbol.
- „Ventilatorstufe“ erscheint als Sensor in Prozent mit 10 % pro Stufe. „Verdichterstatus Detail“ zeigt unter Diagnose Standby (20), Abtauung (40) und Heizbetrieb (60).
- „Verdichter Laufzeit Ø“ und „Verdichter Laufzeit heute Ø“ zeigen Stunden und Minuten als `1h 15min` bzw. `1h 00min`. Die Berechnung und das Zahlenattribut `average_minutes` bleiben erhalten.

### ERS10-400

- Alle bisherigen Funktionen einschließlich der Lüftungsstufen sind vom Betreiber getestet und freigegeben.
- Der neue Taster „Alarm Filterwechsel zurücksetzen“ bietet die Aktion „Drücken“ bei alleiniger Meldung 222. Da H22 ein allgemeiner Alarmreset ist, liest die Integration I1975 und I1976 vor jedem der beiden Schritte erneut. Eine fehlende oder abweichende Rückmeldung sperrt den Vorgang. Das Filterintervall bleibt unverändert. Die Wirkung des Tasters muss beim nächsten Filterwechsel an der Anlage geprüft werden.

## v0.9.0 — Raumthermostat, Boiler und Lüftungsanlage

### VVM S320

- Der neue Raumthermostat zeigt die bestätigte Raumtemperatur BT50. „Auto“ verwendet die Heizkurve ohne Raumeinfluss. „Heizen“ aktiviert den Raumeinfluss über H202 und ermöglicht den Sollwert über H206 von 5,0 bis 30,0 °C. Die Wirkung beider Einstellungen am Regler steht zur Prüfung aus.
- „Aus“ ist auf Wunsch bis zur Prüfung des manuellen Anlagenbetriebs gesperrt. Die Thermostattribute zeigen H181, H237 und H2743 zum Vergleich. Keines dieser Register ist schreibbar. Auch der Raumfühlerfaktor H210 bleibt unverändert.
- Der Brauchwasserspeicher erscheint in Home Assistant als Boiler. BT7 liefert die Temperatur oben im Speicher. Die Auswahl Niedrig, Mittel, Hoch oder Smart Control verwendet H56 und bleibt mit dem bestehenden Auswahlfeld synchron.
- Die beiden bisherigen NAT-Sensoren wechseln in die Konfiguration. NAT lässt −40,0 bis +20,0 °C zu, Delta T NAT 1,0 bis 25,0 °C. Beide Eingaben haben eine Nachkommastelle. Referenzen auf die bisherigen Sensoren in Dashboards und Automationen bitte auf die neuen Zahlenfelder umstellen.
- BT1 steht vor Außentemperatur und gedämpfter Außentemperatur. BT2, BT3, BT50, BT6 und BT7 stehen vor Vorlauf, Rücklauf, Raumtemperatur, Brauchwasser Ladung und Brauchwasser Oben. Der Binärsensor „Zusatzheizung aktiv“ zeigt „nein“ und „ja“ an. Bestehende Automationen behalten die Zustände `off` und `on`.
- „Mehr Brauchwasser Restdauer“ ist als regulärer Sensor bestätigt. Die Diagnosekopien beider PV-Schalter und des Brauchwassertasters entfallen. Der Status für mehr Brauchwasser bleibt erhalten. Der Betreiber hat die Heizkurvengrafik als plausibel bestätigt.

### ERS10-400

- Die neue Klimaentität „Lüftungsanlage“ bietet die Lüfterprofile Normal und Stufe 1 bis 4. Das bestehende Auswahlfeld bleibt erhalten. Beide verwenden H104. Die Klimaentität zeigt die Ablufttemperatur an.
- BT20, BT21, BT22 und BT23 kennzeichnen Abluft, Fortluft, Zuluft und Außenluft. Die Bypasstemperatur erhält die Registerkennung H1044, da der Einstellwert keinen eigenen Temperaturfühler besitzt. „Wärmerückgewinnung“ behält ihre bisherige Berechnung.

### F2050

- Aus „NIBE F2050-6“ wird „NIBE F2050“. Die bisherige Gerätekennung bleibt bestehen. „Energy log - Energie durch PV erzeugt“ folgt der einheitlichen Schreibweise.
- „Verdichterstatus Detail“ wurde bestätigt und von der Diagnose zu den regulären Sensoren verschoben.

### Prüfung

- Die automatisierten Prüfungen umfassen jetzt auch die NAT-Eingaben, das Sperren nicht freigegebener Betriebsarten, den fehlenden Raumfühler, die vier Boilerprogramme und alle fünf Lüftungsprofile. Der [Prüfplan](KNOWN_ISSUES.md) enthält die ausstehenden Vergleiche an der Anlage.

## Projektregeln ab v0.9.0

- Zu diesem Zeitpunkt war für den Testbetrieb eine persönliche Einladung erforderlich. Ab v1.0.0-rc.2 gelten öffentliche [Testbedingungen](LICENSE). Vorschläge und Pull Requests sind willkommen. Die Projektpflege bleibt beim Inhaber.
- Bis zum ausdrücklich freigegebenen Release Candidate steigt ausschließlich die letzte Stelle der Version 0.9.x.

## v0.9.1 — Raumregelung, Brauchwassertemperaturen und Zuluft

### VVM S320

- „Raumtemperatur Soll“ zeigt den gelesenen Wert H206 auch in Auto. Änderungen über Thermostat und Zahlenfeld sind bei aktivem Raumeinfluss von 16,0 bis 25,0 °C möglich. Die Integration liest H202 vor dem Schreiben erneut. Ein Temperaturbefehl schaltet den Modus nicht um. Die Diagnose zeigt „Raumeinfluss aktiv“ und „Raumeinfluss Faktor“.
- Die Geräteansicht zeigt im gesperrten Zustand ein Schloss. Die [optionale Dashboard-Karte](README.md#raumthermostat) zeigt das Feld in Auto ausgegraut an.
- Sechs Eingabefelder für Start und Stopp der Brauchwasserstufen Niedrig, Normal und Hoch zeigen die gelesenen Temperaturen. Bei einer Änderung prüft die Integration die Nachbarwerte und liest den geschriebenen Wert zurück. Der [Prüfplan](KNOWN_ISSUES.md) enthält die noch offenen Grenzfälle.
- „Mehr Brauchwasser“ steht unter Steuerung. BT1, BT2, BT3, BT5, GP1, beide NAT-Felder und die aktuelle elektrische Leistung der Inneneinheit haben die neuen Anzeigenamen. „BT2/BT3 Spreizung“ zeigt den vorzeichenrichtigen Unterschied zwischen Vor- und Rücklauf.
- „Alarm“ zeigt bei 0 „nein“, bei 221 „Niederdruckalarm (221)“ und sonst die gemeldete Nummer. Die Diagnose enthält den GP6-Status I2128 zur Prüfung der möglichen Drehzahlanzeige.

### ERS10-400

- Die Klimaentität zeigt die Zuluft nach dem Wärmetauscher (BT22). BT20 bleibt für die Wärmerückgewinnung erhalten. „Alarm Filterwechsel“ erhält das Attribut `Wartung`.
- „Bypasstemperatur“ ersetzt den H1044-Sensor durch ein Eingabefeld unter Konfiguration. Der Bereich beträgt 2 bis 10 °C. Vorhandene Verweise auf den Sensor müssen auf die neue Zahleneingabe umgestellt werden.

### F2050

- „COP aktuell“ zeigt bei Null „inaktiv“. Fehlerhafte Eingänge bleiben unverfügbar. Für Vorlagen liefert `cop_numeric` den berechneten Wert oder null. Die gemischte Anzeige liefert keine neuen numerischen Langzeitstatistiken. „COP Langzeit“ bleibt unverändert.
- „Abtauung Detail“ unterscheidet inaktiv, aktive und passive Abtauung. Der Binärsensor bleibt erhalten. Bei Alarm und Abtauung steht der ursprüngliche Code in `raw_value`.
- Die Diagnose enthält die Rohwerte für Wärmepumpentyp und Verdichtergröße. Eine Zuordnung zur Geräteleistung in kW steht noch aus.

## v0.9.2 — Geräteinformationen, ganze Brauchwassergrade und ERS-Nutzungsphase

### ERS10-400

- Alle Werte, Sensoren und Eingabefelder sind laut Betreiber geprüft und verifiziert. Die ERS erreicht als einzelnes Modul den RC-Stand und geht in die Nutzungsphase. Bedienung und Schutzbedingungen bleiben unverändert. Die Gesamtintegration bleibt in der Reihe 0.9.x.

### F2050

- Der Gerätename „NIBE F2050“ und die Gerätekennung bleiben erhalten. Beim Einrichten und Neuladen liest die Integration die Verdichtergröße I1453. Die bestätigte 6 ergibt „F2050-6“. Für die 10 ist „F2050-10“ vorgesehen. Andere Größen lassen das Modell ohne Zusatz.
- I1452 ergänzt bei Rohwert 21 die Geräteart „Luft-Wasser-Wärmepumpe“. Der Hersteller lautet „NIBE Energy Systems“. Die alte Typ-Entität entfällt. Wer sie in Automationen verwendet, sollte diese Verweise entfernen. Die Verdichtergröße bleibt in der Diagnose.
- Die Praxisprüfung von „Abtauung Detail“ ist offen. Der bestätigte binäre Abtaustatus bleibt unverändert.

### VVM S320

- Alle sechs geprüften Brauchwasserfelder akzeptieren neue Werte in ganzen Grad. Automationen müssen ebenfalls ganze Grad übergeben. Die Integration liest vorhandene Zehntelgrade unverändert und rundet ausschließlich die zulässigen Eingabegrenzen nach innen. Bei 42 °C Stopp Niedrig ist der erste mögliche normale Stopp 44 °C.
- „Raumeinfluss aktiv“ erscheint unter den regulären Sensoren. Die Werte lauten „nein“ und „ja“. Der Faktor bleibt in der Diagnose. Die Umschaltung erfolgt weiterhin über den Thermostat.
- I2128 bleibt auf dieser Anlage ohne Messwert. Die erneute Prüfung hat keinen weiteren belegten GP6-Status für die VVM ergeben. Die [Registerübersicht](registeruebersicht.md) grenzt die übrigen GP6-Einträge ab.

## v1.0.0-rc.1 — Erster Release Candidate für alle drei Geräte

Die F2050 und die VVM S320 erreichen wie die ERS10-400 den RC-Status. Die stabile Version 1.0.0 bleibt einer gesonderten Freigabe vorbehalten. Die bisherigen Testbedingungen gelten weiter.

### Geräteinformationen

- Alle drei Geräte zeigen „Nibe Energy Systems“ als Hersteller. Gerätenamen und bestehende Gerätekennungen bleiben unverändert.
- Beim Neuladen ergänzt die Integration den Modelltext der ERS10-400 um „Kontrollierte Wohnraumlüftung“ und den der VVM S320 um „Inneneinheit Hydraulikmodul“.

### F2050

- Aus „Verdichtergröße (EB101) Rohwert“ wird „Verdichterleistung thermisch“. Die Diagnose zeigt für die F2050-6 die Nennleistung 6 kW. Für die F2050-10 sind 10 kW hinterlegt. Bei unbekannten Größen bleibt die Leistung unbekannt. „Aktuelle thermische Leistung“ bleibt der separate Live-Messwert.
- Die Praxisprüfung der Abtaudetails bleibt offen.

### VVM S320

- „Raumeinfluss Faktor“ wechselt von der Diagnose in die Konfiguration. Die Zahleneingabe zeigt H210 mit einer Nachkommastelle und akzeptiert 0,0 bis 6,0 in Schritten von 0,1. Die Integration liest den Wert nach dem Schreiben zurück. Die Einstellung ändert weder den Thermostatmodus noch die Solltemperatur.
- Bestehende Dashboards und Automationen für den bisherigen H210-Sensor müssen auf die neue Zahleneingabe umgestellt werden.
- Der nicht verfügbare GP6-Pumpenstatus entfällt. I2128 wird nicht mehr abgefragt und der bisherige Sensor wird beim Laden entfernt.

## v1.0.0-rc.2 — Öffentlicher Test und Raumtemperatur

### Vor dem Update

- Die Vorabversion ist instabil. Jeder darf die unveränderte Integration auf eigenen Systemen privat und nichtkommerziell testen. Die Einladungspflicht entfällt. [Lizenz](LICENSE) und [Installationsanleitung](README.md#install-or-update) wurden angepasst.
- Automationen, die den Zustand des Zahlenfelds „Raumtemperatur Soll“ auslesen, müssen angepasst werden. Wer die [optionale Karte](docs/nibe-room-target.js) nutzt, ersetzt die Datei und lädt das Dashboard neu.

### VVM S320

- „Raumtemperatur Soll“ zeigt das Symbol `mdi:home-thermometer-outline` und akzeptiert neue Eingaben ohne vorbelegten Wert. H206 entfällt aus dem regulären Leseplan. Nur nach einem Schreibbefehl wird das Register zur Bestätigung gelesen. In Auto und bei fehlendem BT50 ist das Feld deaktiviert.
- Der Wechsel von Heizen auf Auto im HA-Thermostat setzt H206 auf 20 °C zurück. Nach Bestätigung wird der Raumeinfluss abgeschaltet. Bei fehlerhafter Bestätigung zeigt die Integration einen Fehler an. Weder Neustart noch erneute Auswahl von Auto lösen einen Reset aus.
- Die Klimaentität zeigt im Heizmodus den zuletzt bestätigten Sollwert der Sitzung. Direkte Änderungen am Regler werden nicht erfasst.

### Veröffentlichung

- Die README enthält einen Marketplace-Direktlink sowie die manuelle Einrichtung über die Repository-URL. Die [Release-Anleitung](docs/RELEASE.md) enthält einen Textvorschlag für das GitHub-Pre-Release.

## v1.0.0-rc.3 — Thermostatstart, Laufzeiten und Statistik

### VVM S320

- Beim Wechsel von Auto auf Heizen übernimmt der Thermostat die aktuelle BT50-Temperatur als Sollwert. So steht der Regler beim ersten Wechsel bereit. Bei fehlender Messung oder außerhalb von 16 bis 25 °C bricht der Wechsel vor dem Schreiben ab. Die bestätigte Rückstellung auf 20 °C bei Heizen → Auto bleibt erhalten.
- Gradminuten erscheinen ganzzahlig, auch bei negativen Werten kaufmännisch gerundet. Der ungerundete Wert bleibt als Attribut erhalten. „Alarm ohne Modulbezug“ ist ein regulärer Sensor. 0 bedeutet „nein“, andere Codes bleiben als Nummer sichtbar.

### F2050

- „COP aktuell“ erhält die Zustandsklasse `measurement`. Im Stillstand steht „inaktiv“ im Attribut `status_text`. Wer bislang den Zustand auf den Text „inaktiv“ geprüft hat, muss die Automation entsprechend ändern. Die [Statistikprüfung](registeruebersicht.md#zustandsklassen) beschreibt die weiteren Sensoren.
- „Verdichter Laufzeit gesamt Brauchwasser“ liest die Stunden aus I1493. I1491 heißt „Verdichter Laufzeit gesamt“. Die lokale Korrektur fließt ausschließlich in „Verdichter Laufzeit gesamt korrigiert“ und die darauf beruhende Durchschnittsberechnung ein.
- „Verdichter Starts“, „Verdichter Status“ und „Verdichter Status Detail“ sind einheitlich benannt. „Abtauung Detail“ und „Verdichterleistung Werksangabe“ sind bestätigt und unter Sensoren sichtbar.
- Das Energy log umfasst sechs Produktionswerte, zwei Verbrauchswerte sowie Gesamtproduktion und Gesamtverbrauch. Bestehende eindeutige Kennungen bleiben erhalten.

### ERS10-400

- Bei gültigen Alarmdaten ohne Filtermeldung bleibt der Taster verfügbar und zeigt ein Schloss. Ein Tastendruck bei zwei Nullen hat keine Wirkung. Die optionale [Dashboard-Karte](docs/nibe-filter-reset.js) stellt den Taster grau und deaktiviert dar. Die Prüfung vor jedem Reset-Impuls bleibt bestehen.

## v1.0.0-rc.4 — Öffentlicher Test der getrennten Laufzeitkorrekturen

### F2050

- Unter **NIBE → Konfigurieren** folgt direkt auf die bisherige Korrektur der neue Punkt **Korrektur Verdichterbetriebszeit Brauchwasser**.
- Der Sensor „Verdichter Laufzeit gesamt Brauchwasser korrigiert“ zeigt den bestätigten Stundenzähler I1493 plus den lokal gespeicherten Zuschlag. Die Eingabe beginnt bei der ersten Einrichtung mit einem Zuschlag von 0 h. Der Dialog zeigt vor der Übernahme den neuen Betrag an. Erneutes Speichern ersetzt den bisherigen Betrag. Mit 0 wird nur diese Korrektur entfernt.
- Die bisherige Gesamtkorrektur, die beiden Laufzeitmittelwerte und alle Originalzähler bleiben unverändert. Kein zusätzlicher Modbus-Zugriff ist nötig.

### Prüfstand und Kompatibilität

- 24 weitere [Prüfpunkte](KNOWN_ISSUES.md) sind bestätigt. Dazu gehören die Thermostatwechsel, der Boiler, die Hydraulik, PV-Schalter, Zähler, der Langzeit-COP und der Filtertaster. Die zugehörigen Prüfhinweise und Registerangaben wurden aktualisiert. Die manuellen Betriebsarten bleiben schreibgeschützt.
- Die [Kompatibilitätsliste](COMPATIBILITY.md) trennt die getestete Anlage von der simulierten Modellerkennung. Der öffentliche Release Candidate gilt weiterhin als instabil.

## v1.0.0-rc.5 — Letzter geplanter Release Candidate

- Alle drei Geräte erhalten einheitliche Standardsymbole. Wärmeproduktion und Wärmerückgewinnung verwenden Wärmewellen, elektrische Leistung und Verbrauch einen umrandeten Blitz.
- Die ERS unterscheidet Lüftungsgerät, Ventilationsmodus und Lüfterleistung. Beide Leistungssensoren zeigen den Lüfter mit Pfeil nach unten. Der Filtertaster erhält das durchgestrichene Alarmsymbol. Die Sperrbedingungen bleiben bestehen.
- Bei den beiden VVM-Alarmen und der Filtermeldung wechselt das Symbol von einer Kontur zu einer ausgefüllten Leuchte. Ungültige Daten ergeben keine Entwarnung. Der Raumthermostat zeigt eine Heizspirale.
- Die [optionale Dashboard-Karte](README.md#icons-and-dashboard-colors) ergänzt Fühlerfarben und färbt die Abtauung und Alarme abhängig vom Zustand. Bestehende Geräteansichten behalten ihre Theme-Farben.
- Der Betreiber hat die Brauchwasserkorrektur in RC4 bestätigt. Keine Änderungen an Messwerten, Entitätskennungen oder Schreibbefehlen.

## v1.0.0 — Erste stabile Version

Die erste stabile Version übernimmt den getesteten Funktionsstand von RC5 für VVM S320, F2050 und ERS10-400. Die Darstellung der Symbole auf allen drei Geräten ist im Betrieb bestätigt (KI-54). Die [Kompatibilitätsliste](COMPATIBILITY.md) unterscheidet die getestete F2050-6 von der simulierten Modellerkennung der F2050-10.

- Die README führt zuerst durch die [deutsche](README.md#deutsch) und anschließend durch die [englische Anleitung](README.md#english). Sie erklärt die Herkunft der Modbus-Werte und die Aufteilung nach physischen Geräten.
- Der [Raumthermostat](README.md#raumthermostat) schaltet den Raumeinfluss für Heizkreis 1. Auto folgt der Heizkurve. Bei Heizen berücksichtigt die VVM zusätzlich BT50, Raumsollwert und Einflussfaktor. Die Beschreibung unterscheidet diese Korrektur von der Parallelverschiebung der Heizkurve.
- Die PV-Schalter für Heizung und Brauchwasser setzen eine am Hauptgerät konfigurierte PV-Quelle voraus.
- Die [Lizenz](LICENSE) erlaubt nun auch den privaten, nichtkommerziellen Dauerbetrieb der unveränderten Integration. Die übrigen Einschränkungen bleiben bestehen.
- Beim Umstieg von RC5 genügt ein Update mit Neustart. Der bestehende Eintrag, Entitäts-IDs und beide Laufzeitkorrekturen bleiben erhalten. Die Modbus-Abfragen, Schreibbefehle und Berechnungen sind unverändert.

## v1.0.1 — Leistung und Energie im Home-Assistant-Dashboard

- Für die elektrische Gesamtleistung (I2305), die elektrische Leistung der Inneneinheit (I2408) und die thermische Leistung (I1806) sind Geräteklasse `power`, Zustandsklasse `measurement` und Einheit kW jetzt ausdrücklich hinterlegt. Die Werte entsprechen bereits dem Verhalten von v1.0.0.
- Ein neuer Test prüft Klassen, Einheiten, Skalierung und Gerätezuordnung der drei Leistungswerte sowie der Zähler I3821 und I3823 bei ausgeblendeter Diagnose.
- Die [Anleitung](README.md#energie-dashboard) erklärt, wie du die Inneneinheit als Teilverbraucher einrichtest und die erzeugte Wärme separat auswertest. Die Entitäts-IDs und Zählerstände bleiben erhalten.
- [KI-48 und KI-51](KNOWN_ISSUES.md) sind nach Bestätigung durch den Betreiber abgeschlossen.

## v1.0.2 — Störungen der Wohnraumlüftung und MIT-Lizenz

- Die ERS10-400 erhält den Binärsensor „Störung Wohnraumlüftung“. Er zeigt dokumentierte Störungen von ERS 1 aus den zwei vorhandenen Alarmfeldern an und trennt sie von der Filterwartung.
- Das Dashboard ab 0.4.1 kann die erkannten Codes automatisch zuordnen. Zusätzliche Modbus-Abfragen entfallen. Liveprüfung unter [KI-55](KNOWN_ISSUES.md).
- Die [MIT-Lizenz](LICENSE) erlaubt Änderungen und Weitergabe einschließlich kommerzieller Nutzung.
