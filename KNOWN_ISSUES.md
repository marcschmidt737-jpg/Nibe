# Prüfplan und bekannte Einschränkungen für v0.8.0

Eine abgehakte Prüfung bezieht sich auf die bisher gemeldeten Beobachtungen an der Kombination VVM S320, F2050-6 und ERS10-400. Die neuen Funktionen wurden nur mit simulierten Registerwerten geprüft. Ein erfolgreicher Modbus-Rücklesevorgang allein belegt noch keine Wirkung an der Anlage.

## Zuerst nach dem Update

- [ ] **KI-19 · Update** – Version 0.8.0 prüfen. Auf der F2050-6 die Präfixe BT12, BT14, BT15, BT16 und BP4, die acht Energieanzeigen mit Blitzsymbol und die verschobene PV-Wärmemenge prüfen. Eigene Anzeigenamen können frühere Texte behalten. Verweise auf H26 und H30 auf die neuen Zahleneingaben umstellen. H225 ist keine Eingabe mehr.
- [ ] **KI-21 · Schreibrechte nach dem Update** – Auch bei früher abgeschalteten Schreibrechten stehen beide PV-Schalter, „Mehr Brauchwasser drücken“, Warmwasserkomfort und die beiden Kurvenfelder zur Verfügung. Automationen mit alten Freigabeschaltern prüfen. Der Diagnoseschalter darf die Bedienung nicht verändern.
- [ ] **KI-08 · Verdichterstatus** – Im Stillstand und im Betrieb `raw_value`, `scaled_value`, `status_register` und `status_text` mit I1803 und dem Regler vergleichen. I141 ist eine Frequenzgrenze. Bei unklarer Codierung sollte I1803 als Quelle erscheinen. Bis zur Klärung keine Regelung darauf stützen.
- [ ] **KI-14 · Neuer Filterreset** – Erst bei der nächsten regulären Filterwartung prüfen. Nach dem Wechsel am Regler sicherstellen, dass nur die Filtermeldung 222 ansteht. I1975 und I1976 vor und nach der Aktion ablesen. Beide müssen verfügbar sein und dürfen ausschließlich 0 oder 222 melden, davon mindestens einmal 222. Einmal „Drücken“ wählen und prüfen, ob die Meldung verschwindet und H119 unverändert bleibt. H22 quittiert allgemein. Bei anderen Hinweisen oder unklarem Ergebnis am Regler prüfen und den Taster nicht erneut auslösen.
- [ ] **KI-22 · Gesamtzähler** – Die vorhandenen kWh-Stände von I3821 und I3823 mit der NIBE-Energieübersicht am selben Zeitpunkt vergleichen. Nach Heiz- und Warmwasserbetrieb erneut ablesen. Die Zuordnung zu den Komponenten, der Start des Erfassungszeitraums und das Verhalten bei einem Firmwarewechsel sind offen. Bei fehlenden Registern die Firmwareversion mit erfassen.

## Laufzeit und Messwerte

