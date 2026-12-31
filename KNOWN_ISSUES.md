# Offene Prüfungen und bekannte Einschränkungen

Diese Liste ist als Arbeitsblatt für die Praxisprüfung gedacht. Die Priorität beschreibt, was zuerst geklärt werden sollte: **P1** kann zu einer irreführenden Messwertanzeige führen; **P2** betrifft eine noch nicht bestätigte Zuordnung oder Skalierung; **P3** betrifft Bedienung, Installation oder zusätzliche Betriebsfälle.

## P1 — Messwerte und Einheiten

### KI-01 — Energiesensoren heißen „heute“, Quellregister sind als Stundenwerte beschrieben

**Betroffen:** Register 2283 (Heizung), 2285 (Warmwasser) und der Summensensor „Erzeugte thermische Energie heute“.

**Bekannt:** Die Integration zeigt die gewünschte Bezeichnung „heute“. Die NIBE-Unterlagen beschreiben 2283 und 2285 als erzeugte Energie der letzten bzw. aktuellen Stunde. Eine Umrechnung oder Tagesaufsummierung wurde nicht implementiert.

**Prüfschritte:**

- Am Regler die genaue Bezeichnung und Einheit der Heizungs- und Warmwasser-Energieanzeigen notieren.
- 2283 und 2285 sowie die HA-Summe zu mindestens drei Zeitpunkten erfassen: vor und nach einer Stunde sowie an einem Tageswechsel.
- Prüfen, ob Werte stündlich, fortlaufend oder täglich zurückgesetzt werden.
- Falls es Stundenwerte sind, die Sensoren wieder „letzte Stunde“ nennen oder eine echte Tagesaufsummierung mit dokumentierter Reset-Zeit spezifizieren.

### KI-02 — 2842,0 kWh ist noch keiner Registerquelle zugeordnet

**Betroffen:** Vom Nutzer gemeldete VVM-S320-Anzeige `2842,0 kWh`; Register 2305 wird derzeit als aktuelle Leistung in kW geführt.

**Bekannt:** kWh ist Energie, kW ist Leistung. Die Werte sind deshalb nicht direkt vergleichbar. Ein bloßes Ändern von Einheit oder Faktor wäre unbelegt.

**Prüfschritte:**

- Den exakten Menüpfad und vollständigen Anzeigetext am Regler notieren.
- Festhalten, ob der Regler die Zahl als Energie, Leistung, Tageswert, Gesamtwert oder Zeitraumwert bezeichnet.
- Falls über Modbus auffindbar, Registeradresse, Registertyp, rohe 16-Bit-Wörter und Zeitpunkt notieren.
- Erst danach entscheiden, ob 2842,0 kWh ein anderes Register, eine andere Periode oder eine andere Größe ist.

### KI-03 — Register 2305 zeigt einen unplausiblen Leistungswert

**Betroffen:** Register 2305, aktuell als „Aktuelle elektrische Leistungsaufnahme“ in kW dargestellt.

**Bekannt:** Beim Live-Test wurde `22.282,24 kW` gemeldet. Dieser Wert ist für die Anlage unplausibel. Das ist nicht automatisch dieselbe Messgröße wie die separat genannte Anzeige `2842,0 kWh`.

**Prüfschritte:**

- Rohwörter, dekodierten Rohwert, angezeigten HA-Wert und Regleranzeige gleichzeitig notieren.
- Prüfen, ob `u32`, Faktor 100 und Wortreihenfolge für 2305 auf dem konkreten Gerät passen.
- Modell und Firmwarestand des VVM S320/F2050 festhalten.
- Einheit, Faktor oder Registerzuordnung erst nach bestätigtem Abgleich ändern.

### KI-04 — Register 1481 liefert einen ungültigen Sauggaswert

**Betroffen:** Sauggastemperatur BT17, Register 1481.

**Bekannt:** Der Live-Rohwert `-32760` (`0x8008`) ergibt mit `s16` und Faktor 10 `-3276,0 °C`. Die Integration markiert den Wert deshalb als nicht verfügbar. Für dieses Muster ist in den gefundenen NIBE-Unterlagen keine belastbare Bitmaske dokumentiert.

**Prüfschritte:**

- Rohwörter und Status notieren, wenn die Anlage sicher in unterschiedlichen Betriebszuständen läuft.
- Mit Regleranzeige und weiteren BT17-/Sauggasquellen vergleichen.
- Prüfen, ob der Rohwert dauerhaft ein Fehler-/Nichtverfügbar-Marker oder ein korrekt interpretierter Messwert ist.
- Keine Bitmaske oder Ersatztemperatur eintragen, bevor NIBE-Dokumentation oder wiederholte Praxisdaten das belegen.

