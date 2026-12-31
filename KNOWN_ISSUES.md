# Offene Prüfungen und bekannte Einschränkungen

Diese Liste ist das Arbeitsblatt für den Praxistest nach v0.5.0. **P1** bedeutet, dass ein angezeigter Wert falsch verstanden werden könnte. **P2** betrifft eine noch ungeprüfte Zuordnung oder Wirkung. **P3** betrifft Bedienung, Installation oder zusätzliche Laufzeitfälle.

## P1 — Messwerte, Zähler und COP

### KI-01 — Eintrittsluft BT77 liefert den ungültigen Rohwert -32768

**Betroffen:** Register 364, S135-BT77.

**Stand:** NIBE beschreibt BT77 als Eintrittsluftfühler; die Matrix gibt s16 mit Faktor 10 an. `-32768` ist ein ungültiger Sentinel. Die Integration behandelt ihn nun als nicht verfügbar. Ein anderer Faktor ist keine passende Korrektur. Das installierte System nennt VVM S320, F2050-6 und ERS10-400, nicht S135.

**Prüfen:** Ist ein S135 installiert und im VVM als Zubehör aktiviert? Rohwörter von Register 364 und Anzeige von BT77 zum selben Zeitpunkt notieren. Wenn kein S135 vorhanden ist, ist „nicht verfügbar“ erwartbar.

### KI-02 — Register 2305 zeigt unplausible elektrische Leistung

**Betroffen:** „Elektrische Leistung aktuell“, Register 2305, jetzt dem F2050-6 zugeordnet.

**Stand:** Gemeldet wurden `22.282,24 kW`, während als passende Anzeige `2842,0 kWh` genannt wurde. Leistung und Energie sind unterschiedliche Größen. Adresse, Datentyp `u32`, Faktor 100, Wortreihenfolge und Anzeigezuordnung sind nicht als passende Kombination bestätigt.

**Prüfen:** Menüpfad, vollständigen Anzeigetext und Einheit notieren. `raw_words`, dekodierten Rohwert, HA-Wert und Regleranzeige gleichzeitig erfassen. Modell und Firmware dokumentieren. Einheit oder Faktor erst nach einem eindeutigen Abgleich ändern.

### KI-03 — Register 2180 ist kein bestätigter elektrischer Gesamtverbrauch

**Betroffen:** „Gesamtenergie EME20“, Register 2180.

**Stand:** NIBEs S-Series-Modbusliste führt die Adresse in der EME20/Solar-PV-Gruppe. Deshalb wird sie nicht als thermische Gesamtenergie oder elektrischer Verbrauch interpretiert. Die Integration zeigt sie an, damit der Wert am VVM geprüft werden kann.

**Prüfen:** Register 2180 mit der dazugehörigen PV-/EME20-Anzeige sowie Rohwörtern vergleichen. Erst danach die Bedeutung für diese Anlage dokumentieren.

### KI-04 — Langzeit-COP nutzt integrierte elektrische Leistung

**Betroffen:** Gesamtenergiezähler 1575/1577, Leistungsregister 2166 und daraus berechnete Energie/COP-Sensoren.

**Stand:** 1575 und 1577 sind kumulierte thermische Zähler für Warmwasser und Heizung. NIBE dokumentiert 2166 als momentan verwendete elektrische Leistung inklusive Verdichter und Zusatzheizung. Die Integration summiert Änderungen der Wärmezähler und integriert 2166 trapezförmig. Die Sensoren „Thermische Energie seit Integration“, „Elektrische Energie seit Integration“ und „COP Langzeit (seit Integration)“ beginnen beim ersten gültigen gemeinsamen Messpunkt und bleiben über Home-Assistant-Neustarts gespeichert. Messintervalle über 120 Sekunden sowie Intervalle mit fehlenden Quellen oder rückwärts laufenden Wärmezählern werden auf beiden Seiten ausgelassen. Es ist kein Lebenszeit-COP und keine Messung vor der Installation.

