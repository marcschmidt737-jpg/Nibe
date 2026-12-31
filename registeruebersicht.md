# NIBE Registermatrix – Phase 1/2

Quelle: `modbus_addresses_all_20261230-06920625175027-1.csv`. Vollständige TSV-Auswertung: 893 Registerzeilen. Die CSV-Datei neben diesem Dokument enthält die gesamte Matrix.

## Datenbestand

- 351 Input Register; als lesbar klassifiziert.
- 542 Holding Register; als lesbar klassifiziert. Schreibzugriff bleibt grundsätzlich unverifiziert; Ausnahme Register 56, dessen R/W-Funktion NIBE für Codes 0–2 dokumentiert.
- Rohspalten aus dem Originalexport bleiben in der Matrix erhalten. `u8/u16/u32/s8/s16/s32` sind Rohdatentypen; 32-Bit-Wortreihenfolge steht nicht in der CSV. `—` ist beim Datentyp in 5 Zeilen nicht spezifiziert.
- Die Zuordnung EB101/EP14→F2050-6 und ERS1/AZ30→ERS10-400 ist vom Nutzer bestätigt. Weitere Basisregister sind dem VVM S320/geteilten Regler vorläufig zugeordnet, wo die CSV keine genauere physische Zuordnung ausweist.

## Zuordnung und Kategorien

- `EB101`/`EP14` → F2050-6, vom Nutzer bestätigt.
- `ERS 1`/`AZ30` → ERS10-400, vom Nutzer bestätigt. Register für AZ31–AZ33 gehören nicht zur bestätigten ERS1-Auswahl.
- Übrige Basisregister → VVM S320/geteilter Regler; tatsächliche Geräteverantwortung kann geteilt sein.
- Alle 893 Register sind nach Funktionsbegriffen kategorisiert. Register werden mit `(Registertyp, Adresse)` identifiziert; gleiche Zahlen in Input und Holding Bereichen bleiben getrennte Zeilen. Kühlung, weitere Heizkreise/Zonen, Pool und nicht vorhandenes Zubehör sind nach Projektumfang ausgeschlossen, sofern erkennbar.

## Relevante Registerkandidaten (Auszug)

| Register | Adresse | Typ | Faktor | Einheit | Rohdatentyp |
|---|---:|---|---:|---|---|
| Aktuelle Außenlufttemperatur (BT1) | 1 | INPUT_REGISTER | 10 | °C | s16 |
| Vorlauf (BT2) | 5 | INPUT_REGISTER | 10 | °C | s16 |
| Rücklauf (BT3) | 7 | INPUT_REGISTER | 10 | °C | s16 |
| Gradminuten | 11 | HOLDING_REGISTER | 10 | GM | s32 |
| Heizkurve Klimatisierungssystem 1 | 26 | HOLDING_REGISTER | 1 | — | s8 |
| Verschieb. Heizkurve Klimatisierungssystem 1 | 30 | HOLDING_REGISTER | 1 | — | s8 |
| Brauchwasserstellung | 56 | HOLDING_REGISTER | 1 | — | s8 |
| Ventilationsmodus | 104 | HOLDING_REGISTER | 1 | — | u8 |
| Dimensionierte Außenlufttemperatur | 140 | HOLDING_REGISTER | 10 | °C | s16 |
| Delta-T für NAT | 141 | HOLDING_REGISTER | 10 | °C | s16 |
| Niederdruck-Taupunkttemperatur (EB101 BP8 dew) | 550 | INPUT_REGISTER | 10 | °C | s16 |
| Hochdruck-Taupunkttemperatur (EB101 BP9 dew) | 551 | INPUT_REGISTER | 10 | °C | s16 |
| Ventilator U/min (EB101-EP14) | 557 | INPUT_REGISTER | 1 | rpm | u16 |
| Druckgeber, Kondensator (EB101-BP4) | 1801 | INPUT_REGISTER | 10 | bar | s16 |
| Niederdruck (EB101-BP8), CSV-Bezeichnung | 1802 | INPUT_REGISTER | 10 | bar | s16 |
| Kondensatorfühler, Vorlauf (EB101-BT12) | 1478 | INPUT_REGISTER | 10 | °C | s16 |
| Heißgas (EB101-BT14) | 1479 | INPUT_REGISTER | 10 | °C | s16 |
| Verdichter, Anzahl Starts (EB101-EP14) | 1489 | INPUT_REGISTER | 1 | — | u32 |
| Aktuelle Verdichterfrequenz (EB101) | 1803 | INPUT_REGISTER | 10 | Hz | s16 |
| Leistung (EB101-EP14) | 1806 | INPUT_REGISTER | 1 | kW | u8 |
| Enteisung (EB101) | 1805 | INPUT_REGISTER | 1 | — | u8 |
| Umschaltventil Brauchwasser (QN10) | 2196 | INPUT_REGISTER | 1 | — | u8 |
| Energieprotokoll – erzeugte Energie Heizung letzte Stunde | 2283 | INPUT_REGISTER | 100 | kWh | u32 |
| Energieprotokoll – verbrauchte Energie Heizung letzte Stunde | 2291 | INPUT_REGISTER | 100 | kWh | u32 |
| Energieprotokoll – tatsächlicher Energieverbrauch | 2305 | INPUT_REGISTER | 100 | kW | u32 |
| Energieprotokoll – tatsächlicher Energieverbrauch, Komponenten | 2408 | INPUT_REGISTER | 100 | kW | u32 |

