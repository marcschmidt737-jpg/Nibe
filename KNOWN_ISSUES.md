# Offene Prüfungen und bekannte Einschränkungen

Diese Liste ist als Arbeitsblatt für die Praxisprüfung gedacht. Die Priorität beschreibt, was zuerst geklärt werden sollte: **P1** kann zu einer irreführenden Messwertanzeige führen; **P2** betrifft eine noch nicht bestätigte Zuordnung oder Skalierung; **P3** betrifft Bedienung, Installation oder zusätzliche Betriebsfälle.

## P1 — Messwerte und Einheiten

### KI-01 — Stundenwerte bleiben zeitweise unverändert; Pollingstatus prüfen

**Betroffen:** Register 2283 (Heizung), 2285 (Warmwasser) und der Summensensor „Erzeugte thermische Energie letzte Stunde“.

**Bekannt:** Seit v0.4.0 heißen die Werte wieder „letzte Stunde“. NIBE beschreibt 2283/2285 als Stundenwerte, daher kann der Messwert zwischen Log-Updates stehen bleiben. Der Coordinator fragt alle 30 Sekunden ab und stellt jetzt das Attribut last_successful_coordinator_update bereit.

**Prüfschritte:**

- Am Regler die genaue Bezeichnung und Einheit der Heizungs- und Warmwasser-Energieanzeigen notieren.
- Wenn der Wert 21 Minuten gleich bleibt, zuerst last_successful_coordinator_update und failed_register_blocks ansehen.
- Wenn die Updatezeit fortschreitet, aber nur 2283/2285 gleich bleiben, die nächste Stunden-/Loggrenze abwarten und dann mit Reglerwerten vergleichen.
- Wenn auch die Updatezeit stehen bleibt, Core-Log, Modbus-Verbindung und fehlerhafte Registerblöcke erfassen.

### KI-02 — 2842,0 kWh ist noch keiner Registerquelle zugeordnet

**Betroffen:** Vom Nutzer gemeldete VVM-S320-Anzeige `2842,0 kWh`; Register 2305 wird derzeit als aktuelle Leistung in kW geführt.

**Bekannt:** kWh ist Energie, kW ist Leistung. Die Werte sind deshalb nicht direkt vergleichbar. Ein bloßes Ändern von Einheit oder Faktor wäre unbelegt.

**Prüfschritte:**

- Den exakten Menüpfad und vollständigen Anzeigetext am Regler notieren.
- Festhalten, ob der Regler die Zahl als Energie, Leistung, Tageswert, Gesamtwert oder Zeitraumwert bezeichnet.
- Falls über Modbus auffindbar, Registeradresse, Registertyp, rohe 16-Bit-Wörter und Zeitpunkt notieren.
- Erst danach entscheiden, ob 2842,0 kWh ein anderes Register, eine andere Periode oder eine andere Größe ist.

### KI-03 — Register 2305 zeigt einen unplausiblen Leistungswert

**Betroffen:** Register 2305, derzeit „Elektrische Leistung aktuell“ in kW.

**Bekannt:** Beim Live-Test wurde `22.282,24 kW` gemeldet. Dieser Wert ist für die Anlage unplausibel. Das ist nicht automatisch dieselbe Messgröße wie die separat genannte Anzeige `2842,0 kWh`.

**Prüfschritte:**

- Rohwörter, dekodierten Rohwert, angezeigten HA-Wert und Regleranzeige gleichzeitig notieren.
- Prüfen, ob `u32`, Faktor 100 und Wortreihenfolge für 2305 auf dem konkreten Gerät passen.
- Modell und Firmwarestand des VVM S320/F2050 festhalten.
- Einheit, Faktor oder Registerzuordnung erst nach bestätigtem Abgleich ändern.

### KI-04 bis KI-06 — Frühere Entities in v0.4.0 entfernt

Diese Einträge sind geschlossen und stehen nicht mehr auf der aktiven Prüfliste. Register 1481 (Sauggas) und 1802 (Niederdruck) lieferten nicht nutzbare Live-Werte. Die Register 301/302 (Matrixzeilen 72/73) wurden auf Wunsch entfernt; für aktuelle bzw. angeforderte Frequenz bleiben 1803 und 1854 aktiv. Die Gründe bleiben in der Registermatrix dokumentiert.

## P2 — Datentypen, Skalierung und Bedeutung

### KI-07 — Register 1491 hat widersprüchliche Datentyp-/Faktorangaben

**Betroffen:** Register 1491, Laufzeitstunden.

