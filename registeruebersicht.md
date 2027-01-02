# NIBE-Registerübersicht für v1.0.2

## Herkunft und Leseschlüssel

Die [Matrix](registermatrix.csv) enthält die 893 Datensätze des Anlagenexports in dessen Reihenfolge. Am Ende stehen die Ergänzungen I2166 und I2128. Von 895 Einträgen sind 353 Input- und 542 Holding-Register. Die Integration liest 53 Input- und 36 Holding-Register in 60 Blöcken im Normalbetrieb. Bei eigener Kurve kommen sieben Holding-Register hinzu. H22 dient ausschließlich dem manuell ausgelösten Reset. H206 wird nur unmittelbar nach einer Änderung zur Bestätigung gelesen.

**I** kennzeichnet Input-Register (FC04), **H** Holding-Register (FC03). Adressen sind Modbus-Adressen ohne zusätzlichen Versatz. Zeilennummern dienen nur der Orientierung. So stehen Gesamtproduktion und Gesamtverbrauch im Original mit Kopfzeile in den Zeilen 837 und 838. Die Originalspalten bleiben auch bei abweichenden Beschreibungen in anderen Firmwareständen erhalten.

Die Gerätezuordnung folgt der bestätigten Kombination EB101/EP14 für die F2050 und ERS 1/AZ30 für die ERS10-400. Die VVM S320 stellt auch gemeinsame Anlagenwerte bereit. Die Zuordnung zur Gerätekarte beschreibt allein die Anzeige in Home Assistant.

- `confirmed` steht für eine bestätigte Ablesung, Codierung oder dokumentierte Quelle. 72 der 96 Lesequellen tragen diesen Status.
- `probable` kennzeichnet 12 plausible Zuordnungen mit offenen Praxisfragen. Bei 12 weiteren aktiven Quellen ist die Bedeutung oder die installierte Variante noch offen (`unknown`).
- `excluded` kennzeichnet ausgeschlossene oder entfernte Quellen. Eine Lesebestätigung gibt keine Schreibrechte. Nur die in der [Architektur](architektur.md) aufgeführten Holding-Register haben Bedienelemente.

## VVM S320