## Vorgeschlagene Home-Assistant-Entitäten

- **VVM S320:** Temperaturwerte, Gradminuten, Heizkurve/Verschiebung und NAT-Kandidaten. Register 56: NIBE belegt 0=klein, 1=mittel, 2=groß und R/W; CSV führt 0–4, Codes 3/4 bleiben ungeklärt. Register 694 ist 0/1, aber seine Bedeutung ist offen. Schreibfreigabe bleibt auf die belegten Codes und den konkreten Firmwarestand beschränkt.
- **F2050-6:** Heißgas, Druckwerte, Verdampfer-/Kondensatorfühler, Verdichterstarts/-stunden, Ventilatordrehzahl als Sensoren; Register 1805 `Enteisung (EB101)`: Rohsensor mit 0=aus, 1=aktiv, 2=passiv und Binary Sensor an für 1/2. Aktuelle Verdichterfrequenz steht bei Register 1803 (s16, Faktor 10, Hz). Register 2196 beschreibt laut NIBE QN10: 0=Heizung, 1=Brauchwasser; zusammen mit Verdichterstatus 1484 und Abtauung 1805 als Zustandslogik-Kandidat nutzen. Register 1484 Enum bleibt offen.
- **ERS10-400:** Vier AZ30-Temperaturkandidaten sowie ERS1 Abluft-/Zuluftventilatordrehzahl (Register 2251/2252); Stufenparameter 1021–1024 (Abluft) und 1038–1041 (Zuluft) bilden Prozent-Sollwerte für die Stufen 1–4; NIBE ModbusManager belegt in einem SMO40 Modell R/W. Register 104 Ventilationsmodus hat Bereich 0–4, aber die Enum-Codierung ist offen. Daher bleibt ein Laufzeit-Select für Stufe 1–4 noch ungeklärt.
- **COP:** `Energieprotokoll – Tatsächlicher Energieverbrauch` (2305) ist elektrische Gesamtleistungs-Kandidat; Komponentenwert 2408 separat als Diagnose und nicht addieren. Entity-Suffixe 32306/32409 entsprechen exakt den CSV-Adressen +30001. Die ältere offizielle S-Series-V1.1 Liste nennt Komponentenwert jedoch bei 2307, nicht 2408; daher gewinnt für diese Integration die bereitgestellte CSV samt passender Referenz-ID, aber der Registerstand ist zu dokumentieren. `Leistung (EB101-EP14)` (1806) ist mit `sensor.power_eb101_ep14_31807` verknüpft (ebenfalls +30001), seine thermische oder elektrische Systemgrenze ist aus NIBE-Unterlagen nicht eindeutig. Register 2283/2285 liefern erzeugte Energie der letzten Stunde; 2291/2293 verbrauchte Energie für Heizung/Brauchwasser, 2299/2301 Zusatzheizung. Für Perioden-COP muss geprüft werden, ob die Grenzen zusammenpassen und wie die Stundenwerte aktualisiert/zurückgesetzt werden.

## Noch offene Verifikationen vor Praxisprüfung

1. Register 56: Werte 0–2 sind NIBE-belegt (klein/mittel/groß), aber CSV gibt den Bereich bis 4 an; Bedeutung von 3/4 bleibt offen. Register 694 hat Bereich 0/1 ohne belegte Semantik; Register 1129 ist als weiterer Brauchwasser-Moduswert ohne verifizierten Enum enthalten.
2. Betriebszustand: QN10 (2196) unterscheidet Heizung/Brauchwasser; der Enum von Verdichterstatus 1484 und die sichere Standby-/Zusatzheizungslogik sind noch zu bestätigen. Abtauung 1805 ist verifiziert.
3. Register 104: Ventilationsmodus 0–4, Enum nicht belegt; ERS-Presetprozente sind für ähnliche NIBE-Modelle beschrieben, der Schreibzugriff muss für den konkreten VVM S320 Firmwarestand bestätigt werden.
4. COP: 1806 ist Leistung, doch Quelle erklärt nicht zuverlässig elektrische vs. thermische Grenze. Für Perioden-COP müssen die Stundenwerte 2283/2285 und 2291/2293 sowie Zusatzheizung 2299/2301 auf gleiche Systemgrenze und Update-/Resetverhalten geprüft werden.
5. 2408-Komponentenwert weicht von älterer offizieller NIBE-Liste (2307) ab; die Referenz-ID 32409 passt zur CSV-Adresse 2408 über Offset +30001. CSV-Version und Gerätefirmware sollten dokumentiert werden.
6. Register 1491: Export nennt u32/Faktor 1 h; veröffentlichte NIBE S-Series-Unterlagen listen für Adresse 1491 Faktor 10 und je nach Tabelle s32/u32. Modell-/Firmwarestand prüfen.
7. Die CSV enthält keine Wortreihenfolge für 32-Bit-Werte. Der Live-Test bestätigt für Register 1489 und 11 `little`; Register 1491, 2305 und 2408 sind mit derselben Einstellung noch zu vergleichen.

