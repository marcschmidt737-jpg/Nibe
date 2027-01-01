# Prüfplan und bekannte Einschränkungen für v0.9.1

Eine abgehakte Prüfung bezieht sich auf die bisher gemeldeten Beobachtungen an der Kombination VVM S320, F2050 und ERS10-400. Die neuen Funktionen wurden nur mit simulierten Registerwerten geprüft. Ein erfolgreicher Modbus-Rücklesevorgang allein belegt noch keine Wirkung an der Anlage.

## v0.9.1 am Gerät prüfen

- [x] **KI-34 · Alarm** – I1975 und die Werte 0 (nein) und 221 (Niederdruckalarm) sind bestätigt. Weitere Codes mit Uhrzeit und Reglertext dokumentieren. Unbekannte Nummern bleiben sichtbar.
- [x] **KI-35 · Quelle der Bypasstemperatur** – H1044 ist als Einstellwert bestätigt. Die neue Schreibrichtung separat unter KI-36 prüfen.
- [ ] **KI-36 · Bypass und Wartung** – Bei der nächsten geplanten Anpassung H1044 vor und nach dem Schreiben mit der ERS vergleichen. Bei der nächsten Filtermeldung das Attribut `Wartung` beobachten. Für den Reset gilt KI-14.
- [ ] **KI-37 · Brauchwassergrenzen** – Alle sechs Ausgangswerte H58–60 und H62–64 ablesen. Bei einer ohnehin anstehenden Änderung nur ein Feld verstellen und alle sechs Rückmeldungen prüfen. Insbesondere die abgeleitete Grenze 43,1 °C für Normal bei 42,0 °C Niedrig mit dem Gerätemenü abgleichen. Abweichende Mindestabstände und zulässige Schrittweiten protokollieren.
- [ ] **KI-38 · Spreizung und GP6** – I5 minus I7 mit der Anzeige vergleichen. Den Status I2128 bei mehreren Drehzahlen zeitgleich mit der GP6-Anzeige aufzeichnen. Nur mit bestätigter Skala als „GP6 Umwälzpumpe Drehzahl“ in Prozent übernehmen. I1102 und I1636 sind GP1 zugeordnet.
- [ ] **KI-39 · Gerätekennung** – I1452 und I1453 zusammen mit Typenschild F2050-6 und Firmware erfassen. Beide sind einheitenlose Rohwerte. Bei Fehllesungen den Status des jeweiligen Blocks angeben.
- [ ] **KI-40 · ERS-Leistung** – Im Export fehlt ein belegtes elektrisches Leistungsregister der ERS. Bei neuem Export mit dem separaten Zigbee-Zähler bei mehreren Lüftungsstufen vergleichen. Rund 37 W sind ein beobachteter Betriebspunkt.
- [x] **KI-41 · Abtaucodes** – [NIBE, Seite 10](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=10) dokumentiert I1805 mit 0 inaktiv, 1 aktiv und 2 passiv. Die Zuordnung ist geklärt. Welche Modi die F2050 tatsächlich durchläuft, lässt sich im Verlauf beobachten.

## Zuerst nach dem Update

- [ ] **KI-19 · Update** – Version 0.9.1 prüfen. Das alte H1044-Sensorfeld durch die Zahleneingabe ersetzen. Vorlagen für „COP aktuell“ auf den Text „inaktiv“ und für I1975 und I1805 auf das Attribut `raw_value` prüfen. Die F2050 soll als bestehendes Gerät mit bisheriger Historie erscheinen. Eigene Anzeigenamen können alte Texte behalten. Links und Automationen von den bisherigen Sensoren H140 und H141 auf die Zahleneingaben umstellen. Die drei Diagnosekopien H697, H1069 und H1070 müssen fehlen, während Taster und PV-Schalter weiterhin vorhanden sind.
- [ ] **KI-21 · Sichtbarkeit** – Diagnose ausblenden. Prüfen, ob „Verdichterstatus Detail“, „Mehr Brauchwasser Restdauer“, Boiler, Lüftung, Raumthermostat und die NAT-Eingaben sichtbar bleiben. Auch Alarm, Spreizung und alle sechs BW-Felder müssen sichtbar bleiben. Diagnose wieder einschalten, um H202, H210, I2128, I1452 und I1453 zu sehen.
- [ ] **KI-08 · Verdichterstatus** – Im Stillstand und im Betrieb `raw_value`, `scaled_value`, `status_register` und `status_text` mit I1803 und dem Regler vergleichen. I141 ist eine Frequenzgrenze. Bei unklarer Codierung sollte I1803 als Quelle erscheinen. Bis zur Klärung keine Regelung darauf stützen.
- [ ] **KI-14 · Neuer Filterreset** – Erst bei der nächsten regulären Filterwartung prüfen. Nach dem Wechsel am Regler sicherstellen, dass nur die Filtermeldung 222 ansteht. I1975 und I1976 vor und nach der Aktion ablesen. Beide müssen verfügbar sein und dürfen ausschließlich 0 oder 222 melden, davon mindestens einmal 222. Einmal „Drücken“ wählen und prüfen, ob die Meldung verschwindet und H119 unverändert bleibt. H22 quittiert allgemein. Bei anderen Hinweisen oder unklarem Ergebnis am Regler prüfen und den Taster nicht erneut auslösen.
- [ ] **KI-22 · Gesamtzähler** – Die vorhandenen kWh-Stände von I3821 und I3823 mit der NIBE-Energieübersicht am selben Zeitpunkt vergleichen. Nach Heiz- und Warmwasserbetrieb erneut ablesen. Die Zuordnung zu den Komponenten, der Start des Erfassungszeitraums und das Verhalten bei einem Firmwarewechsel sind offen. Bei fehlenden Registern die Firmwareversion mit erfassen.

