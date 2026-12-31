# NIBE Registermatrix – Recherche, Auswahl und Praxisstand v0.5.0

Quelle: `modbus_addresses_all_20261230-06920625175027-1.csv` mit 893 Originalzeilen plus einem offiziell dokumentierten ergänzenden Register 2166. Die CSV-Datei neben diesem Dokument enthält jetzt 894 Matrixzeilen.

## Datenbestand

- 352 Input Register; als lesbar klassifiziert (davon 1 offizieller Zusatzregistereintrag 2166 außerhalb des bereitgestellten Exports).
- 542 Holding Register; als lesbar klassifiziert. Holding-Register sind nicht automatisch schreibbar. Register 56 ist NIBE-dokumentiert; weitere ausdrücklich angeforderte Steuerungen sind nur hinter der Opt-in-Option und mit festen Wertebereichen verfügbar.
- Rohspalten aus dem Originalexport bleiben in der Matrix erhalten. `u8/u16/u32/s8/s16/s32` sind Rohdatentypen; 32-Bit-Wortreihenfolge steht nicht in der CSV. `—` ist beim Datentyp in 5 Zeilen nicht spezifiziert.
- Die Zuordnung EB101/EP14→F2050-6 und ERS1/AZ30→ERS10-400 ist vom Nutzer bestätigt. Weitere Basisregister sind dem VVM S320/geteilten Regler vorläufig zugeordnet, wo die CSV keine genauere physische Zuordnung ausweist.

## Zuordnung und Kategorien

- `EB101`/`EP14` → F2050-6, vom Nutzer bestätigt.
- `ERS 1`/`AZ30` → ERS10-400, vom Nutzer bestätigt. Register für AZ31–AZ33 gehören nicht zur bestätigten ERS1-Auswahl.
- Übrige Basisregister → VVM S320/geteilter Regler; tatsächliche Geräteverantwortung kann geteilt sein.
- Alle 894 Matrixzeilen sind nach Funktionsbegriffen kategorisiert. Register werden mit `(Registertyp, Adresse)` identifiziert; gleiche Zahlen in Input und Holding Bereichen bleiben getrennte Zeilen. Kühlung, weitere Heizkreise/Zonen, Pool und nicht vorhandenes Zubehör sind nach Projektumfang ausgeschlossen, sofern erkennbar.

## Relevante Registerkandidaten (Auszug)

| Register | Adresse | Typ | Faktor | Einheit | Rohdatentyp |
|---|---:|---|---:|---|---|
| Aktuelle Außenlufttemperatur (BT1) | 1 | INPUT_REGISTER | 10 | °C | s16 |
| Roomsensor 1-1 | 26 | INPUT_REGISTER | 10 | °C | s16 |
| Mittlere Temperatur (BT1) | 37 | INPUT_REGISTER | 10 | °C | s16 |
| Zusatzheizung (BT63) | 72 | INPUT_REGISTER | 10 | °C | s16 |
| Vorlauf (BT2) | 5 | INPUT_REGISTER | 10 | °C | s16 |
| Rücklauf (BT3) | 7 | INPUT_REGISTER | 10 | °C | s16 |
| Gradminuten | 11 | HOLDING_REGISTER | 10 | GM | s32 |
| Heizkurve Klimatisierungssystem 1 | 26 | HOLDING_REGISTER | 1 | — | s8 |
| Verschieb. Heizkurve Klimatisierungssystem 1 | 30 | HOLDING_REGISTER | 1 | — | s8 |
| Brauchwasserstellung | 56 | HOLDING_REGISTER | 1 | — | s8 |
| Ventilationsmodus | 104 | HOLDING_REGISTER | 1 | — | u8 |
| Verdichterstatus gemäß Live-Test | 141 | INPUT_REGISTER | 1 | — | u16 |
| Dimensionierte Außenlufttemperatur | 140 | HOLDING_REGISTER | 10 | °C | s16 |
| Delta-T für NAT | 141 | HOLDING_REGISTER | 10 | °C | s16 |
| Niederdruck-Taupunkttemperatur (EB101 BP8 dew) | 550 | INPUT_REGISTER | 10 | °C | s16 |
| Hochdruck-Taupunkttemperatur (EB101 BP9 dew; v0.4.0 entfernt) | 551 | INPUT_REGISTER | 10 | °C | s16 |
| Ventilator U/min (EB101-EP14) | 557 | INPUT_REGISTER | 1 | rpm | u16 |
| Druckgeber, Kondensator (EB101-BP4) | 1801 | INPUT_REGISTER | 10 | bar | s16 |
| Niederdruck (EB101-BP8), CSV-Bezeichnung (v0.4.0 entfernt) | 1802 | INPUT_REGISTER | 10 | bar | s16 |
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
| Zusatzheizung, Gesamtbetriebszeit | 1025 | INPUT_REGISTER | 10 | h | s32 |
| Zusatzheizung, Stufen/Rohwert | 1029 | INPUT_REGISTER | 1 | — | u8 |
| Erzeugte Energie Warmwasser gesamt | 1575 | INPUT_REGISTER | 10 | kWh | u32 |
| Erzeugte Energie Heizung gesamt | 1577 | INPUT_REGISTER | 10 | kWh | u32 |
| Instantaneous used power (Verdichter + Zusatzheizung) | 2166 | INPUT_REGISTER | 10 | W | u32 |
| Gesamtenergie EME20 | 2180 | INPUT_REGISTER | 10 | kWh | s32 |