**Bekannt:** Die CSV führt `u32` und Faktor 1 h. NIBE-Unterlagen nennen einen abweichenden Faktor und je nach Tabelle `s32` oder `u32`.

**Prüfschritte:**

- CSV-Version und NIBE-Dokumentversion des konkreten Geräts festhalten.
- Rohwörter und Reglerlaufzeit gleichzeitig notieren.
- Prüfen, ob der Wert plausibel wächst und ob Vorzeichen bzw. Faktor passen.
- Erst danach die Decoderdefinition korrigieren.

### KI-08 — Wortreihenfolge ist nur für zwei 32-Bit-Werte bestätigt

**Betroffen:** 32-Bit-Werte 1491, 2305 und 2408.

**Bekannt:** `little` wurde live für Register 11 und 1489 bestätigt. Das ist noch kein Beleg, dass jede 32-Bit-Quelle dieselbe Zuordnung und Skalierung hat.

**Prüfschritte:** Rohwörter und unabhängige Referenzwerte für 1491, 2305 und 2408 erfassen; beide Wortreihenfolgen nur rechnerisch vergleichen und die passende Variante am bekannten Reglerwert belegen.

### KI-09 — Register 2408 gegenüber älterer NIBE-Liste

**Betroffen:** Leistungs-Komponentenwert 2408.

**Bekannt:** Die gelieferte CSV und die Entity-Referenz-ID stützen Adresse 2408. Eine ältere NIBE-S-Series-Liste nennt an dieser Stelle 2307.

**Prüfschritte:** CSV-/Dokumentversion, Modell und Firmware notieren; Entity-Referenz-ID und Rohwörter mit der Regleranzeige abgleichen. 2307 und 2408 nicht addieren oder gleichsetzen, bevor die Geräteversion geklärt ist.

### KI-10 — Register 1806 ist keiner sicheren Leistungsgrenze zugeordnet

**Betroffen:** `Thermische Leistung aktuell`, Register 1806.

**Bekannt:** Die thermische Systemgrenze ist nicht eindeutig belegt. Der Wert geht auf Nutzerwunsch in den als vorläufig markierten COP-Sensor ein; der COP ist bis zur Verifikation keine belastbare Effizienzkennzahl.

**Prüfschritte:** Rohwert und Einheit mit passender NIBE-Dokumentation sowie gleichzeitigem Betrieb abgleichen; dokumentieren, welche Komponenten in der Leistung enthalten sind.

## P2 — Zustände und Rohcodes

### KI-11 — Ventilationsmodus 104 passt nicht eindeutig zu den Lüfterstufen

**Betroffen:** ERS10-400, Register 104, Abluft und Zuluft.

**Bekannt:** Beim Live-Test war Register 104 `0`, während die Anlage 40 % Zuluft und 38 % Abluft meldete. Daraus lässt sich kein sicherer Enum für Register 104 ableiten.

**Prüfschritte:** Bei ausgeschalteter Lüftung und mehreren bekannten Lüftungszuständen jeweils Register 104, Lüfterprozente und Reglertext erfassen. Keine Betriebsart aus dem Rohwert 0 ableiten, bis mehrere Zustände verglichen sind.

### KI-12 — Unbekannte Codes bei 694, 1129 und 1484

**Betroffen:** Warmwasserkomfort 694, Warmwasser-Betriebsmodus 1129 und Verdichterstatus 1484.

**Bekannt:** Die Integration gibt diese Werte als Zahlen aus. Eine vollständige, modell- und firmwarepassende Enum-Liste ist nicht bestätigt.

**Prüfschritte:** Rohwerte für klar erkennbare Reglerzustände sammeln (z. B. Warmwasserbereitung aktiv/inaktiv, Verdichter aus/ein, Abtauung). Pro Zustand Reglertext, Rohwert, Registertyp, Adresse und Firmware protokollieren. Bis zur Bestätigung keine Enum-Texte oder Binärsensorlogik ergänzen.

### KI-13 — COP ist vorläufig und nicht für Regelung freigegeben

**Betroffen:** COP aktuell (vorläufig), berechnet als Register 1806 geteilt durch 2305.

**Bekannt:** Die Berechnung ist implementiert. Die Systemgrenze von 1806 und der zuvor unplausible elektrische Leistungswert 2305 sind nicht bestätigt. Der Sensor ist ein vorläufiger Rechenwert, keine geprüfte Effizienzkennzahl.

**Prüfschritte:** Zuerst 2305 und 1806 separat gegen Regleranzeige und Rohwörter verifizieren. Danach Systemgrenze und Zeitperiode beider Leistungen dokumentieren. Bis dahin den COP nicht zur Steuerung oder Leistungsbewertung verwenden.

