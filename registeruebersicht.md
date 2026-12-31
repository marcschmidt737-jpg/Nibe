# NIBE-Registerübersicht für v0.6.0

## Herkunft und Leseschlüssel

Die [Matrix](registermatrix.csv) enthält die 893 Datensätze des Anlagenexports in dessen Reihenfolge. Das ergänzte Register I2166 folgt am Ende. Von 894 Einträgen sind 352 Input- und 542 Holding-Register. Die Integration liest 80 davon, aufgeteilt auf 53 Input- und 27 Holding-Register.

**I** kennzeichnet Input-Register (FC04), **H** Holding-Register (FC03). Adressen sind Modbus-Adressen ohne zusätzlichen Versatz. Zeilennummern dienen nur der Orientierung. So stehen Gesamtproduktion und Gesamtverbrauch im Original mit Kopfzeile in den Zeilen 837 und 838. Die Originalspalten bleiben auch bei abweichenden Beschreibungen in anderen Firmwareständen erhalten.

Die Gerätezuordnung folgt der bestätigten Kombination EB101/EP14 für die F2050-6 und ERS 1/AZ30 für die ERS10-400. Die VVM S320 stellt auch gemeinsame Anlagenwerte bereit. Die Zuordnung zur Gerätekarte beschreibt allein die Anzeige in Home Assistant.

- `confirmed` steht für eine bestätigte Ablesung, Codierung oder dokumentierte Quelle. 39 aktive Register tragen diesen Status.
- `probable` kennzeichnet 26 plausible Zuordnungen mit offenen Praxisfragen. Bei 15 weiteren aktiven Quellen ist die Bedeutung oder die installierte Variante noch offen (`unknown`).
- `excluded` kennzeichnet ausgeschlossene oder entfernte Quellen. Eine Lesebestätigung gibt keine Schreibrechte. Nur die in der [Architektur](architektur.md) aufgeführten Holding-Register haben Bedienelemente.

## VVM S320

| Register | Anzeige und Auswertung | Hinweis zur Prüfung |
| --- | --- | --- |
| I1, I5, I7–9 | Außenluft, Vorlauf, Rücklauf, Warmwasser oben und Ladung | Temperatur jeweils s16 ÷ 10 °C |
| I26, I37 | Raumtemperatur und gedämpfte Außentemperatur | I26 erfordert einen vorhandenen Raumfühler. I37 ist der Mittelwert von BT1. |
| I40 | Volumenstrom BF1 in L/min, s16 ÷ 10 | Gegen die zeitgleiche Durchflussanzeige prüfen. |
| I1017 | Vorlauftemperatur Soll in °C, s16 ÷ 10 | Berechneter Vorlauf von Klimatisierungssystem 1. I5 zeigt den Istwert. |
| I1102 | Drehzahl GP1 in %, u8 | Heizungsumwälzpumpe am Hauptgerät. I1636 bezeichnet eine separate Pumpenquelle. Der beobachtete Wert 30 % ist ein Vergleichswert. |
| H11 | Gradminuten, s32 ÷ 10 | Unter Sensoren. Bei niedrigerem Wort zuerst waren −105,2 GM bestätigt. |
| I1078 | Mehr Brauchwasser Status, u8 | 0 = Aus, 1 = Ein. H225 ist die Dauer und H697 der Taster. |
| I72, I1025, I1029 | BT63-Temperatur, Gesamtbetriebszeit in Stunden, Zusatzheizung Status | I1025 ist s32 ÷ 10 h. I1029 liefert 0 = Aus, 1 = Stufe 1, 2 = Stufe 2. Die beiden Stufen setzen außerdem „Zusatzheizung aktiv“. |
| H26, H30, H140, H141 | Heizkurve, Parallelverschiebung, Auslegungstemperatur und Delta T | Nur Anzeige. H141 und I141 sind voneinander unabhängig. |
| H694, I1129, H783, H799, I2196 | Komfort, Pumpenmodi und QN10 | Die Rohwerte sind als Diagnose sichtbar. QN10 unterscheidet Heizung und Brauchwasser. Für einen Gesamtbetriebsmodus reicht diese Information allein nicht aus. |
| I1975, I1976 | Alarmnummer und Alarmnummer ohne Modulbezug | Systemweite Quellen für die Filterdiagnose an der ERS. |
| I2408 | Inneneinheit Unterzähler | Im Export und am Standort bestätigt. Bei anderen Ständen wird I2307 genannt. I2408 wird nicht zu I2305 addiert. |