- [x] **KI-17 · Bestehende Korrektur** – Die Addition wurde in der Praxis bestätigt. Der gespeicherte Betrag bleibt erhalten. Bei künftigen Rücksprüngen nur dauerhaft verlorene Stunden einbeziehen und den Stand der Starts gegenprüfen.
- [ ] **KI-23 · Bestätigungsdialog** – Unter NIBE → Konfigurieren → Korrektur Verdichterbetriebszeit den vorhandenen Betrag ablesen. Eine Eingabe mit OK prüfen und abbrechen. Das Feld muss leer sein und der gespeicherte Betrag unverändert bleiben. Den bisherigen Betrag nochmals mit „Ja“ speichern. Beim nächsten Aufruf muss das Feld wieder leer sein. Wiederholtes Speichern darf keine Stunden doppelt addieren.
- [ ] **KI-24 · Verdichter Laufzeit Ø** – Die Berechnung wurde bestätigt. Das Format `1h 15min` für 75 Minuten und `1h 00min` für eine Stunde prüfen. Beim Tageswert `starts`, `runtime_hours` und `tracking_since` vor und nach einem Neustart vergleichen. Wegen ganzer Betriebsstunden kann die Anzeige zuerst `0h 00min` lauten. Ohne Starts bleibt sie nicht verfügbar.
- [ ] **KI-15 · Ventilator I1968** – Stufe 2 muss 20 %, Stufe 7 muss 70 % anzeigen. Die Umrechnung nach Vorgabe mit der Lüfteranzeige am Regler vergleichen. Die physikalische Zuordnung ist offen.
- [ ] **KI-27 · Heizkurve** – Im Gerätebereich die Kurvennummer H26 und den vorzeichenbehafteten Offset H30 prüfen. Bei +2 die Verschiebung von 5 °C vor Begrenzung vergleichen. Für die Grafik die Bildkarte aus der README verwenden. BT1, Vorlauf Soll und Begrenzungen abgleichen. Werkskurven 1–15 sind Näherungen. Falls die eigene Kurve aktiv ist, P7 bis P1 und die Zuordnung +20 bis −40 °C in Menü 1.30.7 prüfen. Den Offset bei der nächsten regulären Änderung auch mit negativem Vorzeichen kontrollieren.
- [ ] **KI-28 · BT5 und Frostschutz** – I2014 mit der Brauchwasserstarttemperatur vergleichen. Ist der Fühler vorhanden, muss die Anzeige in °C plausibel sein. I1018 bei natürlich auftretendem Frostschutz beobachten. Nur 0 und 1 haben eine Textzuordnung.
- [ ] **KI-29 · Warmwasserkomfort** – Am Regler eingestelltes Smart Control muss im Dropdown und im Sensor erscheinen. Bei der nächsten Umstellung über Home Assistant die Rückmeldung für 0, 1, 2 oder 4 abgleichen. Code 3 bleibt gesperrt.
- [ ] **KI-25 · Hydraulik** – BF1 (I40) mit einer Nachkommastelle in L/min (106 → 10,6), Vorlauftemperatur Soll (I1017) in °C und GP1 (I1102) in % bei mindestens zwei Betriebszuständen mit dem Regler vergleichen. Die gemeldeten 30 % sind eine Momentaufnahme. Bei Abweichungen zwischen Hauptgerät und Wärmepumpe die zweite Quelle I1636 getrennt bewerten.
- [ ] **KI-10 · Zusatzheizung** – I1029 bei regulärem Betrieb mit „Zusatzheizung aktiv“ vergleichen. Bei 0 muss der Status aus, bei 1 oder 2 an sein. Es gibt keine zusätzliche Stufenanzeige. Die Veränderung der Gesamtbetriebszeit I1025 nach einem längeren Einsatz prüfen.
- [ ] **KI-09 · Raum und Außenluft** – Bei vorhandenem Raumfühler I26 mit dem angezeigten Raumwert und I37 mit dem Mittelwert von BT1 abgleichen.
- [ ] **KI-04 · COP Langzeit** – Gesamtproduktion durch Gesamtverbrauch teilen und auf zwei Nachkommastellen runden. Die Anzeige auf der F2050-6 muss übereinstimmen. Zur Bewertung die Bezugszeiträume der beiden Zähler vergleichen.
- [x] **KI-03 · EME20** – Laut historischer Auswertung des Betreibers ist I2180 hier ein PV-bezogener Wärmemengenzähler. Er erscheint auf der F2050-6 und bleibt aus den COP-Berechnungen heraus.
- [x] **KI-18 · Pumpenmodi** – H783 und H799 entfallen zusammen mit H694 und I1129. Diese Quellen werden nicht mehr abgefragt.

## Bedienung am Regler gegenprüfen

Einstellungen nur einzeln und bei Bedarf verändern. Vorherigen Wert und Zeitpunkt festhalten. Bei fehlender Bestätigung zuerst am Regler nachsehen, ob der Befehl bereits angekommen ist.

- [x] **KI-26 · ERS-Bedienung** – Die bisherigen Funktionen einschließlich der Einstellung Normal und Stufe 1–4 sind im Betrieb bestätigt und freigegeben. Für den neuen Filterreset gilt KI-14.
- [x] **KI-11 · ERS-Darstellung** – Sollwerte, Filterintervall, Bypasstemperatur und die übrigen bisherigen Anzeigen sind freigegeben.
- [ ] **KI-12 · Mehr Brauchwasser** – H697 erhält pro Tastendruck einmal die 1. Die Anlage steuert den Ablauf. Unter Diagnose H225 von 60 Minuten bis „Inaktiv“ verfolgen und mit I1078 vergleichen. Es darf keine Zahleneingabe für H225 geben.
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