## P3 — Betrieb und Installation

### KI-14 — Laufzeitverhalten auf der Zielversion prüfen

**Betroffen:** Home Assistant Core 2026.12.4 und native Modbus-Integration.

**Bekannt:** Seit v0.4.1 werden Plattformmodule vor dem Weiterleiten im Executor vorgeladen, um den synchronen Modulimport im Event-Loop zu vermeiden. Der HA-Log-Screenshot zeigte diesen Import als blockierenden Aufruf.

**Prüfschritte:** v0.4.1 installieren, Integration neu laden und prüfen, ob der Eintrag startet und die Sensorplattform angelegt wird. Danach Verbindungsabbruch und Wiederkehr, mehrere Pollzyklen sowie einen nicht erreichbaren Registerblock beobachten. Entity-Attribute `last_successful_coordinator_update` und `failed_register_blocks` mit dem Log abgleichen. Die Integration gibt 2026.9.0 als Mindestversion an; die Zielanlage läuft mit Core 2026.12.4.

### KI-15 — Branding nach Update in beiden Ansichten prüfen

**Betroffen:** Integrationsübersicht und Übersichtsseite der NIBE-Integration.

**Prüfschritte:** Integration auf die Version mit `brand/icon.png` aktualisieren und die beiden Ansichten nach HA-/Frontend-Neuladen prüfen. Falls das Symbol weiter fehlt, installierten Integrationspfad und Cache-/Neuladeverhalten notieren.

### KI-16 — Schreibpfad standardmäßig deaktiviert und noch nicht live geprüft

**Betroffen:** Opt-in-Steuerungen 56, 119, 225, 697, 1069 und 1070.

**Bekannt:** Register 56 hat in den geprüften NIBE-Unterlagen bestätigte Werte 0–2. Die weiteren Steuerungen wurden auf Nutzerwunsch mit engen Grenzen ergänzt, aber noch nicht am konkreten Geräte- und Firmwarestand live geprüft. Der Opt-in-Schalter bleibt standardmäßig aus; Schreibvorgänge werden zurückgelesen.

**Prüfschritte:** Zuerst Regleranzeigen und Rohwerte ohne Schreiben dokumentieren. Danach bei ausdrücklicher eigener Entscheidung die Opt-in-Option aktivieren und jeweils nur einen Wert ändern. Reglerwirkung und Modbus-Readback protokollieren.

## P2 — Neue Register und deren Bedeutung

### KI-17 — Register 697 kann mehr als an/aus bedeuten

**Betroffen:** Mehr-Brauchwasser-Schalter 697 und Dauer 225.

**Bekannt:** Die Integration nutzt auf Nutzerwunsch für 697 0=aus/1=an und für 225 30–120 Minuten. Das NIBE VVM-S320-Handbuch beschreibt „Mehr Brauchwasser“ als Aus, Einmalerhöhung und auswählbare Zeiträume. Die Werte 0/1 und die Dauer in Minuten müssen deshalb mit dem konkreten Modbus-Readback verglichen werden. Schreiben ist Opt-in und range-limitiert.

**Prüfschritte:** Aktuelle Registerwerte vor Änderung notieren, auf Reglerseite Mehr-Brauchwasser kontrollieren und nur nach Sicherung der Ausgangswerte einen einzelnen Opt-in-Test durchführen. Prüfen, ob der Reglerwert nach dem Schreiben erhalten bleibt oder auf einen anderen Zeitcode normalisiert wird.

### KI-18 — PV-Register 1069/1070 live gegen die Regleroptionen prüfen

**Betroffen:** PV-Einfluss Heizung und Warmwasser.

**Bekannt:** CSV-Bereich und Nutzerangabe sind 0/1. Die Register sind Holding-Register; der Schreibzugriff ist nur explizit aktiviert und nicht Teil des Standardbetriebs.

**Prüfschritte:** Status am Regler und Rohwert für beide Register erfassen. Danach jeweils nur einen Kanal einzeln schalten und Readback sowie sichtbare Anlagenwirkung prüfen.

### KI-19 — UWP-Modi 783/799 sind rohe Holding-Werte

**Betroffen:** UWP Heizung 783 und UWP Warmwasser 799.

**Bekannt:** Beide erscheinen als read-only numerische Sensoren, nicht als Pumpen-Schalter. NIBE führt für 783 bei SMO S40 0=Auto/1=Manuell; das ist keine Bestätigung für den VVM S320. Für 799 wurde kein passender Enum gefunden.