NIBE dokumentiert BF1, GP1, Zusatzheizungsstufen und die Energiequellen in der [technischen Modbus-Information](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11). Die [S-Serie-Registerliste](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=18) ordnet I1078 dem aktiven temporären Warmwasserbetrieb zu. Für H56 beschränkt die Integration den dokumentierten Warmwasserkomfort auf 0, 1 und 2. [NIBE-Anleitung zur Modbus-Anbindung](https://www.nibe.eu/download/18.4d1eaac51986f0138e91021/1755261546766/Modbus%20S%20koppeling%20GBS%20eenvoudige%20uitleg.pdf)

### Entfernte Eintrittsluftmessung

Der Export führt I364 als S135-BT77 mit s16 ÷ 10 °C. Auch die [NIBE-Registerliste für BT77](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=6) verweist auf das Zubehör. Das Rohwort `0x8000` entspricht −32768 mit Vorzeichen und 32768 ohne Vorzeichen. Durch 10 geteilt wären das −3276,8 oder +3276,8 °C. Der Wechsel der 32-Bit-Wortreihenfolge wirkt sich auf ein einzelnes Register nicht aus. Für eine andere Skalierung fehlt ein Beleg. Deshalb entfällt diese Quelle. ERS-Außenluft I107 und Verdampfer I1622 bleiben eigenständig.

## F2050-6

| Register | Anzeige | Einordnung |
| --- | --- | --- |
| I550, I1801 | Taupunkttemperatur BP8 und Kondensatordruck BP4 | Als reguläre Sensoren bestätigt |
| I1478–1480, I1622 | Kondensatorvorlauf, Heißgas, Flüssigkeitsleitung und Verdampfer | Temperaturen in °C |
| I1803, I1854 | Aktuelle und angeforderte Verdichterfrequenz | I1803 s16 ÷ 10 Hz. I1854 u8 in Hz, bestätigt. |
| I1805 | Abtauung | Bestätigt. 0 = Aus, 1 = aktiv, 2 = passiv. Der Binärsensor ist bei 1 und 2 an. Der Rohwert bleibt in der Diagnose. |
| I141, I1484 | Verdichterstatus und separater Diagnoserohwert | I141 verwendet wieder Faktor 100. Vergleich mit I1484 und I1803 steht aus. |
| I1489, I1491 | Verdichterstarts und Verdichterbetriebszeit | Jeweils u32, Faktor 1, am Gerät bestätigt. Die Einheit von I1491 ist hier Stunden. |
| I1968 | Ventilatorstufe (Rohwert) | Einheitloser u8-Wert. Nur Diagnose. |

### Verdichterstatus und Laufzeit

Vor v0.5.0 wurde I141 als u16 ÷ 100 in Hz angezeigt. Beim Wechsel zum Binärsensor ging die Division verloren. Ein zuvor als 1 angezeigter Rohwert 100 wurde deshalb abgewiesen. v0.6.0 versteht Rohwert 0 als Aus und 100 sowie den bisher akzeptierten Rohwert 1 als An. Andere Codes bleiben unbekannt. Die [NIBE-Bezeichnung für I141](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3) beschreibt eine obere Frequenzgrenze. Der praktische Zusammenhang mit dem Verdichterlauf bleibt eine Hypothese.

Die Korrektur ist ein lokaler absoluter Stundenbetrag. Ein neuer Betrag ersetzt den alten. Die korrigierte Betriebszeit ergibt sich aus I1491 plus dieser Korrektur. Die mittlere Laufzeit in Minuten ergibt sich aus den korrigierten Stunden mal 60 geteilt durch I1489. Bei fehlenden Werten oder null Starts gibt es keinen Mittelwert. Das Verfahren setzt zusammenpassende Zählzeiträume voraus. Solange ein Rücksprung später wieder ausgeglichen wird, darf er nicht mitgerechnet werden.

### Ventilator

Die [Registerliste der S-Serie](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=33) führt I1968 als Lüftergeschwindigkeit von Modul 0 der Wärmepumpe 1. Für ein anderes Regelsystem nennt NIBE einen u8-Stufenwert für EB101-EP14. [SMO-40-Registertabelle, Seite 18](https://headless.nibe.eu/download/18.9a97aba184a9b5f272c79/1669796426064/Modbus%2040%20NIBE%20SMO%2040.pdf#page=18)

Die beobachteten Werte bis 7 passen zu einer Stufencodierung. Maximalstufe, Drehzahlen und Prozentwerte bleiben offen. Es gibt keine Begrenzung auf 7. I556, I557 und I1974 entfielen nach dauerhaftem Nullwert. I301, I302, I551, I1481, I1802 und I1902 bleiben wie zuvor aus dem Leseplan entfernt.

## Energie und COP

| Zeitraum | Quellen und Einheiten | Berechnung |
| --- | --- | --- |
| Bestehender Zählerstand | I3821 Gesamtproduktion, I3823 Gesamtverbrauch | Jeweils u32 ÷ 10 kWh, Zustandsklasse `total_increasing`. Ab der ersten gültigen Messung erscheinen die Stände der Anlage auf der F2050-6. Die genaue Systemgrenze ist noch offen. |
| Aktuell | I1806 thermische und I2305 elektrische Leistung, beide in kW | COP aktuell = I1806 ÷ I2305, nur bei positiver elektrischer Leistung. Die Berechnung wurde im Betrieb bestätigt. |
| Stundenfenster | I2283 und I2285, u32 ÷ 100 kWh | Heizung und Warmwasser sowie deren Summe. I2291, I2293, I2299 und I2301 bleiben als zusätzliche Verbrauchsdiagnose an der VVM. |
| Seit Integration | I1575 und I1577, u32 ÷ 10 kWh, sowie I2166, u32 ÷ 10 W | Die Integration summiert positive Wärmezählerdifferenzen einschließlich Zusatzheizung und integriert die elektrische Leistung mit der Trapezregel über dieselben Intervalle. Der Langzeit-COP ist deren Quotient. |
| Solarenergie | I2180, s32 ÷ 10 kWh | Gesamtenergie EME20 bleibt außerhalb beider COP-Berechnungen. |

Die Zuordnung der beiden neuen Gesamtzähler folgt der [NIBE-Versionshistorie](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12). Für die Wärmemengen und I2166 gilt die [Modbus-Dokumentation der S-Serie](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf). Der gespeicherte Langzeitwert berücksichtigt nur gültige Messpaare mit höchstens 120 Sekunden Abstand und ohne Zählerrückgang. Eine Zuordnung der Gesamtzähler zum Außengerät allein ist daraus nicht ableitbar.

## ERS10-400

Die bestätigten Temperaturen I19 (Abluft), I20 (Fortluft), I42 (Zuluft) und I107 (Außenluft) verwenden s16 ÷ 10 °C. I2251 und I2252 zeigen die Leistung der Abluft- und Zuluftventilatoren in Prozent. Die plausible Wärmerückgewinnung berechnet sich als `100 × (I42 − I107) ÷ (I19 − I107)`. Der Nenner muss positiv sein. Nachheizung und Bypass können den Wert beeinflussen.

H104 liefert den bestätigten Ventilationsmodus und steuert nach Freigabe die Auswahl „Ventilationsstufe“. 0 entspricht Normal, 1 bis 4 der gleichnamigen Stufe. Die Rückkehrzeit kann der Regler vorgeben. Die Lüfter-Sollwerte H1021–1025 und H1038–1042, die minimale Fortlufttemperatur H1043 und die Bypasstemperatur H1044 sind davon getrennt. H1044 bleibt nur lesbar. [NIBE-Registerliste für H104](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=41) und [ERS S10-400, Menü 1.2.1](https://www.nibe.eu/assets/documents/27735/531298-2.pdf#page=17)

### Alarm Filterwechsel

Die Matrix enthält kein eindeutiges Filterbit für ERS 1. H119 ist das Intervall in Monaten. I2195 würde auch fremde Klasse-1-Alarme erfassen. Der [NIBE-Alarmkatalog](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59) nennt 222 als allgemeine Filtermeldung und separate Codes für weitere ERS-Geräte. Die [NIBE-Registerliste](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=33) benennt I1975 und I1976 als Alarmnummern. Der Export führt s16 statt u16. Der positive Code 222 ist in beiden Darstellungen identisch.

| Gelesene Alarmnummern | Binärsensor | Attribut `status_code` |
| --- | --- | --- |
| Mindestens eine Nummer ist 222 | Ein, Text „Filterwechsel“ | 1 |
| Beide Nummern gültig, keine davon 222 | Aus | 0 |
| Eine Nummer fehlt und die andere liefert keinen Treffer | Unbekannt | leer |
| Keine Nummer verfügbar | Nicht verfügbar | leer |

Die Auswertung kann durch andere Alarme verdeckt werden. Sie löst keine Quittierung aus. Zur Bestätigung der Zuordnung ist ein tatsächlicher Filterhinweis am installierten Gerät erforderlich. Die [Prüfliste](KNOWN_ISSUES.md) enthält das Messprotokoll.