| Register | Anzeige und Auswertung | Hinweis zur Prüfung |
| --- | --- | --- |
| I1, I5, I7–9 | BT1 Außentemperatur, BT2 Vorlauftemperatur Heizkreis, BT3 Rücklauftemperatur Heizkreis, BT7 Brauchwasser Oben und BT6 Brauchwasser Ladung | Temperatur jeweils s16 ÷ 10 °C. BT7 liefert die Isttemperatur des Boilers. |
| I26, I37 | BT50 Raumtemperatur und BT1 Außentemperatur gedämpft | I26 als Raumtemperatur bestätigt. I37 ist der Mittelwert von BT1. |
| I40 | BF1 Volumenstromsensor in L/min, s16 ÷ 10 | Eine Nachkommastelle. 106 ergibt 10,6 L/min. |
| I2014 | BT5 Brauchwasser Start | s16 ÷ 10 °C. Von BT6 und BT7 unabhängig. [Registerliste, S. 34](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=34) |
| I1018 | Frostschutz Status | u16. 0 = Inaktiv, 1 = Aktiv. [Registerliste, S. 17](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=17) |
| I1017 | BT2 Vorlauftemperatur Heizkreis Soll in °C, s16 ÷ 10 | Berechneter Vorlauf von Klimatisierungssystem 1. I5 zeigt den Istwert. |
| I5 − I7 | BT2/BT3 Spreizung | Vorlauf minus Rücklauf in °C mit Vorzeichen und einer Nachkommastelle. Beide Messwerte müssen gültig sein. |
| I1102 | GP1 Umwälzpumpe Drehzahl in %, u8 | Heizungsumwälzpumpe am Hauptgerät. Auch [I1636](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=10) ist GP1 zugeordnet. Der beobachtete Wert 30 % ist ein Vergleichswert. |
| H11 | Gradminuten, s32 ÷ 10 | Ganze GM, kaufmännisch gerundet. −105,2 wird zu −105, −105,5 zu −106. Das Attribut `scaled_value` behält die Nachkommastelle. |
| I1078 | Mehr Brauchwasser Status, u8 | 0 = Aus, 1 = Ein. H225 ist die Restdauer und H697 der Taster. |
| I1025, I1029 | Gesamtbetriebszeit und Zusatzheizung aktiv | I1025 ist s32 ÷ 10 h. I1029 zeigt 0 als „nein“ und Stufe 1 oder 2 als „ja“. Die binären Zustände für Automationen bleiben erhalten. |
| H26, H30 | Heizkurve und Heizkurve Offset | Zahleneingaben 0–15 bzw. −10 bis +10. Beide s8, Schrittweite 1. |
| H34, H38 | Untere und obere Vorlaufgrenze | s16 ÷ 10 °C, nur für die Grafik. |
| H39–45 | Eigene Kurve P7 bis P1 | Nur für H26 = 0. Sieben Werte in °C, hier von +20 bis −40 °C Außentemperatur in 10er-Schritten zugeordnet. |
| H58, H59, H60 | BW Hoch, Normal und Niedrig Starttemperatur | s16 ÷ 10 °C, bestätigte Eingabefelder in ganzen Grad mit Rücklesen. |
| H62, H63, H64 | BW Hoch, Normal und Niedrig Stopptemperatur | s16 ÷ 10 °C, bestätigte Eingabefelder in ganzen Grad mit Rücklesen. |
| H140, H141 | NAT / Norm Außentemperatur und NAT / Delta T | Einstellbar in 0,1 °C. H140 von −40,0 bis +20,0 °C. H141 von 1,0 bis 25,0 °C. Beide s16 ÷ 10. Das gleich nummerierte I141 bleibt unabhängig. |
| H202, H206 | Raumthermostat für Klimatisierungssystem 1 | H202 aktiviert den Raumeinfluss mit 1, Auto setzt 0. „Raumeinfluss aktiv“ zeigt H202 als bestätigten Sensor mit 0 = nein und 1 = ja. „Raumtemperatur Soll“ bleibt als Eingabefeld leer. H206 wird nicht zyklisch gelesen. Einstellbar bei aktivem Raumeinfluss von 16,0 bis 25,0 °C (s16 ÷ 10). |
| H210 | Raumeinfluss Faktor | Konfiguration, 0,0 bis 6,0 in 0,1-Schritten. u8 ÷ 10, einheitenlos. Beispiel 2,5 entspricht Rohwert 25. Rücklesen nach dem Schreiben. |
| H181, H237, H2743 | Heizfreigabe und Betriebsarten | Ausschließlich Attribute zur Prüfung der manuellen Betriebsart. Keine Umschaltung und kein Schreibzugriff. |
| H56 | Warmwasserkomfort | Sensor, Auswahl und Boiler verwenden 0 = Niedrig, 1 = Mittel, 2 = Hoch, 4 = Smart Control. |
| H225 | Mehr Brauchwasser Restdauer | Bestätigter Sensor. Verbleibende Minuten oder „Inaktiv“ bei 0 bzw. leerem Wert. Ein Lesefehler ergibt „Nicht verfügbar“. |
| H697, H1069, H1070 | Mehr Brauchwasser und PV-Einfluss auf Heizung bzw. Brauchwasser | Taster schreibt einmal 1. Die beiden PV-Schalter schreiben 0 oder 1 und setzen eine am Hauptgerät konfigurierte PV-Quelle voraus. |
| I2196 | Umschaltventil | Bestätigt. 0 = Heizung, 1 = Brauchwasser. |
| I1975, I1976 | Alarm und Alarm ohne Modulbezug | Beide unter Sensoren. I1976 zeigt bei 0 „nein“, sonst die Nummer. I1975 bestätigt. 0 = nein, 221 = Niederdruckalarm (221), weitere Nummern als „Alarm (Code)“. Beide Quellen bleiben für die Filterdiagnose aktiv. |
| I2408 | Aktuelle elektrische Leistung Inneneinheit | Im Export und am Standort bestätigt. Bei anderen Ständen wird I2307 genannt. I2408 wird nicht zu I2305 addiert. |