## Vorgeschlagene Home-Assistant-Entitäten

- **VVM S320:** Register 26 wird als Raumtemperatur gezeigt, 37 als mittlere/gedämpfte Außentemperatur und 72 als BT63-Temperatur. Matrixzeile 24 ist damit kein bestätigter 0/1-Status. Register 1025 zeigt Zusatzheizungsstunden; 1029 zeigt die Zusatzheizungsstufen plus einen abgeleiteten Aktiv-Status. Die Zähler 1575/1577 liefern kumulierte Wärmeenergie für Warmwasser und Heizung. PV 1069/1070 sind Schalter; Mehr Brauchwasser 697 ist eine Einmal-Taste; 225 ist die Minuten-Eingabe. UWP-Modi 783/799 bleiben read-only Rohwerte.
- **F2050-6:** Verdichterstatus 141 ist gemäß Nutzer-Livetest 0=Aus/1=An; aktuelle Frequenz 1803 und angeforderte Frequenz 1854 bleiben. „Elektrische Leistung aktuell“ 2305 ist zum F2050-6 verschoben, aber der live gemeldete Wert 22.282,24 kW bleibt unplausibel. 2408 heißt „Inneneinheit Unterzähler“ und bleibt ein eigener Unterzähler. Register 2180 ist „Gesamtenergie EME20“; NIBE ordnet es der Solar-PV-Gruppe zu.
- **ERS10-400:** Temperaturen 19/20/42/107 und Lüfterwerte 2251/2252 sind durch den Nutzer live bestätigt. Register 104 ist laut Live-Test als Enum bestätigt: 0=Normal, 1=Stufe 1, 2=Stufe 2, 3=Stufe 3, 4=Stufe 4. Abluft-/Zuluft-Normal- und Stufenwerte sowie minimale Fortlufttemperatur sind Box-Eingaben (Opt-in). Filterintervall 119 ist in Monaten (1–24, Standard 3). Bypasstemperatur 1044 ist nach Nutzerwunsch nur read-only.
- **Wärmerückgewinnung:** Ein berechneter ERS-Sensor nutzt die Zuluft-, Abluft- und Außenlufttemperatur. Es ist eine Schätzung, die durch Bypass, Nachheizung und Sensorlage beeinflusst werden kann.
- **COP:** `COP aktuell (vorläufig)` bleibt 1806 / 2305 und ist keine bestätigte Kennzahl. Der Langzeit-COP summiert Änderungen von 1575/1577 und integriert NIBEs elektrische Leistungsaufnahme 2166 seit dem ersten gültigen Messpunkt. Intervalle über 120 Sekunden werden aus beiden Summen ausgelassen. 2180 bleibt als PV/EME20-Energie ungenutzt.

## Noch offene Verifikationen vor Praxisprüfung