### KI-05 — Register 1802 liefert den s16-Minimalwert und hat einen Namenskonflikt

**Betroffen:** Niederdruckwert, Register 1802.

**Bekannt:** Der Live-Rohwert `-32768` ergibt bei Faktor 10 `-3276,8 bar` und wird als nicht verfügbar behandelt. Die CSV nennt BP8; eine NIBE-Unterlage bezeichnet Adresse 1802 als BP2-Niederdruckschalter.

**Prüfschritte:**

- Rohwörter und Zustand bei Anlagenbetrieb notieren.
- Reglerbezeichnung und verfügbaren physischen Sensor-/Schaltplan abgleichen.
- Bestätigen, ob Register 1802 ein analoger Druckmesswert, ein Statuswert oder ein Fehlerwert ist.
- CSV-Bezeichnung erst nach bestätigter Geräte-/Firmwarezuordnung ändern.

## P2 — Datentypen, Skalierung und Bedeutung

### KI-06 — Frequenzregister 301 und 302 live abgleichen

**Betroffen:** Angeforderte Verdichterfrequenz Wärmepumpe (301) und Haupteinheit (302), beide dem F2050-Gerät zugeordnet.

**Bekannt:** Für 301 dokumentiert NIBE `u8`, Hz und Faktor 10; der Code verwendet diesen Faktor. Für 302 ist derzeit `u8` mit Faktor 1 aus der CSV übernommen; ein passender NIBE-Beleg fehlt.

**Prüfschritte:**

- Anforderung und angezeigte Frequenz am Regler bei Verdichter aus und während Verdichterbetrieb erfassen.
- Register 301 und 302 einschließlich rohem Wort, HA-Wert und Einheit gleichzeitig protokollieren.
- Prüfen, ob 302 Rohwert oder Hz-Wert ausgibt und ob ein Faktor erforderlich ist.
- NIBE-Modell-/Firmwarestand sowie die Einheit auf der Reglerseite notieren.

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

**Betroffen:** `Leistung (EB101-EP14)`, Register 1806.

**Bekannt:** Die elektrische bzw. thermische Systemgrenze ist nicht eindeutig belegt. Der Wert wird deshalb nicht für COP- oder Energieberechnungen verwendet.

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

### KI-13 — COP ist noch nicht freigegeben

**Betroffen:** Berechnungen aus Energie- und Leistungsregistern.

**Bekannt:** Systemgrenze von 1806, Periode von 2283/2285, Verbrauchsregister und Zuordnung 2408 sind offen. Ein plausibler Einzelwert wäre kein Beweis, dass Zähler und Nenner dieselbe Periode und Systemgrenze verwenden.

**Prüfschritte:** Erzeugte und verbrauchte Energie sowie Zusatzheizung mit identischen Zeitfenstern und passenden Komponenten abgleichen. Erst nach dokumentierter Bilanzgrenze eine COP-Formel aufnehmen.

## P3 — Betrieb und Installation

### KI-14 — Laufzeitverhalten auf der Zielversion prüfen

**Betroffen:** Home Assistant Core 2026.12.4 und native Modbus-Integration.

**Prüfschritte:** Installation/Update, Neustart, Verbindungsabbruch und Wiederkehr, mehrere Pollzyklen sowie einen nicht erreichbaren Registerblock beobachten. Notieren, ob nur der betroffene Block oder alle Sensoren nicht verfügbar werden. Die Integration gibt 2026.9.0 als Mindestversion an; geprüft wurde bisher die Zielanlage mit Core 2026.12.4.

### KI-15 — Branding nach Update in beiden Ansichten prüfen

**Betroffen:** Integrationsübersicht und Übersichtsseite der NIBE-Integration.

**Prüfschritte:** Integration auf die Version mit `brand/icon.png` aktualisieren und die beiden Ansichten nach HA-/Frontend-Neuladen prüfen. Falls das Symbol weiter fehlt, installierten Integrationspfad und Cache-/Neuladeverhalten notieren.

### KI-16 — Schreibpfad Register 56 bleibt außerhalb der Praxisprüfung

**Betroffen:** Optionaler Warmwasserkomfort-Select, Register 56.

**Bekannt:** Werte 0 bis 2 sind dokumentiert, aber der Schreibpfad ist standardmäßig deaktiviert. Die übrigen offenen Punkte sind für diese Prüfrunde read-only.

**Prüfschritte:** Für die aktuelle Praxisrunde nicht aktivieren und keine Schreibtests durchführen. Nur wenn später ausdrücklich gewünscht, den sicheren Testablauf und die konkrete Reglerwirkung separat festlegen.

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