**Prüfen:** Register 2166 bei Verdichter aus/ein gegen die Anzeige vergleichen. Über mehrere Stunden 1575/1577, 2166 und beide seit-Integration-Sensoren protokollieren. Nach einem HA-Neustart prüfen, ob der gespeicherte Zeitraum fortläuft. Bei Modbus-Ausfall oder Sensorfehler kontrollieren, dass die nächste lange Lücke nicht in den COP einfließt.

### KI-05 — Aktueller COP ist weiterhin vorläufig

**Betroffen:** `COP aktuell (vorläufig)`, 1806 / 2305.

**Stand:** Die Systemgrenze von 1806 ist offen und 2305 war unplausibel. Der Wert dient nur zur Diagnose.

**Prüfen:** Beide Rohwerte, Einheiten und gleichzeitige Anlagenanzeigen dokumentieren. Bis zur Bestätigung nicht zur Regelung oder Effizienzbewertung verwenden.

### KI-06 — ERS-Wärmerückgewinnung ist ein Temperatur-Schätzwert

**Betroffen:** „Wärmerückgewinnung (berechnet)“.

**Berechnung:** `100 * (Zuluft BT22 - Außenluft BT23) / (Abluft BT20 - Außenluft BT23)`.

**Stand:** Bypassbetrieb, Nachheizung und Sensorlage können den Wert beeinflussen. Werte werden nicht auf 0–100 % begrenzt.

**Prüfen:** Bei stabilem Betrieb, geschlossenem Bypass und ohne Nachheizung die drei Sensorwerte sowie den angezeigten Prozentwert notieren. Abweichungen zur erwarteten Wärmerückgewinnung samt Betriebszustand protokollieren.

## P2 — Status und Datenzuordnung

### KI-07 — Matrixzeile 24 ist BT63-Temperatur, kein Ein/Aus-Zustand

**Betroffen:** Register 72, Matrixzeile 24 laut bereitgestellter CSV.

**Stand:** Die Matrix nennt „Zusatzheizung (BT63)“, s16, Faktor 10, °C. Diese Zuordnung bleibt als Temperaturfühler umgesetzt. Register 1029 heißt in NIBEs S-Series-Dokumentation „Add. heat steps“; dessen Rohwert ist sichtbar und der abgeleitete Status wird bei einem Wert größer 0 aktiv.

**Prüfen:** BT63-Temperatur gegen Regleranzeige vergleichen. Register 1029 in klaren Zuständen „Zusatzheizung aus/ein“ erfassen. Falls mit Zeile 24 ein anderer Eintrag gemeint war, den genauen Matrixtitel oder Registerwert festhalten.

### KI-08 — Verdichterstatus Register 141 live bestätigen

**Betroffen:** F2050-6, Input Register 141.

**Stand:** Nutzer-Livetest bestätigt 0=Aus und 1=An; der Wert wird als on/off-Sensor angezeigt und nicht als Hz-Frequenz.

**Prüfen:** Rohwert 141 mit Reglerstatus vergleichen, wenn der Verdichter aus und in Betrieb ist. Andere Werte würden den Sensor als unavailable markieren und müssen separat eingeordnet werden.

### KI-09 — Raumtemperatur 26 und gedämpfte Außentemperatur 37

**Betroffen:** VVM S320, Input Register 26 und 37.

**Stand:** 26 ist `Roomsensor 1-1`, s16/10 °C. 37 heißt in der CSV „Mittlere Temperatur (BT1)“ und wird als gedämpfte/mittlere Außentemperatur angezeigt.

**Prüfen:** Temperaturwerte mit VVM-Betriebsinformation vergleichen. Für 26 prüfen, ob der passende Raumfühler installiert und aktiviert ist; für 37 die angezeigte Mittelungs-/Dämpfungsdauer am Gerät notieren.

### KI-10 — Zusatzheizungszähler und Zusatzheizungsstatus 1025/1029

**Betroffen:** 1025 (Stunden) und 1029 (Rohwert der Stufen).