NIBE dokumentiert BF1, GP1, Zusatzheizungsstufen und die Energiequellen in der [technischen Modbus-Information](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11). Die [S-Serie-Registerliste](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=18) ordnet I1078 dem aktiven temporären Warmwasserbetrieb zu. Die [Grundmodi für H56](https://www.nibe.eu/download/18.4d1eaac51986f0138e91021/1755261546766/Modbus%20S%20koppeling%20GBS%20eenvoudige%20uitleg.pdf) ergänzt der am Gerät geprüfte Smart-Control-Code 4. Code 3 bleibt gesperrt. Die Diagnosequellen H694, I1129, H783 und H799 entfallen.

### Brauchwassergrenzen

Die sechs geprüften Felder lesen Zehntelgrad und akzeptieren neue Werte von 5 bis 70 °C in Schritten zu 1 °C. Je Stufe gilt Start < Stopp. Für Start und Stopp gilt Niedrig < Normal < Hoch. Der normale Stopp muss mehr als 1 °C über dem niedrigen Stopp liegen. Bei 42 °C sind damit mindestens 44 °C wählbar. Bei einem hohen Stopp von 48 °C liegt die niedrige Grenze höchstens bei 47 °C. Der Normalwert kann sie weiter senken. H61 bleibt unberührt.

### Entfernter GP6-Status auf der VVM S320

NIBE beschreibt GP6 als [zweite Heizungsumwälzpumpe](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=12) und führt ihren Status in den [Betriebsinformationen](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=67). I2128 fehlt im Anlagenexport und liefert hier keinen Messwert. Die Integration liest I2128 nicht mehr. Die Matrix erhält den Eintrag als ausgeschlossene Quelle. Die [Einstellungen H1553 und H1554](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=53) betreffen Automatik und Drehzahlbegrenzung. [H2674](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=72) gehört zum Zubehör SAM. Diese Quellen und die GP1-Werte I1102 und I1636 belegen keinen aktuellen GP6-Betrieb. H2128 ist eine Zoneneinstellung. Es gibt keinen gesicherten Ersatz für den Status.

### Raumeinfluss und NAT

Die Heizkurve H26 und ihre Parallelverschiebung H30 bilden die Grundlage. Im laufenden Automatikbetrieb ist der Raumeinfluss aus. Bei „Heizen“ vergleicht die VVM den Sollwert H206 mit BT50 (I26). H210 gewichtet diese Abweichung. Der Faktor verändert weder H26 noch H30. Home Assistant zeigt den daraus resultierenden Vorlauf-Sollwert unter I1017 an. [Bedienung und Beispiel](README.md#raumthermostat)

Die [NIBE-Registerübersicht](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=8) bestätigt BT50 an I26. Die [Registerliste, Seiten 42 und 43](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=42) unterscheidet H202 für die Aktivierung, H206 für den Sollwert und H210 für den Faktor. Das gesonderte Zonenregister H2505 bleibt unberührt. Anzeige und Bedienung von H202, H206 und H210 sind im Betrieb bestätigt.

Für „Aus“ ist die Betriebsart entscheidend. Laut [NIBE, Seite 12](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=12) wirkt H181 auf die Heizfreigabe im manuellen Modus. Die Registerliste unterscheidet [H237 für eine externe Vorgabe](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=43) und [H2743 für die Betriebsart](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=73). Diese drei Register bleiben schreibgeschützt. Beim Wechsel Auto → Heizen werden der aktuelle BT50-Wert geprüft und nach Aktivierung von H202 als H206 gesetzt. Beim Wechsel von Heizen auf Auto am HA-Thermostat setzt die Integration zuerst H206 auf 20 °C (Rohwert 200) und bestätigt den Wert vor dem Abschalten des Raumeinflusses.

Das [VVM-Handbuch, Menü 7.1.6.2](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=55) bestätigt die Bereiche für NAT und Delta T. Delta T ist die Differenz zwischen Vorlauf und Rücklauf bei Normaußentemperatur. Die [Modbus-Liste, Seite 41](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=41) benennt beide Adressen.

### Heizkurvengrafik

Der Betreiber hat die Grafik im Livebetrieb als plausibel bestätigt. Die [VVM S320, Seiten 32 und 33](https://assetstore.nibe.se/hcms/v2.3/entity/document/875886/storage/ODc1ODg2LzAvbWFzdGVy#page=32) beschreibt die Parallelverschiebung um 5 °C bei zwei Schritten, die Vorlaufgrenzen und die eigene Heizkurve. [NIBE, Registerliste Seite 40](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=40) führt H39–45 in umgekehrter Punktreihenfolge. Die Zuordnung zu den Außentemperaturen folgt der [VVM-S320-Registerbelegung von TapHome](https://taphome.com/en/compatibility/nibe-vvm-s320/) und ist am eigenen Gerät noch zu prüfen. Für die Werkskurven zeigt die Grafik eine Näherung. I1 und I1017 markieren separat die tatsächliche Außenlufttemperatur und die Sollvorgabe des Reglers. [Berechnung und Grenzen](architektur.md)

### Entfernte Eintrittsluftmessung

Der Export führt I364 als S135-BT77 mit s16 ÷ 10 °C. Auch die [NIBE-Registerliste für BT77](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=6) verweist auf das Zubehör. Das Rohwort `0x8000` entspricht −32768 mit Vorzeichen und 32768 ohne Vorzeichen. Durch 10 geteilt wären das −3276,8 oder +3276,8 °C. Der Wechsel der 32-Bit-Wortreihenfolge wirkt sich auf ein einzelnes Register nicht aus. Für eine andere Skalierung fehlt ein Beleg. Deshalb entfällt diese Quelle. ERS-Außenluft I107 und Verdampfer I1622 bleiben eigenständig.

## F2050

| Register | Anzeige | Einordnung |
| --- | --- | --- |
| I1452, I1453 | Gerätetyp und Verdichtergröße EB101 | [NIBE V1.1, S. 24](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=24) führt zwei u8-Kennungen. I1452 bleibt intern. 21 ergänzt laut Betreiber „Luft-Wasser-Wärmepumpe“. I1453 zeigt unter Sensoren „Verdichterleistung Werksangabe“ mit 6 kW für F2050-6 bzw. 10 kW für F2050-10. Die Nennleistung ist eine Modellangabe. I1806 liefert die aktuelle thermische Leistung. Die 6 ist am Gerät bestätigt, die 10 bisher simuliert. |
| I550, I1801 | BP8 Taupunkttemperatur und BP4 Kondensatordruck | Als reguläre Sensoren bestätigt |
| I1478–1480, I1622 | BT12 Kondensator Vorlauf, BT14 Heißgastemperatur, BT15 Flüssigkeitsleitung und BT16 Verdampfertemperatur | Temperaturen in °C |
| I1803, I1854 | Verdichter Frequenz aktuell und Verdichter Frequenz angefordert | I1803 s16 ÷ 10 Hz. I1854 u8 in Hz, bestätigt. |
| I1805 | Abtauung | Die Detailwerte 0 = inaktiv, 1 = aktiv und 2 = passiv sind im Livetest verifiziert und unter Sensoren sichtbar. Der Binärsensor ist bei 1 und 2 an. „Abtauung Detail“ zeigt den Modus als Text und den Code in `raw_value`. [NIBE, S. 10](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=10) |
| I141, I1484 | Verdichter Status und Verdichter Status Detail | I141 verwendet Faktor 100. I1484 ist ein bestätigter regulärer Sensor. 20 = Standby, 40 = Abtauung, 60 = Heizbetrieb. |
| I1489, I1491 | Verdichter Starts und Verdichter Laufzeit gesamt | Jeweils u32, Faktor 1, am Gerät bestätigt. Die Einheit von I1491 ist hier Stunden. |
| I1493 | Verdichter Laufzeit gesamt Brauchwasser | EB101-EP14, u32, Faktor 1, h. Separater Abruf. Bestätigte Teilmenge von I1491. Der separate Korrektursensor ist im Betrieb bestätigt. |
| I1968 | Ventilatorstufe | Regulärer Sensor. Stufe × 10 %.  |

### Verdichter Status und Laufzeit

I141 verwendet die ursprüngliche Hz-Umrechnung u16 ÷ 100. Das Ergebnis 0 bedeutet Aus und 1 An. Der bislang unterstützte Rohwert 1 wird ebenfalls als An erkannt. Bei fehlendem oder uneindeutigem Wert verwendet die Integration I1803. 0 Hz bedeutet Aus, positive Frequenz An. Ohne gültige Quelle bleibt der Sensor nicht verfügbar. Die Attribute `status_register`, `status_code` und `status_text` zeigen die verwendete Quelle und den Zustand. Weil [NIBE I141 als Frequenzgrenze führt](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=3), ist der Abgleich mit dem Regler weiterhin sinnvoll.

Unter NIBE → Konfigurieren gibt es zwei getrennte Korrekturen. Die erste gilt für I1491, die zweite für I1493. Jede Bestätigung ersetzt nur den jeweiligen Zuschlag. Der neue Sensor „Verdichter Laufzeit gesamt Brauchwasser korrigiert“ addiert den Brauchwasserzuschlag lokal zu I1493. Die Originalstände und Mittelwerte bleiben von diesem Zuschlag unberührt.

„Verdichter Laufzeit Ø“ teilt die korrigierten Gesamtstunden durch I1489. „Verdichter Laufzeit heute Ø“ verwendet die Differenz der unveränderten Stundenstände geteilt durch die Differenz der Startzähler seit der ersten gültigen Messung des lokalen Tages. Beide Anzeigen umfassen alle Betriebsarten und runden auf ganze Minuten, etwa `1h 00min`. Ohne Starts gibt es keinen Mittelwert. Das Stundenregister liefert nur ganze Stunden. Eine kurze Laufzeit kann zunächst als `0h 00min` erscheinen.

### Ventilator

Die [Registerliste der S-Serie](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=33) führt I1968 als Lüftergeschwindigkeit von Modul 0 der Wärmepumpe 1. Für ein anderes Regelsystem nennt NIBE einen u8-Stufenwert für EB101-EP14. [SMO-40-Registertabelle, Seite 18](https://headless.nibe.eu/download/18.9a97aba184a9b5f272c79/1669796426064/Modbus%2040%20NIBE%20SMO%2040.pdf#page=18)

Die Anzeige von 10 % je Stufe ist im Betrieb bestätigt. Der Rohwert 2 ergibt 20 %, 7 ergibt 70 %. Nur 0 bis 10 sind zulässig. Eine Messung der tatsächlichen Drehzahl liegt damit weiterhin nicht vor. I556, I557 und I1974 entfielen nach dauerhaftem Nullwert. I301, I302, I551, I1481, I1802 und I1902 bleiben wie zuvor aus dem Leseplan entfernt.

## Symbole und Anzeige

Die Register und ihre Skalierung bleiben unverändert. I1975 und I1976 steuern jeweils ein Alarmsymbol. Nur Code 222 an mindestens einem der beiden Plätze aktiviert zusätzlich die Filtermeldung. I1805 bestimmt beide Abtauungsanzeigen. Die [Farben der optionalen Karte](README.md#icons-and-dashboard-colors) kennzeichnen Fühler und Zustände.

## Zustandsklassen

Die Prüfung der erzeugten `sensor`-Entitäten mit eingeschalteter Diagnose ergab im vorherigen Stand 21 Sensoren ohne Zustandsklasse. Im aktuellen Stand haben 45 von 63 Sensoren eine Klasse. Grundlage ist die [Home-Assistant-Dokumentation zu Zustandsklassen](https://contributors.home-assistant.io/core/entities/sensor/#state-classes).

| Klasse | Anzahl | Bedeutung |
| --- | ---: | --- |
| `measurement` | 34 | Momentanwerte einschließlich „COP aktuell“. Inaktive Zeiträume liefern keinen COP-Messwert. |
| `total_increasing` | 9 | Steigende Zähler einschließlich Verdichterstarts sowie I1491 und I1493. |
| `total` | 2 | Beide korrigierten Laufzeiten, da auch ein kleinerer Zuschlag möglich ist. |
| Keine | 18 | 7 Aufzählungen, 2 Alarmanzeigen, 3 formatierte Zeitanzeigen, 5 historische Stundenwerte und 1 feste Werksangabe. |

Historische Stundenwerte dürfen bei jedem neuen Zeitfenster sinken. Sie sind weder laufende Zähler noch Momentanleistungen. Die Nennleistung der F2050 ist eine feste Modellangabe. Textwerte und Aufzählungen eignen sich nicht für numerische Langzeitstatistiken.

## Energie und COP

I2305 (Stromaufnahme der Anlage), I2408 (elektrischer Anteil der Inneneinheit) und I1806 (Wärmeabgabe) melden `power` mit `measurement` in kW. I2408 ist in I2305 enthalten und wird weder zum Gesamtverbrauch noch zum Nenner des COP addiert. I3823 zählt elektrische Energie, I3821 erzeugte Wärme. Beide Zähler melden `energy` mit `total_increasing` in kWh. Die [Einrichtung im Energie-Dashboard](README.md#energie-dashboard) trennt Stromverbrauch und Wärmeerzeugung.

| Zeitraum | Quellen und Einheiten | Berechnung |
| --- | --- | --- |
| Bestehender Zählerstand | I3821 Energy log - Gesamtproduktion, I3823 Energy log - Gesamtverbrauch | Jeweils u32 ÷ 10 kWh, Zustandsklasse `total_increasing`. Ab der ersten gültigen Messung erscheinen die Stände der Anlage auf der F2050. Beide Stände und ihr Quotient sind an der Referenzanlage bestätigt. |
| Aktuell | I1806 Aktuelle thermische Leistung und I2305 Aktuelle elektrische Leistung, beide in kW | COP aktuell = I1806 ÷ I2305, nur bei positiver elektrischer Leistung. Bei Null als Ergebnis oder elektrischer Leistung bleibt der Messwert leer und `status_text` zeigt „inaktiv“. Lesefehler ergeben keine Anzeige. |
| Stundenfenster | I2283 und I2285 für Erzeugung sowie I2291 und I2293 für Verbrauch | Jeweils u32 ÷ 100 kWh. Die F2050 zeigt beide Betriebsarten und die Summe der erzeugten Energie. I2299 und I2301 entfallen. |
| Wärmemenge gesamt | I1575 und I1577, u32 ÷ 10 kWh | Auf der F2050 getrennt nach Warmwasser und Heizung, jeweils einschließlich interner Zusatzheizung. |
| Langzeit-COP | I3821 ÷ I3823 | Direkter Quotient der Gesamtzähler auf der F2050. Nur bei gültigem Wertepaar und positivem Verbrauch. I2166 und die bisherigen lokalen Energiezähler entfallen. |
| PV-Wärmemenge | I2180, s32 ÷ 10 kWh | „Energy log - Produktion durch PV erzeugt“ auf der F2050 bleibt außerhalb beider COP-Berechnungen. |

Die zehn Einträge beginnen mit „Energy log - “. Produktion einschließlich PV trägt Wärmewellen, Verbrauch einen umrandeten Blitz. I2283 und I2285 ergeben zusammen „Energy log - Produktion gesamt letzte Stunde“.

Die Zuordnung der Gesamtzähler folgt der [NIBE-Versionshistorie](https://www.nibe.eu/webdav/files/myuplink_changelog/nibe-n.pdf#page=12). Für die Interpretation des Langzeit-COP müssen beide Zähler denselben Zeitraum und passende Systemgrenzen abdecken. Die Zuordnung zur Gerätekarte legt die erfassten Komponenten nicht fest.

### Was misst I2180?

NIBE ordnet die Gesamtenergie dem Modul EME 20 zu. Dieses Modul verbindet die VVM S320 mit dem PV-Wechselrichter. Die S-Serie führt unter I2178 die mittlere Leistung und unter I2180 einen Energiezähler. I2726 beschreibt, wofür Solarenergie eingesetzt wird. [NIBE Modbus S-Serie, Seite 15](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=15) und [VVM S320, Installateurhandbuch](https://www.nibe.eu/assets/documents/30866/631802-1.pdf#page=64)

Der Betreiber hat I2180 anhand historischer Daten für diese Anlage als PV-bezogenen Wärmemengenzähler bestätigt. Die Zuordnung gilt für diesen Standort. Daraus lässt sich keine allgemeine Messung des elektrischen Eigenverbrauchs ableiten.

## ERS10-400

Die bestätigten Temperaturen I19 (BT20 Ablufttemperatur), I20 (BT21 Fortlufttemperatur), I42 (BT22 Zulufttemperatur) und I107 (BT23 Außenlufttemperatur) verwenden s16 ÷ 10 °C. I2251 und I2252 zeigen die Leistung der Abluft- und Zuluftventilatoren in Prozent. „Wärmerückgewinnung“ berechnet sich als `100 × (I42 − I107) ÷ (I19 − I107)`. Der Nenner muss positiv sein. Nachheizung und Bypass können den Wert beeinflussen.

Alle ERS-Werte, Sensoren und Eingabefelder sind im Betrieb bestätigt. H104 versorgt die Anzeige „Ventilationsmodus“, die Auswahl „Ventilationsstufe“ und die Klimaentität „Lüftungsanlage“. Diese verwendet den Modus `fan_only` und zeigt BT22 nach dem Wärmetauscher als Isttemperatur. 0 entspricht Normal, 1 bis 4 der jeweiligen Stufe. Die Rückkehrzeit kann der Regler vorgeben. H1021–1025, H1038–1042 und H119 sind dauerhaft freigeschaltete Eingabefelder. Doppelte Diagnosesensoren entfallen. H1043 wird weder gelesen noch geschrieben. „Bypasstemperatur“ ist der bestätigte Einstellwert H1044 unter Konfiguration. Er ist in ganzen Grad von 2 bis 10 °C einstellbar. [NIBE-Registerliste für H104](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=41) und [ERS S10-400, Menü 1.2.1](https://www.nibe.eu/assets/documents/27735/531298-2.pdf#page=17)

Der Anlagenexport enthält keinen belegten elektrischen Leistungswert für die ERS. Die beiden Prozentwerte erlauben keine Umrechnung in kW. Für einen unabhängigen Vergleich liefert der externe Zigbee-Zähler rund 0,037 kW (37 W).

### Alarm Filterwechsel

Beide Nummern müssen lesbar sein. Bei zwei Nullen bleibt der Taster verfügbar, aber gesperrt. Die [Dashboard-Karte](docs/nibe-filter-reset.js) zeigt ihn dann grau an. Bei einer alleinigen Filtermeldung wird `reset_allowed` wahr.

Das benutzerdefinierte Attribut `Wartung` spiegelt den Filteralarm als wahr, falsch oder bei unklarem Zustand null. Die HA-Geräteklasse bleibt `problem`.

Die Matrix enthält kein eindeutiges Filterbit für ERS 1. H119 ist das Intervall in Monaten. I2195 würde auch fremde Klasse-1-Alarme erfassen. Der [NIBE-Alarmkatalog](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59) nennt 222 als allgemeine Filtermeldung und separate Codes für weitere ERS-Geräte. Die [NIBE-Registerliste](https://headless.nibe.eu/download/18.64bc354518bf84a3225469/1700834020193/Modbus%20register%20S-serien%20V1.1.pdf#page=33) benennt I1975 und I1976 als Alarmnummern. Der Export führt s16 statt u16. Der positive Code 222 ist in beiden Darstellungen identisch.

| Gelesene Alarmnummern | Binärsensor | Attribut `status_code` |
| --- | --- | --- |
| Mindestens eine Nummer ist 222 | Ein, Text „Filterwechsel“ | 1 |
| Beide Nummern gültig, keine davon 222 | Aus | 0 |
| Eine Nummer fehlt und die andere liefert keinen Treffer | Unbekannt | leer |
| Keine Nummer verfügbar | Nicht verfügbar | leer |

Der Taster „Alarm Filterwechsel zurücksetzen“ bietet die HA-Aktion „Drücken“ an. H22 ist laut [NIBE, Seite 11](https://www.nibe.eu/download/18.42a6470a1963dded290bb1/1746538843623/Technical%20information%20Modbus%20S-Series.pdf#page=11) ein allgemeiner Alarmreset. Ein eigenes Register nur für die ERS-Filterwartung ist in der Matrix nicht vorhanden. Vor den beiden Schreibvorgängen 0 und 1 liest die Integration jeweils beide Alarmnummern erneut. Sie benötigt mindestens einmal 222 und sonst nur 0 oder 222. Ein anderer Code oder ein unvollständiges Wertepaar sperrt den Reset. Verdeckte oder zeitgleich neu auftretende Alarme sind möglich. Vorher am Regler prüfen. Der Taster verändert H119 nicht. Der geprüfte Funktionsumfang bleibt in der Nutzungsphase unverändert. Die [Prüfliste](KNOWN_ISSUES.md) enthält das Messprotokoll.

## Störungen der ERS10-400

Die [Matrix](registermatrix.csv) enthält für ERS 1 (AZ30) keinen eigenen Sammelstörkontakt. I134 ist der Relaisstatus, I358 eine Blockierung und I2195 eine anlagenweite Alarmklasse. Keiner dieser Werte allein belegt eine ERS-Störung.

Der Binärsensor **Störung Wohnraumlüftung** nutzt die bereits gelesenen Alarmnummern I1975 und I1976. Die Zuordnung gilt für die VVM S320 mit ERS 1. Grundlage sind der [Alarmkatalog der S-Serie](https://www.nibe.eu/sv-se/support/larmkoder?sv.12.11473d79186620520971f59.route=%2Fall%2Fnoah&sv.target=12.11473d79186620520971f59) und die [NIBE-Liste der A-Alarme, S. 1–3](https://headless.nibe.eu/download/18.63a538118cfe56782c1087/1705998315513/Kopia%20av%20Alarmslist%20A-Larm.pdf).

| Code | Zuordnung |
| --- | --- |
| 113 / 114 | Fühlerfehler BT20 Abluft / BT21 Fortluft |
| 115 / 130 | Fühlerfehler BT22 Zuluft / BT23 Außenluft |
| 270 | Kommunikationsstörung mit ERS 1 |
| 388 | ERS 1 durch Niveauschalter blockiert |

Für 115 nennt der S-Katalog AZ30-BT22, die PDF-Liste AZ20-BT22. Die Auswertung folgt dem S-Katalog und der BT22-Zuordnung der Referenzanlage. Die Bestätigung im Feld steht aus. Andere Lüftungsgeräte und ERS-S40-spezifische Codes sind ausgenommen. Code 222 bleibt eine Wartungsmeldung.

Ein Treffer genügt für „Ein“. Zwei gültige Werte ohne Treffer ergeben „Aus“. Bei nur einem gültigen Wert ohne Treffer bleibt der Zustand unbekannt, ohne gültige Werte ist der Sensor nicht verfügbar. Die Attribute `alarm_registers`, `ers_fault_codes` und `ers_fault_messages` zeigen die gelesenen Nummern und die erkannten ERS-Meldungen. Die zwei Plätze zeigen möglicherweise nur einen Teil aller anstehenden Alarme.
