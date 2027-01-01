# Prüfplan und bekannte Einschränkungen für v1.0.0-rc.3

Eine abgehakte Prüfung bezieht sich auf die bisher gemeldeten Beobachtungen an der Kombination VVM S320, F2050 und ERS10-400. Alle drei Module haben RC-Status. Die ERS10-400 befindet sich bereits in der Nutzungsphase. Der dritte Release Candidate ist öffentlich zum privaten, nichtkommerziellen Testen freigegeben und gilt weiterhin als instabil. Es gelten die [Testbedingungen](LICENSE). Neu geänderte Softwarefunktionen sind bis zur Rückmeldung vom Gerät nur simuliert geprüft. Ein erfolgreicher Modbus-Rücklesevorgang allein belegt noch keine Wirkung an der Anlage.

## Rückmeldungen und offene Prüfungen für v1.0.0-rc.3

- [x] **KI-34 · Alarm** – I1975 und die Werte 0 (nein) und 221 (Niederdruckalarm) sind bestätigt. Weitere Codes mit Uhrzeit und Reglertext dokumentieren. Unbekannte Nummern bleiben sichtbar.
- [x] **KI-35 · Quelle der Bypasstemperatur** – H1044 ist als Einstellwert bestätigt.
- [x] **KI-36 · Bypass und Wartung** – ERS-Werte und Eingabefelder im Betrieb verifiziert. Keine Änderungen geplant.
- [x] **KI-37 · Brauchwassergrenzen** – Die Steuerung aller sechs Start- und Stopptemperaturen wurde bestätigt. Die Änderung der Schrittweite wird separat unter KI-42 geprüft.
- [x] **KI-38 · GP6** – Der nicht verfügbare Pumpenstatus I2128 ist aus dem Leseplan und der Geräteansicht entfernt.
- [ ] **KI-45 · Spreizung** – I5 minus I7 mit der Anzeige „BT2/BT3 Spreizung“ vergleichen.
- [x] **KI-39 · Gerätekennung** – Der Betreiber hat I1453 = 6 für die F2050-6 bestätigt und I1452 = 21 der Geräteart Luft-Wasser-Wärmepumpe zugeordnet.
- **KI-40 · ERS-Leistung zurückgestellt** – Kein belegtes elektrisches Leistungsregister. Der externe Zigbee-Zähler bleibt die Referenz. Für die Nutzungsphase ist keine Erweiterung geplant.
- [x] **KI-41 · Abtauung Detail** – Die Zustände 0 inaktiv, 1 aktive Abtauung und 2 passive Abtauung sind im Livetest verifiziert. Die Anzeige steht unter Sensoren.
- [ ] **KI-42 · Ganze Grad** – Beim nächsten regulären Ändern der Brauchwassertemperaturen 1-°C-Schritte und Rücklesen prüfen. Bei 42 °C Stopp Niedrig ergibt sich mindestens 44 °C Stopp Normal. Bestehende Zehntelgrade müssen vor der ersten Änderung erhalten bleiben.
- [ ] **KI-43 · HA-Geräteinformationen** – Nach dem Neuladen die bisherigen Gerätenamen und den Hersteller „Nibe Energy Systems“ prüfen. Im Modelltext der VVM steht „Inneneinheit Hydraulikmodul“, bei der ERS „Kontrollierte Wohnraumlüftung“ und bei der F2050 „F2050-6, Luft-Wasser-Wärmepumpe“. „Verdichterleistung Werksangabe“ sollte hier 6 kW anzeigen. Die Variante mit 10 kW ist bisher simuliert geprüft.

## Zuerst nach dem Update