**Stand:** NIBE dokumentiert 1025 als Gesamtbetriebszeit Zusatzheizung mit Faktor 10 Stunden und 1029 als Anzahl Zusatzheizungsstufen. Beide sind read-only. Der binäre Status aus 1029 ist abgeleitet und noch nicht live bestätigt.

**Prüfen:** Laufzeit 1025 vor und nach einer Zusatzheizungsphase abgleichen. 1029 im ausgeschalteten Zustand und bei aktiver Zusatzheizung aufnehmen; prüfen, ob 0 bzw. größer 0 die tatsächliche Aktivität abbildet.

### KI-11 — ERS-Eingabefelder einzeln am Anlagenregler prüfen

**Betroffen:** Abluft 1021–1025, Zuluft 1038–1042, minimale Fortlufttemperatur 1043 sowie Filterintervall 119.

**Stand:** Eingaben erscheinen als Boxen und werden nur bei aktivierter Opt-in-Option schreibbar. Prozentbereiche sind aus der Matrix übernommen; 1043 ist 0–10 °C. Filterintervall 119 ist laut ERS-Handbuch in Monaten, 1–24, Standard 3. 1044 Bypasstemperatur bleibt read-only.

**Prüfen:** Vor einem Schreiben alle aktuellen Werte und Rohwörter notieren. Danach nur einen Wert zugleich um einen kleinen Betrag ändern. Regleranzeige, HA-Eingabewert und Modbus-Readback vergleichen und den ursprünglichen Wert wiederherstellen, sofern gewünscht.

### KI-12 — Mehr Brauchwasser Einmalaktion 697

**Betroffen:** VVM S320 Holding Register 697 und Dauer 225.

**Stand:** Die Taste schreibt genau einmal 1 und sendet weder wiederholte Werte noch ein Reset. Die Anlage soll 697 selbst nach Ablauf der eingestellten Dauer auf 0 setzen. Die tatsächliche Schreibwirkung ist noch nicht live bestätigt.

**Prüfen:** Mit deaktivierter Option kontrollieren, dass keine Taste angeboten wird. Nach bewusstem Aktivieren Ausgangswert und Dauer notieren, einmal drücken, Reglerwirkung und Readback beobachten, danach prüfen, ob die Anlage selbst zurücksetzt. Nicht mehrfach drücken, solange der erste Vorgang läuft.

### KI-13 — PV-Schalter 1069/1070

**Betroffen:** PV-Einfluss Heizung und Brauchwasser.

**Stand:** Als 0/1-Schalter umgesetzt; nur nach Opt-in schreibbar.

**Prüfen:** Status am Regler und Rohwert notieren. Jeden Kanal einzeln schalten, Readback und sichtbare Anlagenwirkung vergleichen.

### KI-14 — Filteralarm 119

**Betroffen:** Filterwechsel-Erinnerungsintervall und Filteralarm.

**Stand:** 119 ist ein Monate-Eingabefeld, standardmäßig 3. Ein separates Alarmregister ist in der geprüften Matrix nicht als passender Filteralarm belegt.

**Prüfen:** Intervall gegen ERS-Menü vergleichen. Prüfen, ob ein Filterhinweis in der Alarm-/Meldungsliste erscheint und ob sich dafür ein eigenes Register im Export findet.

### KI-15 — F2050-Ventilator bleibt möglicherweise bei 0 rpm

**Betroffen:** 557, Kandidaten 556, 1968 und 1974.

**Stand:** 557 bleibt als nomineller rpm-Sensor. 556, 1968 und 1974 sind rohe Diagnosewerte ohne bestätigte Einheit/Skalierung.

**Prüfen:** Alle Werte bei Kompressor aus/ein und tatsächlichem Ventilatorlauf aufnehmen und mit Anzeige oder Typenschild-/Servicewert vergleichen. Noch keinen Kandidaten als rpm umbenennen.

### KI-16 — 2408 und 2305 Wortfolge/Zuordnung