1. Register 56: Werte 0–2 sind NIBE-belegt (klein/mittel/groß), aber CSV gibt den Bereich bis 4 an; Bedeutung von 3/4 bleibt offen. Register 694 hat Bereich 0/1 ohne belegte Semantik; Register 1129 ist als weiterer Brauchwasser-Moduswert ohne verifizierten Enum enthalten.
2. Betriebszustand: QN10 (2196) unterscheidet Heizung/Brauchwasser; 1029 ist als Anzahl Zusatzheizungsstufen dokumentiert, aber der abgeleitete Ein/Aus-Status ist am Gerät noch zu prüfen. Abtauung 1805 ist verifiziert.
3. Ventilationsmodus 104 ist durch den Nutzer mit Codes 0–4 live bestätigt. Die ERS-Sollwerte und die Einmal-Taste 697 müssen noch einzeln am konkreten Firmwarestand geprüft werden.
4. COP: 1806 ist nicht eindeutig abgegrenzt, 2305 war unplausibel. Langzeit-COP basiert auf den Wärmezähleränderungen 1575/1577 und integrierter Leistungsaufnahme 2166. Messverhalten und tatsächliche Abgrenzung müssen am Gerät geprüft werden. 2180 gehört zur EME20/Solar-PV-Gruppe.
5. 2408-Komponentenwert weicht von älterer offizieller NIBE-Liste (2307) ab; die Referenz-ID 32409 passt zur CSV-Adresse 2408 über Offset +30001. CSV-Version und Gerätefirmware sollten dokumentiert werden.
6. Register 1491: Export nennt u32/Faktor 1 h; veröffentlichte NIBE S-Series-Unterlagen listen für Adresse 1491 Faktor 10 und je nach Tabelle s32/u32. Modell-/Firmwarestand prüfen.
7. Die CSV enthält keine Wortreihenfolge für 32-Bit-Werte. Der Live-Test bestätigt für Register 1489 und 11 `little`; Register 1491, 2305 und 2408 sind mit derselben Einstellung noch zu vergleichen.

## Prüfstatus und Änderungsübersicht

`confirmed` = Nutzer- oder NIBE-Quelle bestätigt die angegebene Bedeutung/Zuordnung; `probable` = plausible relevante Auswahl, aber nicht vollständig an Modell/Firmware bestätigt; `unknown` = Bedeutung, Codierung oder Schreibzugriff offen; `excluded` = laut Projektumfang nicht auswählen. Die exakten aktuellen Summen ergeben sich aus `registermatrix.csv`; in v0.5.0 wurden ERS-Sollwerte und zusätzliche Status-/Energiequellen neu ausgewählt. Live-Test bestätigt Register 11 und 1489 einschließlich Wortreihenfolge; Register 1802 bleibt wegen des BP8/BP2-Konflikts historisch offen und aus der Integration entfernt.

- Register 20 wird als `(MODBUS_HOLDING_REGISTER, 20)` Kühlgradminuten ausgeschlossen. `(MODBUS_INPUT_REGISTER, 20)` bleibt Fortluft AZ30-BT21.
- Register 550 bleibt BP8-Taupunkttemperatur in °C; BP9 551 ist wegen identischer Live-Werte in v0.4.0 aus der Integration entfernt. Niederdruck 1802 ist ebenfalls entfernt; der CSV-BP8/NIBE-BP2-Konflikt bleibt als historischer Matrixhinweis.
- Es gibt keine doppelten `(Registertyp, Adresse)`-Paare in den 894 Matrixzeilen. 64 numerische Adressen kommen in beiden Registern vor und bleiben als getrennte Einträge erhalten. Kein Divisionsfaktor 0 und keine widersprüchlichen numerischen Min/Max-Grenzen gefunden. 361 Originalzeilen haben Min/Max `0/0`; das ist als fehlende oder nicht spezifizierte Grenze zu behandeln, nicht als belegter Einzelwertbereich. 5 Datentypen sind im Export als `-` nicht spezifiziert (67, 1561, 5393, 5397, 5401); diese wurden nicht ergänzt. Register 1491 weicht zusätzlich von der veröffentlichten NIBE-S-Series-Tabelle ab (Faktor/Datentyp), deshalb bleibt die Laufzeitdecodierung offen.
- Die Rohdatenquelle wurde nicht verändert. Der ursprüngliche Export liegt nicht im Workspace/Repository; ausgewertet wurde die bereitgestellte Datei auf dem Desktop.
- Der Live-Test bestätigt für 32-Bit-Werte die Wortreihenfolge `little` (Register 11 und 1489). Weitere 32-Bit-Quellen mit anderer Semantik bleiben zu prüfen.
- Laufzeitkorrekturen vorhandener Template-Sensoren werden nicht als Register oder Logik der Integration geführt.

