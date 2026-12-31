# Prüfplan und bekannte Einschränkungen für v0.6.0

Eine abgehakte Prüfung bezieht sich auf die bisher gemeldeten Beobachtungen an der Kombination VVM S320, F2050-6 und ERS10-400. Die neuen Funktionen wurden nur mit simulierten Registerwerten geprüft. Ein erfolgreicher Modbus-Rücklesevorgang allein belegt noch keine Wirkung an der Anlage.

## Zuerst nach dem Update

- [ ] **KI-19 · Installation prüfen** – Nach dem Neustart Version 0.6.0, drei Gerätekarten und die Protokolle kontrollieren. Bei alten Namen zunächst prüfen, ob Home Assistant einen eigenen Anzeigenamen gespeichert hat. Frühere Entitäten können noch als nicht mehr bereitgestellt erscheinen. Vor einer Bereinigung ihre Verwendung in Automationen und Dashboards prüfen.
- [ ] **KI-21 · Geräte getrennt freigeben** – Den übernommenen Zustand beider Schalter „Schreiben und Lesen“ prüfen. Bei bisher aktiver gemeinsamer Freigabe starten beide aktiv. Einzeln umschalten und mit den Checkboxen in den Optionen vergleichen. Bei alleiniger ERS-Freigabe dürfen nur ERS-Bedienelemente erscheinen, bei alleiniger VVM-Freigabe nur VVM-Bedienelemente. Messwerte und lokale Laufzeitkorrektur müssen in beiden Fällen weiter funktionieren. Nach Neustart die Einstellungen erneut kontrollieren.
- [ ] **KI-08 · Verdichterstatus I141** – Bei stehendem und laufendem Verdichter zeitgleich I141 `raw_value`, I1484, I1803 und die Anzeige des Reglers erfassen. Der bisherige Faktorfehler ist behoben. Rohwert 100 entsprach früher der Anzeige 1. Rohwerte 1 und 100 schalten den Status ein. NIBE bezeichnet die Quelle als Frequenzgrenze. Falls sie im Stillstand aktiv bleibt, ist die Quelle ungeeignet. Bis zur Klärung keine Regelung darauf stützen.
- [ ] **KI-14 · Filteralarm** – Bei der nächsten tatsächlichen Filtermeldung die Alarmnummer am Regler und die Diagnosewerte I1975 und I1976 vor und nach der regulären Wartung erfassen. Prüfen, ob Code 222 erscheint und wieder verschwindet. Ein Treffer ergibt „Filterwechsel“ mit `status_code = 1`. Zwei gültige Werte ohne Treffer ergeben 0. Andere Alarme können den Hinweis verdecken. H119 ist ausschließlich das Intervall.
- [ ] **KI-22 · Gesamtzähler** – Die vorhandenen kWh-Stände von I3821 und I3823 mit der NIBE-Energieübersicht am selben Zeitpunkt vergleichen. Nach Heiz- und Warmwasserbetrieb erneut ablesen. Die Zuordnung zu den Komponenten, der Start des Erfassungszeitraums und das Verhalten bei einem Firmwarewechsel sind offen. Bei fehlenden Registern die Firmwareversion mit erfassen.

## Laufzeit und Messwerte

- [ ] **KI-17 · Korrekturbetrag bestimmen** – Die Anzahl der Stunden pro dauerhaftem Rücksprung anhand der letzten stabilen Ablesung vor und der ersten stabilen Ablesung nach dem Ereignis bestimmen. Im vorliegenden Verlauf wurde ein Rücksprung kurz darauf wieder aufgeholt. Solche Doppelerfassungen weglassen. Firmwareupdate und Zählerneustart sind getrennt zu belegen. Prüfen, ob auch die Starts zurückgesetzt wurden.
- [ ] **KI-23 · Korrektur speichern** – Insgesamt fehlende Stunden im Feld „Korrektur Verdichterbetriebszeit“ eingeben. Den gleichen Betrag nochmals speichern. Der korrigierte Stand darf sich beim zweiten Speichern nicht erhöhen. Nach dem Neustart und nach einer Optionsänderung gegenprüfen. 0 hebt den Zuschlag auf. Originalzähler und historische Daten bleiben unverändert.
- [ ] **KI-24 · Mittlere Laufzeit** – Korrigierte Stunden × 60 ÷ Starts mit der angezeigten Minutenzahl vergleichen. Unterschiedliche Zählzeiträume verfälschen den Mittelwert. Bei 0 Starts ist der Wert nicht verfügbar.
- [ ] **KI-15 · Ventilator I1968** – Werte bei Stillstand, Verdichterstart, gleichmäßiger Last und Abtauung protokollieren. Gleichzeitig die sichtbare Lüfterbewegung und eine etwaige Regleranzeige erfassen. Werte bis 7 sind beobachtet. Stufenzahl und Zuordnung zu Drehzahl oder Prozent bleiben offen.
- [ ] **KI-25 · Hydraulik** – BF1 (I40) in L/min, Vorlauftemperatur Soll (I1017) in °C und GP1 (I1102) in % bei mindestens zwei Betriebszuständen mit dem Regler vergleichen. Die gemeldeten 30 % sind eine Momentaufnahme. Bei Abweichungen zwischen Hauptgerät und Wärmepumpe die zweite Quelle I1636 getrennt bewerten.
- [ ] **KI-10 · Zusatzheizung** – I1029 bei regulär auftretenden Zuständen 0, 1, 2 ablesen. Die Anzeige muss Aus, Stufe 1, Stufe 2 entsprechen. Weitere Codes mit Rohwert festhalten. Die Veränderung der Gesamtbetriebszeit I1025 nach einem längeren Einsatz prüfen.
- [ ] **KI-09 · Raum und Außenluft** – Bei vorhandenem Raumfühler I26 mit dem angezeigten Raumwert und I37 mit dem Mittelwert von BT1 abgleichen.
- [ ] **KI-04 · Langzeit-COP** – I1575, I1577 und die Leistung I2166 über einen gemeinsamen Zeitraum erfassen. Lücken über 120 Sekunden sowie Zählerrückgänge auslassen. Unterschiede zu den direkt ausgelesenen Gesamtzählern sind bei unterschiedlichen Zeiträumen zu erwarten.
- [ ] **KI-18 · Pumpenmodi** – H783 und H799 nur ablesen. Die Zuordnung der automatischen und manuellen Betriebsarten zum VVM-Firmwarestand ist noch offen.