**Betroffen:** Inneneinheit-Unterzähler 2408 und Elektrische Leistung aktuell 2305.

**Stand:** 2408 ist laut Nutzer-Livetest als Komponenten-Unterzähler bestätigt. Ältere NIBE-Listen nennen einen abweichenden Komponentenwert; nicht addieren. Die little-Wortreihenfolge ist an 11 und 1489 bestätigt, nicht an jedem 32-Bit-Wert.

**Prüfen:** 2408 und 2305 Rohwörter und Anzeigen gleichzeitig abgleichen. Einheit, Skalierung und Zähler-/Leistungsgrenze pro Register dokumentieren.

### KI-17 — Verdichterlaufzeit 1491 hat widersprüchliche Angaben

**Betroffen:** F2050-6 Gesamtbetriebszeit Verdichter.

**Stand:** Export nennt u32/Faktor 1 h; NIBE-Unterlagen nennen einen abweichenden Faktor und Datentyp.

**Prüfen:** Rohwörter und Reglerlaufzeit gleichzeitig aufnehmen. Wachsen und Größenordnung dokumentieren. Decoder erst dann ändern.

### KI-18 — UWP-Modi 783/799 sind rohe Werte

**Betroffen:** Heizungspumpe 783 und Brauchwasserpumpe 799.

**Stand:** Die Sensoren sind read-only; enum mapping für VVM S320 ist nicht bestätigt.

**Prüfen:** VVM-Anzeige und Rohwert in mehreren Betriebszuständen vergleichen. Bis dahin keine Auto/Ein/Aus-Auswahl daraus erstellen.

## P3 — Home Assistant und Bedienung

### KI-19 — Neue Version auf Home Assistant Core 2026.12.4 starten

**Betroffen:** Setup, Plattformimport und Option Flow.

**Stand:** v0.4.1 enthält Korrekturen für blockierenden Plattformimport, ungültige RPM-Sensorklasse und Options-Flow-Eigenschaft. v0.5.0 erweitert die Plattformen um Button und weitere Sensoren.

**Prüfen:** Integration neu laden und Core-Log auf Importfehler prüfen. Danach mehrere Pollzyklen, Verbindungsabbruch und Wiederkehr beobachten. `last_successful_coordinator_update` und `failed_register_blocks` mit dem Log abgleichen.

### KI-20 — Generic Thermostat zurückgestellt

**Betroffen:** Klimaentität VVM S320.

**Stand:** Nutzerentscheidung: vorerst nur Status anzeigen. Generic Thermostat benötigt einen passenden Temperatursensor und einen bestätigten schaltbaren Heizausgang; beides ist noch nicht festgelegt.

**Prüfen:** Vor späterer Umsetzung konkrete Temperatur-Entity und Ein/Aus-Ausgang am VVM benennen und deren Schreibwirkung bestätigen.

## In v0.4.0 nicht mehr aktive Entitäten

- Register 301/302 (Matrixzeilen 72/73): ersetzt durch aktuelle Frequenz 1803 und angeforderte Frequenz 1854.
- Register 551 (BP9), 1481 (Sauggas), 1802 (Niederdruck) und 1902 (Niederdruckfühler-Rohwert): wegen doppelter, ungültiger oder nicht nutzbarer Werte aus der aktiven Integration entfernt.

## Messprotokoll

| Feld | Eintrag |
|---|---|
| Datum/Uhrzeit | |
| Modell und Firmware | |
| Betriebszustand am Regler | |
| Regler-Menü und angezeigter Text | |
| Reglerwert und Einheit | |
| HA-Entity und angezeigter Wert | |
| Registertyp und Adresse | |
| `raw_words` / Rohwortfolge | |
| Ergebnis / nächste Änderung | |

Die vollständige Matrix liegt in [registermatrix.csv](registermatrix.csv). Werte aus einer anderen Anlage oder Firmware bitte als Fremdvergleich markieren und nicht als Live-Bestätigung übernehmen.