## Phase 5: lesende Daten plus opt-in Schreibfunktionen

Die ausgewählten Datenquellen bleiben read-only. Die ausdrücklich angeforderten Schreibfunktionen sind hinter einer standardmäßig deaktivierten Opt-in-Option mit Grenzwerten und Readback: 56, 119, 225, 697, 1069, 1070 sowie ERS-Sollwerte 1021–1025 und 1038–1043. Register 697 schreibt nur einmal beim Tastendruck. Setup und Polling schreiben nie. Das Generic Thermostat bleibt zurückgestellt.

## Live-Test: bestätigte Korrekturen

- **F2050-6:** Verdichterstarts 1489 sind mit 32-Bit-Wortreihenfolge `little` korrekt 3880. In v0.4.0 wurden 301/302 (Matrixzeilen 72/73) auf Nutzerwunsch entfernt; 1803 aktuell und 1854 angefordert bleiben. Sauggas 1481, BP9 551, Niederdruck 1802 und Rohwert 1902 sind nach Live-Problemen ebenfalls entfernt.
- **VVM S320:** Gradminuten Register 11 ergeben mit `little` den erwarteten Wert -105,2 GM. 2305 heißt „Elektrische Leistung aktuell“; 1806 heißt „Thermische Leistung aktuell“. Energiesensoren 2283/2285 und Summe heißen wieder „letzte Stunde“. Der gemeldete Wert 2842,0 kWh ist noch nicht einer konkreten Registerquelle zugeordnet.
- **ERS10-400:** Ventilationsmodus 104 wurde später live bestätigt: 0=Normal und 1–4=Stufe 1–4. Abluft/Zuluft lagen beim früheren Test bei 38/40 %.

Weitere Praxisprüfungen betreffen Register 1491, die Energieeinheit/Quelle und die Leistungsquellen für den jetzt vorhandenen vorläufigen COP-Sensor. Ein Gesamtmodus wird weiterhin nicht aus ungeprüften Quellen berechnet.

Die vollständige, priorisierte Abarbeitungsliste mit Protokollvorlage steht in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md). Die menschenlesbare Versionshistorie steht in [`CHANGELOG.md`](CHANGELOG.md).

## Ergebnisse der Internetrecherche

