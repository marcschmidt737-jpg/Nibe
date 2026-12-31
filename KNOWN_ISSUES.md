# Prüfplan und bekannte Einschränkungen für v0.7.0

Eine abgehakte Prüfung bezieht sich auf die bisher gemeldeten Beobachtungen an der Kombination VVM S320, F2050-6 und ERS10-400. Die neuen Funktionen wurden nur mit simulierten Registerwerten geprüft. Ein erfolgreicher Modbus-Rücklesevorgang allein belegt noch keine Wirkung an der Anlage.

## Zuerst nach dem Update

- [ ] **KI-19 · Update** – Version 0.7.0 und Gerätezuordnung prüfen. Auf der F2050-6 die vier verschobenen Energiewerte und „COP Langzeit“ aufrufen. Etwaige eigene Anzeigenamen bleiben erhalten. Automationen mit früheren ERS-Diagnosewerten, der alten Stunden-Eingabe oder dem bisherigen numerischen Durchschnitt prüfen. Für Minuten steht jetzt `average_minutes` bereit.
- [ ] **KI-21 · Schreibrechte nach dem Update** – Auf der VVM muss die bisherige Auswahl „Schreiben und Lesen“ erhalten bleiben. Die ERS hat keine Umschaltung mehr. Das Aktivieren oder Deaktivieren des VVM-Zugriffs darf die ERS-Eingabefelder nicht verändern.
- [ ] **KI-08 · Verdichterstatus** – Im Stillstand und im Betrieb `raw_value`, `scaled_value`, `status_register` und `status_text` mit I1803 und dem Regler vergleichen. I141 ist eine Frequenzgrenze. Bei unklarer Codierung sollte I1803 als Quelle erscheinen. Bis zur Klärung keine Regelung darauf stützen.
- [ ] **KI-14 · Filteralarm** – Bei der nächsten tatsächlichen Filtermeldung die Alarmnummer am Regler und die Diagnosewerte I1975 und I1976 vor und nach der regulären Wartung erfassen. Prüfen, ob Code 222 erscheint und wieder verschwindet. Ein Treffer ergibt „Filterwechsel“ mit `status_code = 1`. Zwei gültige Werte ohne Treffer ergeben 0. Andere Alarme können den Hinweis verdecken. H119 ist ausschließlich das Intervall.
- [ ] **KI-22 · Gesamtzähler** – Die vorhandenen kWh-Stände von I3821 und I3823 mit der NIBE-Energieübersicht am selben Zeitpunkt vergleichen. Nach Heiz- und Warmwasserbetrieb erneut ablesen. Die Zuordnung zu den Komponenten, der Start des Erfassungszeitraums und das Verhalten bei einem Firmwarewechsel sind offen. Bei fehlenden Registern die Firmwareversion mit erfassen.

## Laufzeit und Messwerte

- [x] **KI-17 · Bestehende Korrektur** – Die Addition wurde in der Praxis bestätigt. Der gespeicherte Betrag bleibt erhalten. Bei künftigen Rücksprüngen nur dauerhaft verlorene Stunden einbeziehen und den Stand der Starts gegenprüfen.
- [ ] **KI-23 · Bestätigungsdialog** – Unter NIBE → Konfigurieren → Korrektur Verdichterbetriebszeit den vorhandenen Betrag ablesen. Eine Eingabe mit OK prüfen und abbrechen. Das Feld muss leer sein und der gespeicherte Betrag unverändert bleiben. Den bisherigen Betrag nochmals mit „Ja“ speichern. Beim nächsten Aufruf muss das Feld wieder leer sein. Wiederholtes Speichern darf keine Stunden doppelt addieren.
- [ ] **KI-24 · Ø Verdichterlaufzeit** – Die Berechnung wurde bestätigt. Das neue Format `h:mm` prüfen, etwa `1:30` für 90 Minuten. Beim Tageswert `starts`, `runtime_hours` und `tracking_since` vor und nach einem Neustart vergleichen. Der Tagesdurchschnitt beginnt mit dem ersten gültigen Messpaar des lokalen Tages. Wegen ganzer Betriebsstunden kann er zuerst `0:00` anzeigen. Ohne Starts bleibt er nicht verfügbar.
- [ ] **KI-15 · Ventilator I1968** – Werte bei Stillstand, Verdichterstart, gleichmäßiger Last und Abtauung protokollieren. Gleichzeitig die sichtbare Lüfterbewegung und eine etwaige Regleranzeige erfassen. Werte bis 7 sind beobachtet. Stufenzahl und Zuordnung zu Drehzahl oder Prozent bleiben offen.
- [ ] **KI-25 · Hydraulik** – BF1 (I40) in L/min, Vorlauftemperatur Soll (I1017) in °C und GP1 (I1102) in % bei mindestens zwei Betriebszuständen mit dem Regler vergleichen. Die gemeldeten 30 % sind eine Momentaufnahme. Bei Abweichungen zwischen Hauptgerät und Wärmepumpe die zweite Quelle I1636 getrennt bewerten.
- [ ] **KI-10 · Zusatzheizung** – I1029 bei regulärem Betrieb mit „Zusatzheizung aktiv“ vergleichen. Bei 0 muss der Status aus, bei 1 oder 2 an sein. Es gibt keine zusätzliche Stufenanzeige. Die Veränderung der Gesamtbetriebszeit I1025 nach einem längeren Einsatz prüfen.
- [ ] **KI-09 · Raum und Außenluft** – Bei vorhandenem Raumfühler I26 mit dem angezeigten Raumwert und I37 mit dem Mittelwert von BT1 abgleichen.
- [ ] **KI-04 · COP Langzeit** – Gesamtproduktion durch Gesamtverbrauch teilen und auf zwei Nachkommastellen runden. Die Anzeige auf der F2050-6 muss übereinstimmen. Zur Bewertung die Bezugszeiträume der beiden Zähler vergleichen.
- [ ] **KI-03 · EME20** – Prüfen, ob ein PV-Wechselrichter über EME 20 oder eine externe PV-Datenquelle angebunden ist. I2180 mit zeitgleichen Differenzen der PV-Produktion, Netzeinspeisung und des Wärmepumpenstromzählers vergleichen. Tagsüber auch bei Verdichterstillstand und nachts ablesen. Eine bloße Übereinstimmung einzelner Zählerstände belegt keinen Eigenverbrauch.
- [ ] **KI-18 · Pumpenmodi** – H783 und H799 nur ablesen. Die Zuordnung der automatischen und manuellen Betriebsarten zum VVM-Firmwarestand ist noch offen.

