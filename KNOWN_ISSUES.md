# Prüfplan und bekannte Einschränkungen für v1.0.2

Mit der Bestätigung von KI-48 und KI-51 sind die letzten offenen Prüfungen für v1.0.0 abgeschlossen. Der Betreiber hat alle drei Module sowie die Darstellung der Symbole bestätigt. Die Rückmeldungen gelten für die [Referenzanlage](COMPATIBILITY.md). Ab diesem Stand gilt die [MIT-Lizenz](LICENSE).

## Prüfstand

Für die Referenzanlage sind keine weiteren Prüfungen aus der bisherigen Liste offen. KI-40 bleibt zurückgestellt. Die [Einrichtung des Energie-Dashboards](README.md#energie-dashboard) ist anlagenspezifisch.

- [ ] **KI-55 · ERS-Störungsmeldung** – Bei einer real auftretenden Störung den Code am Regler mit `ers_fault_codes` und dem Dashboard ab 0.4.1 vergleichen. Besonders auf 115 achten, da NIBE den BT22 in zwei Unterlagen unterschiedlich zuordnet. Keine Störung zu Testzwecken auslösen. Die Auswertung wurde mit simulierten Registerwerten geprüft.

## Voraussetzungen und Grenzen

- Für „PV für Heizung aktiv“ und „PV für Brauchwasser aktiv“ muss am Hauptgerät eine PV-Quelle eingerichtet sein. Sichtbare Schalter allein bestätigen die Konfiguration nicht.
- „Heizen“ am [Raumthermostat](README.md#raumthermostat) aktiviert den Raumeinfluss. Der Regler bleibt selbstständig. Ein gültiger BT50-Wert ist für den Wechsel erforderlich.
- Eigene Symbolüberschreibungen und das Home-Assistant-Theme können die Darstellung verändern.

## Zurückgestellt

- **KI-40 · ERS-Leistung zurückgestellt** – Kein belegtes elektrisches Leistungsregister. Der externe Zigbee-Zähler bleibt die Referenz. Für die Nutzungsphase ist keine Erweiterung geplant.

## Abgeschlossene Prüfungen

- [x] **KI-01** – S135-BT77 (I364) entfällt nach ergebnisloser Skalierungsprüfung. I556, I557 und I1974 lieferten trotz Betrieb dauerhaft 0 und wurden ebenfalls entfernt.
- [x] **KI-02 / KI-05 / KI-16** – Der aktuelle COP wurde als korrekt gemeldet. Die Berechnung verwendet I1806 und I2305. Der bestätigte Unterzähler I2408 wird nicht hinzuaddiert.
- [x] **KI-03 · EME20** – Laut historischer Auswertung des Betreibers ist I2180 hier ein PV-bezogener Wärmemengenzähler. Er erscheint auf der F2050 und bleibt aus den COP-Berechnungen heraus.
- [x] **KI-04 · COP Langzeit** – Der Quotient I3821 ÷ I3823 stimmt für die geprüfte Anlage.
- [x] **KI-06** – ERS-Temperaturen, Lüfterwerte und Wärmerückgewinnung sind im Betrieb plausibel. Bypass und Nachheizung beeinflussen den Schätzwert.
- [x] **KI-07** – Der entbehrliche BT63-Temperaturwert I72 wurde entfernt. Der Binärstatus verwendet weiterhin I1029.
- [x] **KI-08 · Verdichter Status** – Anzeige mit I141 und Ausweichwert I1803 bestätigt. I141 ist laut Registerliste eine Frequenzgrenze.
- [x] **KI-09 · Raumtemperatur** – BT50 an I26 ist vom Betreiber bestätigt. Die gedämpfte Außentemperatur bleibt die eigene BT1-Mittelwertanzeige an I37.
- [x] **KI-10 · Zusatzheizung** – Die Aktivitätsanzeige I1029 und die Betriebsstunden I1025 sind bestätigt.
- [x] **KI-11 · ERS-Darstellung** – Sollwerte, Filterintervall, Bypasstemperatur und die übrigen bisherigen Anzeigen sind freigegeben.
- [x] **KI-12 · Mehr Brauchwasser** – Die bestätigte Restdauer H225 ist als regulärer Sensor verfügbar. Taster H697 und Status I1078 bleiben getrennt.
- [x] **KI-13 · PV-Schalter** – Heizung H1069 und Brauchwasser H1070 lassen sich bei konfigurierter PV-Quelle unabhängig schalten.
- [x] **KI-14 · Filterreset** – Die ERS ist für die Nutzungsphase freigegeben. Der allgemeine Reset H22 bleibt auf die alleinige Filtermeldung 222 begrenzt. Vor einer Quittierung weiterhin am Gerät auf weitere Meldungen prüfen.
- [x] **KI-15 · Ventilator I1968** – Eine Stufe entspricht in der Anzeige 10 %. Die Prozentangabe ist keine gemessene Drehzahl.
- [x] **KI-17 · Bestehende Korrektur** – Die Addition wurde in der Praxis bestätigt. Der gespeicherte Betrag bleibt erhalten. Bei künftigen Rücksprüngen nur dauerhaft verlorene Stunden einbeziehen und den Stand der Starts gegenprüfen.
- [x] **KI-18 · Pumpenmodi** – H783 und H799 entfallen zusammen mit H694 und I1129. Diese Quellen werden nicht mehr abgefragt.
- [x] **KI-19 · Update** – Update auf RC3 und Übernahme der bestehenden Geräte und Historien bestätigt.
- [x] **KI-20 · Raumeinfluss aktiv** – H202 ist als regulärer Sensor bestätigt. 0 bedeutet „nein“, 1 bedeutet „ja“.
- [x] **KI-21 · Sichtbarkeit** – Werksangabe, Abtauung Detail und Alarm ohne Modulbezug sind unter Sensoren sichtbar.
- [x] **KI-22 · Gesamtzähler** – Gesamtproduktion I3821 und Gesamtverbrauch I3823 in kWh bestätigt.
- [x] **KI-23 · Bestätigungsdialog** – Bei der Gesamtlaufzeit sind Bestätigen, Abbrechen und Ersetzen des Zuschlags geprüft.
- [x] **KI-24 · Verdichter Laufzeit Ø** – Gesamt- und Tagesmittel sowie das Ausgabeformat für Stunden und Minuten stimmen.
- [x] **KI-25 · Hydraulik** – BF1 in L/min mit einer Nachkommastelle, BT2 Soll in °C und GP1 in % stimmen.
- [x] **KI-26 · ERS-Bedienung** – Die bisherigen Funktionen einschließlich der Einstellung Normal und Stufe 1–4 sind im Betrieb bestätigt und freigegeben. Für den neuen Filterreset gilt KI-14.
- [x] **KI-27 · Heizkurve** – Grafik im Livebetrieb erfolgreich, Werte laut Betreiber plausibel. Die Werkskurven bleiben als Näherung markiert.
- [x] **KI-28 · BT5 und Frostschutz** – BT5 an I2014 und die Zustände 0 und 1 an I1018 bestätigt.
- [x] **KI-29 · Warmwasserkomfort** – Die Stufen 0, 1, 2 und 4 einschließlich Smart Control stimmen. Code 3 bleibt gesperrt.
- [x] **KI-30 · Aus bleibt gesperrt** – Die Anzeige des manuellen Betriebs ist geprüft. H181, H237 und H2743 bleiben schreibgeschützt.
- [x] **KI-31 · Boiler** – Der Boiler zeigt BT7 und dieselben Komfortstufen wie die Auswahl an.
- [x] **KI-32 · Lüftungsanlage** – BT22 als Isttemperatur und alle fünf Lüftungsprofile sind mit der ERS-Freigabe bestätigt.
- [x] **KI-33 · NAT** – Norm-Außentemperatur und Delta T einschließlich Vorzeichen und Auflösung sind bestätigt.
- [x] **KI-34 · Alarm** – I1975 und die Werte 0 (nein) und 221 (Niederdruckalarm) sind bestätigt. Weitere Codes mit Uhrzeit und Reglertext dokumentieren. Unbekannte Nummern bleiben sichtbar.
- [x] **KI-35 · Quelle der Bypasstemperatur** – H1044 ist als Einstellwert bestätigt.
- [x] **KI-36 · Bypass und Wartung** – ERS-Werte und Eingabefelder im Betrieb verifiziert. Keine Änderungen geplant.
- [x] **KI-37 · Brauchwassergrenzen** – Die Steuerung aller sechs Start- und Stopptemperaturen wurde bestätigt. Die Änderung der Schrittweite wird separat unter KI-42 geprüft.
- [x] **KI-38 · GP6** – Der nicht verfügbare Pumpenstatus I2128 ist aus dem Leseplan und der Geräteansicht entfernt.
- [x] **KI-39 · Gerätekennung** – Der Betreiber hat I1453 = 6 für die F2050-6 bestätigt und I1452 = 21 der Geräteart Luft-Wasser-Wärmepumpe zugeordnet.
- [x] **KI-41 · Abtauung Detail** – Die Zustände 0 inaktiv, 1 aktive Abtauung und 2 passive Abtauung sind im Livetest verifiziert. Die Anzeige steht unter Sensoren.
- [x] **KI-42 · Ganze Grad** – Die sechs Brauchwasserfelder übernehmen ganze Grad und lesen den neuen Wert zurück.
- [x] **KI-43 · HA-Geräteinformationen** – Gerätenamen, Hersteller, Modelltexte und 6 kW Werksangabe sind bestätigt. Die F2050-10 ist nur simuliert.
- [x] **KI-44 · Raumtemperatur Soll** – Das leere Eingabefeld und die Sollwertübernahme im Heizbetrieb sind bestätigt.
- [x] **KI-45 · Spreizung** – BT2 minus BT3 stimmt mit der angezeigten Spreizung überein.
- [x] **KI-46 · Raumeinfluss Faktor** – H210 ist in Zehntelschritten unabhängig vom Modus einstellbar.
- [x] **KI-47 · Wechsel auf Auto** – Das Zurücksetzen auf 20 °C vor dem Abschalten des Raumeinflusses wurde im Betrieb bestätigt.
- [x] **KI-48 · Öffentlicher Installationstest** – Der Betreiber hat die Installation über den Marketplace bestätigt.
- [x] **KI-49 · Wechsel auf Heizen** – Beim Wechsel von Auto auf Heizen startet der Regler mit dem gültigen BT50-Wert.
- [x] **KI-50 · Brauchwasserlaufzeit** – Der unveränderte Stundenzähler I1493 ist bestätigt. Auch der zugehörige lokale Zuschlag ist bestätigt (KI-53).
- [x] **KI-51 · COP und Statistik** – Der Betreiber hat die COP-Anzeige, das Verhalten im Stillstand und die Statistik geprüft und als gelöst bestätigt.
- [x] **KI-52 · Filtertaster** – Sperre bei fehlendem Filteralarm und Anzeige auf der Dashboard-Karte bestätigt.
- [x] **Umschaltventil und Unterzähler** – I2196 zeigt 0 als Heizung und 1 als Brauchwasser. I2408 erscheint unter den regulären Sensoren der VVM.
- [x] **Bestätigte Sensoren** – Verdichter Status Detail, Gradminuten, Taupunkttemperatur, angeforderte Verdichterfrequenz, Abtauung, Kondensatordruck, Verdichterstunden und Starts sind regulär sichtbar. Die Stundenquelle ist bestätigt. Die historische Korrektur bleibt individuell.
- [x] **Frühere Entfernungen** – I301, I302, I551, I1481, I1802 und I1902 sind weiter außer Betrieb.

- [x] **KI-53 · Korrektur Brauchwasser** – Der getrennte Zuschlag für I1493 ist im Betrieb bestätigt.

- [x] **KI-54 · Symbole und Farben** – Die Symbole aller drei Geräte werden laut Rückmeldung zum Livetest von RC5 wie gewünscht dargestellt.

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