## Prüfstatus und Änderungsübersicht

`confirmed` = Nutzer- oder NIBE-Quelle bestätigt die angegebene Bedeutung/Zuordnung; `probable` = plausible relevante Auswahl, aber nicht vollständig an Modell/Firmware bestätigt; `unknown` = Bedeutung, Codierung oder Schreibzugriff offen; `excluded` = laut Projektumfang nicht auswählen. Aktueller Stand: 8 confirmed, 28 probable, 549 unknown, 308 excluded. Live-Test bestätigte Register 11 und 1489 einschließlich Wortreihenfolge; Register 1802 bleibt wegen des BP8/BP2-Konflikts auf `unknown`.

- Register 20 wird als `(MODBUS_HOLDING_REGISTER, 20)` Kühlgradminuten ausgeschlossen. `(MODBUS_INPUT_REGISTER, 20)` bleibt Fortluft AZ30-BT21.
- Register 550/551 bleiben Temperatursensoren in °C, keine Druckwerte in bar. Druckregister separat: 1801 (BP4, bar) und 1802 (CSV nennt BP8, bar; NIBE-Unterlage nennt ID 1802 BP2 – Namensabweichung offen).
- Es gibt keine doppelten `(Registertyp, Adresse)`-Paare in den 893 Zeilen. 64 numerische Adressen kommen in beiden Registern vor und bleiben als getrennte Einträge erhalten. Kein Divisionsfaktor 0 und keine widersprüchlichen numerischen Min/Max-Grenzen gefunden. 361 Zeilen haben Min/Max `0/0`; das ist als fehlende oder nicht spezifizierte Grenze zu behandeln, nicht als belegter Einzelwertbereich. 5 Datentypen sind im Export als `-` nicht spezifiziert (67, 1561, 5393, 5397, 5401); diese wurden nicht ergänzt. Register 1491 weicht zusätzlich von der veröffentlichten NIBE-S-Series-Tabelle ab (Faktor/Datentyp), deshalb bleibt die Laufzeitdecodierung offen.
- Die Rohdatenquelle wurde nicht verändert. Der ursprüngliche Export liegt nicht im Workspace/Repository; ausgewertet wurde die bereitgestellte Datei auf dem Desktop.
- Der Live-Test bestätigt für 32-Bit-Werte die Wortreihenfolge `little` (Register 11 und 1489). Weitere 32-Bit-Quellen mit anderer Semantik bleiben zu prüfen.
- Laufzeitkorrekturen vorhandener Template-Sensoren werden nicht als Register oder Logik der Integration geführt.

## Phase 4: read-only Implementierung

Die ausgewählten relevanten Register sind in der Custom Integration als Sensoren umgesetzt. Offene Werte, Codes und Datenquellen bleiben read-only und werden numerisch mit Rohworten sowie Prüfstatus als Entity-Attribute ausgegeben. Die Integration greift über Home Assistants native `modbus`-Integration auf Modbus TCP zu. Es werden keine Register beim Setup oder beim Polling geschrieben. Register 56 ist als einziger optionaler Schreibpfad standardmäßig deaktiviert und auf die NIBE-dokumentierten Codes 0–2 beschränkt.

## Live-Test: bestätigte Korrekturen