## Laufzeit und Messwerte

- [x] **KI-17 · Bestehende Korrektur** – Die Addition wurde in der Praxis bestätigt. Der gespeicherte Betrag bleibt erhalten. Bei künftigen Rücksprüngen nur dauerhaft verlorene Stunden einbeziehen und den Stand der Starts gegenprüfen.
- [ ] **KI-23 · Bestätigungsdialog** – Unter NIBE → Konfigurieren → Korrektur Verdichterbetriebszeit den vorhandenen Betrag ablesen. Eine Eingabe mit OK prüfen und abbrechen. Das Feld muss leer sein und der gespeicherte Betrag unverändert bleiben. Den bisherigen Betrag nochmals mit „Ja“ speichern. Beim nächsten Aufruf muss das Feld wieder leer sein. Wiederholtes Speichern darf keine Stunden doppelt addieren.
- [ ] **KI-24 · Verdichter Laufzeit Ø** – Die Berechnung wurde bestätigt. Das Format `1h 15min` für 75 Minuten und `1h 00min` für eine Stunde prüfen. Beim Tageswert `starts`, `runtime_hours` und `tracking_since` vor und nach einem Neustart vergleichen. Wegen ganzer Betriebsstunden kann die Anzeige zuerst `0h 00min` lauten. Ohne Starts bleibt sie nicht verfügbar.
- [ ] **KI-15 · Ventilator I1968** – Stufe 2 muss 20 %, Stufe 7 muss 70 % anzeigen. Die Umrechnung nach Vorgabe mit der Lüfteranzeige am Regler vergleichen. Die physikalische Zuordnung ist offen.
- [x] **KI-27 · Heizkurve** – Grafik im Livebetrieb erfolgreich, Werte laut Betreiber plausibel. Die Werkskurven bleiben als Näherung markiert.
- [ ] **KI-28 · BT5 und Frostschutz** – I2014 mit der Brauchwasserstarttemperatur vergleichen. Ist der Fühler vorhanden, muss die Anzeige in °C plausibel sein. I1018 bei natürlich auftretendem Frostschutz beobachten. Nur 0 und 1 haben eine Textzuordnung.
- [ ] **KI-29 · Warmwasserkomfort** – Am Regler eingestelltes Smart Control muss im Dropdown und im Sensor erscheinen. Bei der nächsten Umstellung über Home Assistant die Rückmeldung für 0, 1, 2 oder 4 abgleichen. Code 3 bleibt gesperrt.
- [ ] **KI-25 · Hydraulik** – BF1 (I40) mit einer Nachkommastelle in L/min (106 → 10,6), BT2 Vorlauftemperatur Heizkreis Soll (I1017) in °C und GP1 (I1102) in % bei mindestens zwei Betriebszuständen mit dem Regler vergleichen. Die gemeldeten 30 % sind eine Momentaufnahme. Bei Abweichungen zwischen Hauptgerät und Wärmepumpe die zweite Quelle I1636 getrennt bewerten.
- [ ] **KI-10 · Zusatzheizung** – I1029 bei regulärem Betrieb mit „Zusatzheizung aktiv“ vergleichen. Bei 0 muss „nein“, bei 1 oder 2 „ja“ erscheinen. Das Attribut `status_text` und die Veränderung der Gesamtbetriebszeit I1025 nach einem längeren Einsatz prüfen.
- [x] **KI-09 · Raumtemperatur** – BT50 an I26 ist vom Betreiber bestätigt. Die gedämpfte Außentemperatur bleibt die eigene BT1-Mittelwertanzeige an I37.
- [ ] **KI-04 · COP Langzeit** – Gesamtproduktion durch Gesamtverbrauch teilen und auf zwei Nachkommastellen runden. Die Anzeige auf der F2050 muss übereinstimmen. Zur Bewertung die Bezugszeiträume der beiden Zähler vergleichen.
- [x] **KI-03 · EME20** – Laut historischer Auswertung des Betreibers ist I2180 hier ein PV-bezogener Wärmemengenzähler. Er erscheint auf der F2050 und bleibt aus den COP-Berechnungen heraus.
- [x] **KI-18 · Pumpenmodi** – H783 und H799 entfallen zusammen mit H694 und I1129. Diese Quellen werden nicht mehr abgefragt.