**Prüfschritte:** Regleranzeige, Rohwert und jeweilige Pumpenbetriebszustände erfassen. Bis zur passenden VVM-Dokumentation 0/1 als Rohcode anzeigen und nicht als tatsächliche Pumpen-Ein/Aus-Zustände interpretieren.

### KI-20 — Filterintervall 119 und Filteralarm

**Betroffen:** Filterwechsel-Erinnerungsintervall (Modbus 119), Matrixzeile 352.

**Bekannt:** Das VVM-S320-Handbuch bestätigt eine Filter-Erinnerung in Menü 1.2.6, nennt in der gefundenen Passage aber keinen Modbus-Alarmcode. Die CSV führt für 119 den Bereich 1–24 und Standard 3 ohne Einheit; „Monate“ ist die wahrscheinliche, aber live noch zu bestätigende Einheit.

**Prüfschritte:** Reglerwert in Menü 1.2.6 mit 119 vergleichen, Einheit und Erinnerungszeitraum dokumentieren. Prüfen, ob ein Filterhinweis in der Alarm-/Meldungsliste erscheint; kein eigenes Filter-Binärsignal aus 119 ableiten.

### KI-21 — F2050-Ventilator bleibt auf 0 rpm

**Betroffen:** Register 557, dazu rohe Kandidaten 556, 1968 und 1974.

**Bekannt:** 557 bleibt als nomineller U/min-Wert aktiv. Die Matrix listet 1968/1974 als weitere Ventilatordrehzahlwerte, aber ohne Einheit und Faktor; 556 ist ein Status-Rohwert.

**Prüfschritte:** Alle vier Werte mit Kompressor aus/ein und tatsächlichem Ventilatorlauf erfassen. Rohwörter und aktuelle Drehzahlanzeige am F2050 notieren. Erst einen Kandidaten als rpm umbenennen, wenn Einheit und Skalierung am Gerät bestätigt sind.

### KI-22 — Register 364 gehört zu S135-Eintrittsluft, nicht zum F2050-Verdampfer

**Betroffen:** Matrixzeile 94, Modbus 364 (S135-BT77).

**Bekannt:** NIBE beschreibt BT77 am S135 als Eintrittsluft. Der F2050-Verdampferfühler ist BT16/1622. Der angeschlossene ERS10-400 ist nicht automatisch ein S135.

**Prüfschritte:** Im Anlagenmenü prüfen, ob tatsächlich ein S135 installiert ist. Register 364 nur dann als verfügbaren Sensor werten, wenn S135-BT77 vorhanden ist; sonst ist „nicht verfügbar“ erwartbar.

### KI-23 — Generic Thermostat bleibt zurückgestellt

**Betroffen:** VVM S320 Klima-/Heizungsentität.

**Bekannt:** Der Nutzer hat für diese Runde „nur Status anzeigen“ gewählt. Home Assistant Generic Thermostat braucht einen Temperatur-Sensor und einen schaltbaren Heizausgang; diese konkreten Entity-IDs/Register wurden nicht festgelegt. Deshalb wurde keine Klimasteuerung implementiert.

**Prüfschritte:** Vor einer späteren Umsetzung Zieltemperaturquelle und bestätigten Ein/Aus-Ausgang angeben. Home Assistant Generic Thermostat arbeitet mit Sensor plus Schalter und unterstützt HVAC-Modi heat/cool/off.

## In v0.4.0 aus aktiven Entities entfernt

- 301/302 (Matrixzeilen 72/73): ersetzt durch 1803 aktuell und 1854 angefordert.
- 551 BP9: identische Anzeige zu BP8, auf Nutzerwunsch entfernt.
- 1481 Sauggas: zuletzt ungültiger Rohwert, entfernt.
- 1802 Niederdruck und 1902 Niederdruckfühler-Rohwert: nicht verfügbar bzw. dauerhaft 0, entfernt.

## Protokollvorlage für jeden Messpunkt

Für einen belastbaren Abgleich bitte pro Messpunkt möglichst diese Angaben festhalten:

| Feld | Eintrag |
|---|---|
| Datum/Uhrzeit | |
| Gerät, Modell und Firmware | |
| Betriebszustand am Regler | |
| Regler-Menü und angezeigter Text | |
| Reglerwert und Einheit | |
| HA-Entity und angezeigter Wert | |
| Registertyp und Adresse | |
| `raw_words` / Rohwortfolge | |
| Erwartete Interpretation | |
| Ergebnis / nächste Änderung | |

Werte aus einer anderen Anlage oder Firmware nicht ohne Kennzeichnung als Bestätigung übernehmen. Offene Quellen bleiben bis zum Abgleich read-only.