- [ ] **KI-19 · Update** – Version 1.0.0-rc.3 prüfen. Bei Nutzung der optionalen Raumtemperaturkarte die JavaScript-Datei aktualisieren. Verweise auf den bisherigen Diagnosesensor H210 auf die Zahleneingabe umstellen. Der GP6-Sensor I2128 sollte fehlen. Eigene Gerätenamen und Historien der unveränderten Entitäten sollen erhalten bleiben.
- [ ] **KI-21 · Sichtbarkeit** – Bei deaktivierter Diagnose müssen „Verdichterleistung Werksangabe“, „Abtauung Detail“ und „Alarm ohne Modulbezug“ unter Sensoren erscheinen. Bei I1976 = 0 muss „nein“ angezeigt werden.
- [ ] **KI-46 · Raumeinfluss Faktor** – H210 mit dem Regler vergleichen. Bei der nächsten vorgesehenen Anpassung einen zulässigen Wert in 0,1-Schritten setzen und am Gerät gegenprüfen. Die Anzeige soll nach dem nächsten Abruf übereinstimmen. Modus H202 und Sollwert H206 sollen unverändert bleiben.
- [ ] **KI-08 · Verdichter Status** – Im Stillstand und im Betrieb `raw_value`, `scaled_value`, `status_register` und `status_text` mit I1803 und dem Regler vergleichen. I141 ist eine Frequenzgrenze. Bei unklarer Codierung sollte I1803 als Quelle erscheinen. Bis zur Klärung keine Regelung darauf stützen.
- [x] **KI-14 · Filterreset** – Die ERS ist für die Nutzungsphase freigegeben. Der allgemeine Reset H22 bleibt auf die alleinige Filtermeldung 222 begrenzt. Vor einer Quittierung weiterhin am Gerät auf weitere Meldungen prüfen.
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
- [x] **KI-20 · Raumeinfluss aktiv** – H202 ist als regulärer Sensor bestätigt. 0 bedeutet „nein“, 1 bedeutet „ja“.
- [ ] **KI-44 · Raumtemperatur Soll** – In Heizen mit gültigem BT50 eine neue Temperatur eingeben. Am Regler die Übernahme prüfen. Die Zahleneingabe soll leer bleiben und das Haussymbol mit Thermometer tragen. Home Assistant kann für das leere Feld „Unbekannt“ und in Auto „Nicht verfügbar“ anzeigen. Die optionale Karte muss die Eingabe nach dem Absenden leeren. Das Thermostat zeigt nur in dieser Sitzung bestätigte Sollwerte. Änderungen direkt am Gerät erscheinen daher nicht automatisch.
- [x] **KI-47 · Wechsel auf Auto** – Das Zurücksetzen auf 20 °C vor dem Abschalten des Raumeinflusses wurde im Betrieb bestätigt.
- [ ] **KI-49 · Wechsel auf Heizen** – Bei der ersten Umschaltung von Auto auf Heizen den angezeigten Sollwert mit BT50 vergleichen. Der Temperaturregler muss ohne vorherige Zahleneingabe erscheinen. Bei BT50 außerhalb 16–25 °C wird der Wechsel abgebrochen.
- [ ] **KI-50 · Brauchwasserlaufzeit** – I1493 am Gerät mit der Betriebszeit für Brauchwasser vergleichen. Der Wert sollte bei gleichem Erfassungszeitraum höchstens so groß wie I1491 sein.
- [ ] **KI-51 · COP und Statistik** – Während des Betriebs numerischen COP und Langzeitstatistik prüfen. Im Stillstand sollte `status_text` auf „inaktiv“ wechseln und keine Nullmessung entstehen.
- [ ] **KI-52 · Filtertaster** – Bei zwei Nullen müssen das Schloss in der Geräteansicht und die deaktivierte Schaltfläche auf der optionalen Dashboard-Karte erscheinen. Kein Reset ohne isolierte Filtermeldung.
- [ ] **KI-48 · Öffentlicher Installationstest** – Repository über „Über Link hinzufügen“ im Marketplace öffnen, nach der Veröffentlichung die Vorabversion wählen und die installierte Version nach dem Neustart prüfen. Rückmeldungen mit Geräte- und Firmwareversion bitte ohne persönliche Daten oder Zugangsdaten einreichen.
- [ ] **KI-30 · Aus bleibt gesperrt** – Bei einer ohnehin vorgesehenen Prüfung der manuellen Betriebsart die Thermostattribute `manual_heating_allowed_h181`, `operating_mode_h237` und `operating_mode_h2743` vor und nach der Änderung am Regler protokollieren. Die Anzeige für Heizfreigabe, Kühlung und Zusatzheizung mit erfassen. Bis zur Auswertung bleiben diese Register rein lesend.
- [ ] **KI-31 · Boiler** – Die Temperatur muss BT7 entsprechen. Niedrig, Mittel, Hoch und Smart Control im Boiler und im bisherigen Dropdown vergleichen. Eine Umstellung an der Anlage sollte nach dem nächsten Abruf in beiden erscheinen.
- [x] **KI-32 · Lüftungsanlage** – BT22 als Isttemperatur und alle fünf Lüftungsprofile sind mit der ERS-Freigabe bestätigt.
- [ ] **KI-33 · NAT** – Die zwei Felder mit dem VVM-Menü 7.1.6.2 vergleichen. Vorzeichen und eine Nachkommastelle prüfen. Nur bei einer ohnehin nötigen Änderung prüfen, ob der neue Wert auch am Regler übernommen wurde.

## Erledigte Punkte und bewusste Einschränkungen

- [x] **KI-01** – S135-BT77 (I364) entfällt nach ergebnisloser Skalierungsprüfung. I556, I557 und I1974 lieferten trotz Betrieb dauerhaft 0 und wurden ebenfalls entfernt.
- [x] **KI-02 / KI-05 / KI-16** – Der aktuelle COP wurde als korrekt gemeldet. Die Berechnung verwendet I1806 und I2305. Der bestätigte Unterzähler I2408 wird nicht hinzuaddiert.
- [x] **Umschaltventil und Unterzähler** – I2196 zeigt 0 als Heizung und 1 als Brauchwasser. I2408 erscheint unter den regulären Sensoren der VVM.
- [x] **KI-06** – ERS-Temperaturen, Lüfterwerte und Wärmerückgewinnung sind im Betrieb plausibel. Bypass und Nachheizung beeinflussen den Schätzwert.
- [x] **KI-07** – Der entbehrliche BT63-Temperaturwert I72 wurde entfernt. Der Binärstatus verwendet weiterhin I1029.
- [x] **Bestätigte Sensoren** – Verdichter Status Detail, Gradminuten, Taupunkttemperatur, angeforderte Verdichterfrequenz, Abtauung, Kondensatordruck, Verdichterstunden und Starts sind regulär sichtbar. Die Stundenquelle ist bestätigt. Die historische Korrektur bleibt individuell.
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