## Bedienung am Regler gegenprüfen

Einstellungen nur einzeln und bei Bedarf verändern. Vorherigen Wert und Zeitpunkt festhalten. Bei fehlender Bestätigung zuerst am Regler nachsehen, ob der Befehl bereits angekommen ist.

- [x] **KI-26 · ERS-Bedienung** – Die Umsetzung ist abgeschlossen. Ventilationsstufen und Sollwerte bleiben freigeschaltet. Die automatische Rückkehr auf Normal hängt vom Regler ab.
- [ ] **KI-11 · Darstellung nach dem Update** – Je ein Feld für die zehn Ventilator-Sollwerte und das Filterintervall, keine doppelten Diagnoseeinträge. Bypasstemperatur H1044 muss unabhängig von der Diagnoseoption unter Sensoren erscheinen. H1043 und der frühere ERS-Schalter entfallen.
- [ ] **KI-12 · Mehr Brauchwasser** – H225 mit der gewünschten Dauer vergleichen. Bei einer regulären Aktivierung den separaten Status I1078 beobachten. Bei Ablauf sollte er von 1 auf 0 wechseln. H697 erhält pro Tastendruck einmal die 1. Der Regler übernimmt die Rückstellung.
- [ ] **KI-13 · PV-Schalter** – Bei vorhandenem PV-Modul die beiden Einstellungen H1069 und H1070 unabhängig mit dem Regler vergleichen. Die Einstellung und ein tatsächlich vorhandener PV-Überschuss sind verschiedene Zustände.
- [ ] **KI-20 · Thermostat zurückgestellt** – Referenztemperatur und bestätigter Heizausgang fehlen. Bis zur Entscheidung bleibt die Anlagensteuerung über einen Generic Thermostat deaktiviert.

## Erledigte Punkte und bewusste Einschränkungen

- [x] **KI-01** – S135-BT77 (I364) entfällt nach ergebnisloser Skalierungsprüfung. I556, I557 und I1974 lieferten trotz Betrieb dauerhaft 0 und wurden ebenfalls entfernt.
- [x] **KI-02 / KI-05 / KI-16** – Der aktuelle COP wurde als korrekt gemeldet. Die Berechnung verwendet I1806 und I2305. Der bestätigte Unterzähler I2408 wird nicht hinzuaddiert.
- [x] **Umschaltventil und Unterzähler** – I2196 zeigt 0 als Heizung und 1 als Brauchwasser. I2408 erscheint unter den regulären Sensoren der VVM.
- [x] **KI-06** – ERS-Temperaturen, Lüfterwerte und Wärmerückgewinnung sind im Betrieb plausibel. Bypass und Nachheizung beeinflussen den Schätzwert.
- [x] **KI-07** – Der entbehrliche BT63-Temperaturwert I72 wurde entfernt. Der Binärstatus verwendet weiterhin I1029.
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