- NIBE dokumentiert Register 1805 `Defrost`: 0 aus, 1 aktiv, 2 passiv. Quelle: [NIBE Technical Information Modbus S-Series](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf).
- NIBE beschreibt ID 56 als R/W Warmwassermodus, 0 klein, 1 mittel, 2 groß. CSV-Bereich bis 4 ist größer als diese bestätigte Codierung. Quelle: [NIBE Modbus S-koppling, einfache Erklärung](https://www.nibe.eu/download/18.4d1eaac51986f0138e91021/1755261546766/Modbus%20S%20koppeling%20GBS%20eenvoudige%20uitleg.pdf).
- NIBE dokumentiert Register 301 als u8 mit Faktor 10 und Einheit Hz. 301 und 302 wurden im früheren Stand ergänzt und in v0.4.0 auf Nutzerwunsch aus der aktiven Integration entfernt; 1803/1854 bleiben die aktiven F2050-Frequenzen. Quelle: [NIBE Technical Information Modbus S-Series](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf).
- Dieselbe NIBE S-Series-Unterlage führt QN10 2196 mit 0=Heizung und 1=Brauchwasser. Das ist ein Umschaltventilstatus, kein vollständiger Anlagenmodus ohne Verdichter-/Abtauungs-/Zusatzheizungsstatus.
- NIBE ModbusManager für SMO40 nennt die ERS1 Abluftstufen und Zuluftstufen als Prozentwerte mit R/W. Da es eine andere Produkt-/Registerdarstellung ist, ist das Beleg für die Bedeutung der Stufen, aber keine Freigabe für Schreiben an der S320 ohne Modell-/Firmwareabgleich. Quelle: [NIBE Modbus 40 SMO 40](https://headless.nibe.eu/download/18.9a97aba184a9b5f272c79/1669796426064/Modbus%2040%20NIBE%20SMO%2040.pdf).
- NIBE S-Series Registerliste V1.1 bezeichnet 2305 als aktuelle Gesamtleistungsaufnahme und 2307 als Komponentenwert. Die bereitgestellte CSV nennt 2408 als Komponentenwert, und deine Entity-ID `..._32409` passt zu 2408 plus Offset 30001. Deshalb bleibt 2408 in der Matrix mit einem Versionshinweis. Quelle: [NIBE Modbus register S-serien V1.1](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf).
- NIBE dokumentiert 2166 als „Instantaneous used power“ (Verdichter und Zusatzheizung), u32, Faktor 10 W. 1575/1577 sind die kumulierten Wärmezähler, 2180 liegt unter EME20/Solar PV. Quelle: [NIBE Technical Information Modbus S-Series](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf).
- Das ERS S10-Handbuch bestätigt das Filterintervall in Monaten (1–24, Standard 3) und die Bypass-Übertemperatur (2–10 °C). Quelle: [NIBE ERS S10-400 Installationshandbuch](https://www.nibe.eu/assets/documents/27735/531298-2.pdf#page=17).
- NIBEs Alarmtabelle bezeichnet BT77 als Eintrittsluftfühler; Register 364 bleibt gemäß bereitgestellter Matrix s16/Faktor 10. Der Live-Rohwert `-32768` wird als ungültig behandelt. Quelle: [NIBE SMO 40 Alarm list](https://installer.nibe.eu/download/18.1e24a2d619275abc03e261/1728970026831/Lista%20alarm%C3%B3w%20%E2%80%93%20SMO40.pdf#page=13).
- Der Nutzer-Livetest belegt inzwischen den Enum von 104 (`Ventilationsmodus`). Register 694 (`Brauchwasserkomfort`) und 1129 (Brauchwasser-Betriebsmodus) bleiben offene Rohwerte. Die NIBE S-Series-Unterlage nennt ID 1801 als BP4-Druck in bar und ID 1802 als BP2-Niederdruckschalter in bar. Die bereitgestellte CSV nennt ID 1802 dagegen BP8; dieser Bezeichnerkonflikt bleibt als Historie sichtbar.

## v0.5.0 — Ergänzende Prüfung und Umsetzung

- Register 364 bleibt s16 / 10 °C; Rohwert `-32768` ist als ungültig markiert. NIBE führt BT77 als S135-Eintrittsluft, nicht als ERS10-400/F2050-Fühler.
- Register 26/37/72 sind als Raumtemperatur, mittlere/gedämpfte Außentemperatur und BT63-Temperatur ausgewählt. Zeile 24 ist anhand des CSV-Titels kein Ein/Aus-Zustand.
- 1025/1029 zeigen Zusatzheizungsstunden und Zusatzheizungsstufen. 1575/1577 sind die offiziellen NIBE-Zähler für kumulierte thermische Energie Warmwasser/Heizung.
- NIBE-Modbusdokumentation ordnet 2180 der EME20/Solar-PV-Gruppe zu; diese Adresse bleibt als „Gesamtenergie EME20“ sichtbar und wird nicht für COP verwendet.
- Das offizielle Register 2166 ergänzt den gelieferten Export. Es wird zur Energieintegration seit dem ersten gültigen Sample genutzt; Messpausen über 120 Sekunden werden ausgeschlossen.
- 1044 ist ein Bypass-Temperatursollwert laut ERS-Handbuch, bleibt aber auf Nutzerwunsch read-only. Filterintervall 119 wird in Monaten angezeigt.