- **F2050-6:** Verdichterstarts 1489 sind mit 32-Bit-Wortreihenfolge `little` korrekt 3880. Frequenzregister 301 und 302 sowie thermische Energieregister 2283 und 2285 sind auf das F2050-Gerät verschoben. NIBE dokumentiert Register 301 als u8/Hz mit Faktor 10; der Code verwendet diesen Faktor statt des CSV-Faktors 1. Für Register 302 bleibt der CSV-Faktor 1, bis eine belastbare Quelle oder ein Live-Abgleich vorliegt. Register 1481 BT17 ist laut NIBE s16/Faktor 10; Live-Rohwert `-32760` (`0x8008`) ergibt -3276,0 °C und ist physikalisch ungültig. NIBE dokumentiert für diesen Wert keine Bitmaske, daher ist er unavailable und die Rohwörter bleiben als Attribute sichtbar. Register 1802 lieferte -3276,8 bar (= s16-Minimum -32768), ebenfalls ungültig/unavailable. Die BP8/BP2-Bezeichnerabweichung bleibt offen.
- **VVM S320:** Gradminuten Register 11 ergeben mit `little` den erwarteten Wert -105,2 GM. Register 2305 wird als aktuelle elektrische Leistungsaufnahme in kW angezeigt. Die erzeugten Energiequellen 2283 und 2285 sowie deren Summe sind auf das F2050-Gerät übertragen und als „heute“ benannt. NIBE-Unterlagen beschreiben die Quellregister jedoch als letzte/aktuelle Stunde; der Tageszeitraum muss mit der Regleranzeige abgeglichen werden. Der gemeldete Wert 2842,0 kWh ist nicht direkt mit Register 2305 in kW vergleichbar; die genaue Anzeige/Registerquelle muss noch zugeordnet werden.
- **ERS10-400:** Die Live-Werte waren plausibel. Ventilationsmodus 104 blieb Rohwert 0, während die Anlage 40 % Zuluft und 38 % Abluft zeigte. Daraus wird kein Enum für Register 104 abgeleitet.

Weitere Praxisprüfungen betreffen Register 1491, die Energieeinheit/Quelle und die übrigen COP-Datenquellen. Ein Gesamtmodus oder COP wird weiterhin nicht aus ungeprüften Quellen berechnet.

Die vollständige, priorisierte Abarbeitungsliste mit Protokollvorlage steht in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md). Die menschenlesbare Versionshistorie steht in [`CHANGELOG.md`](CHANGELOG.md).

## Ergebnisse der Internetrecherche

- NIBE dokumentiert Register 1805 `Defrost`: 0 aus, 1 aktiv, 2 passiv. Quelle: [NIBE Technical Information Modbus S-Series](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf).
- NIBE beschreibt ID 56 als R/W Warmwassermodus, 0 klein, 1 mittel, 2 groß. CSV-Bereich bis 4 ist größer als diese bestätigte Codierung. Quelle: [NIBE Modbus S-koppling, einfache Erklärung](https://www.nibe.eu/download/18.4d1eaac51986f0138e91021/1755261546766/Modbus%20S%20koppeling%20GBS%20eenvoudige%20uitleg.pdf).
- NIBE dokumentiert angeforderte Verdichterfrequenz Register 301 als u8 mit Faktor 10 und Einheit Hz. Für Register 302 liegt in den gefundenen NIBE-Unterlagen keine passende Typ-/Faktorzeile vor; die CSV-Codierung bleibt deshalb bestehen. Quelle: [NIBE Technical Information Modbus S-Series](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf).
- Dieselbe NIBE S-Series-Unterlage führt QN10 2196 mit 0=Heizung und 1=Brauchwasser. Das ist ein Umschaltventilstatus, kein vollständiger Anlagenmodus ohne Verdichter-/Abtauungs-/Zusatzheizungsstatus.
- NIBE ModbusManager für SMO40 nennt die ERS1 Abluftstufen und Zuluftstufen als Prozentwerte mit R/W. Da es eine andere Produkt-/Registerdarstellung ist, ist das Beleg für die Bedeutung der Stufen, aber keine Freigabe für Schreiben an der S320 ohne Modell-/Firmwareabgleich. Quelle: [NIBE Modbus 40 SMO 40](https://headless.nibe.eu/download/18.9a97aba184a9b5f272c79/1669796426064/Modbus%2040%20NIBE%20SMO%2040.pdf).
- NIBE S-Series Registerliste V1.1 bezeichnet 2305 als aktuelle Gesamtleistungsaufnahme und 2307 als Komponentenwert. Die bereitgestellte CSV nennt 2408 als Komponentenwert, und deine Entity-ID `..._32409` passt zu 2408 plus Offset 30001. Deshalb bleibt 2408 in der Matrix mit einem Versionshinweis. Quelle: [NIBE Modbus register S-serien V1.1](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf).
- Die CSV und die öffentliche Doku belegen keinen vollständigen Enum für Register 104 (`Ventilationsmodus`), 694 (`Brauchwasserkomfort`) und 1129 (Brauchwasser-Betriebsmodus); diese bleiben offen. Die NIBE S-Series-Unterlage nennt ID 1801 als BP4-Druck in bar und ID 1802 als BP2-Niederdruckschalter in bar. Die bereitgestellte CSV nennt ID 1802 dagegen BP8; dieser Bezeichnerkonflikt bleibt sichtbar.