## Bedienung am Regler gegenprüfen

Einstellungen nur einzeln und bei Bedarf verändern. Vorherigen Wert und Zeitpunkt festhalten. Bei fehlender Bestätigung zuerst am Regler nachsehen, ob der Befehl bereits angekommen ist.

- [x] **KI-26 · ERS-Bedienung** – Die bisherigen Funktionen einschließlich der Einstellung Normal und Stufe 1–4 sind im Betrieb bestätigt und freigegeben. Für den neuen Filterreset gilt KI-14.
- [x] **KI-11 · ERS-Darstellung** – Sollwerte, Filterintervall, Bypasstemperatur und die übrigen bisherigen Anzeigen sind freigegeben.
- [x] **KI-12 · Mehr Brauchwasser** – Die bestätigte Restdauer H225 ist als regulärer Sensor verfügbar. Taster H697 und Status I1078 bleiben getrennt.
- [ ] **KI-13 · PV-Schalter** – Bei vorhandenem PV-Modul die beiden Einstellungen H1069 und H1070 unabhängig mit dem Regler vergleichen. Die Einstellung und ein tatsächlich vorhandener PV-Überschuss sind verschiedene Zustände.
- [ ] **KI-20 · Raumeinfluss** – Bei der nächsten regulären Bedienung die Anzeige der VVM mit „Auto“ (H202 = 0) und „Heizen“ (H202 = 1) vergleichen. BT50, H206 und H210 vor und nach der Umstellung notieren. In Auto bleibt H206 ablesbar und gesperrt. Die optionale Dashboard-Karte soll den Wert grau anzeigen. In Heizen muss die Zahleneingabe von 16 bis 25 °C mit dem Thermostat übereinstimmen. Bei fehlender Wirkung die Raumfühlerzuordnung und den Faktor am Gerät prüfen.
- [ ] **KI-30 · Aus bleibt gesperrt** – Bei einer ohnehin vorgesehenen Prüfung der manuellen Betriebsart die Thermostattribute `manual_heating_allowed_h181`, `operating_mode_h237` und `operating_mode_h2743` vor und nach der Änderung am Regler protokollieren. Die Anzeige für Heizfreigabe, Kühlung und Zusatzheizung mit erfassen. Bis zur Auswertung bleiben diese Register rein lesend.
- [ ] **KI-31 · Boiler** – Die Temperatur muss BT7 entsprechen. Niedrig, Mittel, Hoch und Smart Control im Boiler und im bisherigen Dropdown vergleichen. Eine Umstellung an der Anlage sollte nach dem nächsten Abruf in beiden erscheinen.
- [ ] **KI-32 · Lüftungsanlage** – Im reinen Lüftungsmodus die fünf Profile mit dem bestätigten Auswahlfeld vergleichen. Normal bedeutet H104 = 0. Die Temperatur muss BT22 nach dem Wärmetauscher entsprechen. Die Rückkehr der Anlage auf Normal sollte beide Ansichten aktualisieren.
- [ ] **KI-33 · NAT** – Die zwei Felder mit dem VVM-Menü 7.1.6.2 vergleichen. Vorzeichen und eine Nachkommastelle prüfen. Nur bei einer ohnehin nötigen Änderung prüfen, ob der neue Wert auch am Regler übernommen wurde.

## Erledigte Punkte und bewusste Einschränkungen

- [x] **KI-01** – S135-BT77 (I364) entfällt nach ergebnisloser Skalierungsprüfung. I556, I557 und I1974 lieferten trotz Betrieb dauerhaft 0 und wurden ebenfalls entfernt.
- [x] **KI-02 / KI-05 / KI-16** – Der aktuelle COP wurde als korrekt gemeldet. Die Berechnung verwendet I1806 und I2305. Der bestätigte Unterzähler I2408 wird nicht hinzuaddiert.
- [x] **Umschaltventil und Unterzähler** – I2196 zeigt 0 als Heizung und 1 als Brauchwasser. I2408 erscheint unter den regulären Sensoren der VVM.
- [x] **KI-06** – ERS-Temperaturen, Lüfterwerte und Wärmerückgewinnung sind im Betrieb plausibel. Bypass und Nachheizung beeinflussen den Schätzwert.
- [x] **KI-07** – Der entbehrliche BT63-Temperaturwert I72 wurde entfernt. Der Binärstatus verwendet weiterhin I1029.
- [x] **Bestätigte Sensoren** – Verdichterstatus Detail, Gradminuten, Taupunkttemperatur, angeforderte Verdichterfrequenz, Abtauung, Kondensatordruck, Verdichterstunden und Starts sind regulär sichtbar. Die Stundenquelle ist bestätigt. Die historische Korrektur bleibt individuell.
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