## Bedienung am Regler gegenprüfen

Einstellungen nur einzeln und bei Bedarf verändern. Vorherigen Wert und Zeitpunkt festhalten. Bei fehlender Bestätigung zuerst am Regler nachsehen, ob der Befehl bereits angekommen ist.

- [ ] **KI-26 · Ventilationsstufe** – Nach ERS-Freigabe den aktuellen Modus mit dem Auswahlfeld vergleichen. Bei einem regulären Wechsel prüfen, ob H104, der angezeigte Modus, das Regler-Menü 1.2.1 und die Lüfterleistungen zusammenpassen. Eine automatische Rückkehr auf Normal mit Uhrzeit dokumentieren.
- [ ] **KI-11 · ERS-Eingaben** – Die vorhandenen Sollwerte für Normal und Stufen 1 bis 4, Mindestfortlufttemperatur und Filterintervall prüfen. H119 soll die aktuelle Monatszahl anzeigen. H1044 bleibt eine Anzeige. Änderungen am Regler separat bestätigen.
- [ ] **KI-12 · Mehr Brauchwasser** – H225 mit der gewünschten Dauer vergleichen. Bei einer regulären Aktivierung den separaten Status I1078 beobachten. Bei Ablauf sollte er von 1 auf 0 wechseln. H697 erhält pro Tastendruck einmal die 1. Der Regler übernimmt die Rückstellung.
- [ ] **KI-13 · PV-Schalter** – Bei vorhandenem PV-Modul die beiden Einstellungen H1069 und H1070 unabhängig mit dem Regler vergleichen. Die Einstellung und ein tatsächlich vorhandener PV-Überschuss sind verschiedene Zustände.
- [ ] **KI-20 · Thermostat zurückgestellt** – Referenztemperatur und bestätigter Heizausgang fehlen. Bis zur Entscheidung bleibt die Anlagensteuerung über einen Generic Thermostat deaktiviert.

## Erledigte Punkte und bewusste Einschränkungen

- [x] **KI-01** – S135-BT77 (I364) entfällt nach ergebnisloser Skalierungsprüfung. I556, I557 und I1974 lieferten trotz Betrieb dauerhaft 0 und wurden ebenfalls entfernt.
- [x] **KI-02 / KI-05 / KI-16** – Der aktuelle COP wurde als korrekt gemeldet. Die Berechnung verwendet I1806 und I2305. Der bestätigte Unterzähler I2408 wird nicht hinzuaddiert.
- [x] **KI-03** – I2180 ist der EME20-Gruppe zugeordnet. Die beiden neuen Gesamtzähler werden getrennt geprüft.
- [x] **KI-06** – ERS-Temperaturen, Lüfterwerte und Wärmerückgewinnung sind im Betrieb plausibel. Bypass und Nachheizung beeinflussen den Schätzwert.
- [x] **KI-07** – I72 ist der BT63-Temperaturwert. Die Stufenanzeige verwendet I1029.
- [x] **Bestätigte Sensoren** – Gradminuten, Taupunkttemperatur, angeforderte Verdichterfrequenz, Abtauung, Kondensatordruck, Verdichterstunden und Starts sind regulär sichtbar. Die Stundenquelle ist bestätigt. Die historische Korrektur bleibt individuell.
- [x] **Frühere Entfernungen** – I301, I302, I551, I1481, I1802 und I1902 sind weiter außer Betrieb.

## Messprotokoll zum Kopieren

| Feld | Eintrag |
| --- | --- |
| Prüfnummer, Datum und Uhrzeit | |
| Modell, Firmware und Integrationsversion | |
| Betriebszustand, Menü und Geräteanzeige mit Einheit | |
| Entität, angezeigter Wert und Einheit | |
| Registertyp und Adresse | |
| Rohwörter, Rohwert, Divisor und Wortreihenfolge | |
| Vorheriger Zustand und Folgemessung | |
| Ergebnis und nächster Schritt | |

Die [Registerübersicht](registeruebersicht.md) erläutert die Quellen und die [Matrix](registermatrix.csv) enthält die einzelnen Prüfvermerke.
