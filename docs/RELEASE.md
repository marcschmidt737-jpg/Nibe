# NIBE für Home Assistant v1.0.1

## Freigabe prüfen

1. Vergleiche die Version `1.0.1` im [Manifest](../custom_components/nibe/manifest.json) mit dem [Changelog](../CHANGELOG.md). Prüfe die [Kompatibilität](../COMPATIBILITY.md) und den [Prüfstand](../KNOWN_ISSUES.md).
2. Führe in einer Home-Assistant-Testumgebung `python -m unittest discover -s tests` und mit Node.js `node --test tests/nibe-icons.test.cjs` aus.
3. Aktualisiere die Testinstallation und behalte den vorhandenen Eintrag. Prüfe die drei Leistungssensoren und die beiden Zähler anhand der [Anleitung](../README.md#energie-dashboard). Kontrolliere insbesondere die Auswahl für Leistung und Energie sowie den Erhalt der bisherigen Statistik.
4. Wähle auf [GitHub](https://github.com/marcschmidt737-jpg/Nibe/releases) **Draft a new release** und den geprüften Commit für den Tag `1.0.1`. Verwende den Text unten. Speichere den Entwurf mit **Save draft**. Veröffentliche die stabile Version erst nach Freigabe und prüfe anschließend die Versionsauswahl im Marketplace.

## Titel

NIBE for Home Assistant v1.0.1 — Energy dashboard

## Deutsch

Die [Anleitung für das Energie-Dashboard](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.1/README.md#energie-dashboard) zeigt, wie du den Stromverbrauch der Wärmepumpe erfasst, die Inneneinheit als Teilverbraucher einrichtest und die erzeugte Wärme separat anzeigst.

Die Klassen der drei Leistungssensoren sind jetzt explizit festgelegt und zusammen mit den beiden Energiezählern durch einen Test abgesichert. Behalte beim Update den vorhandenen Eintrag. Entitäts-IDs, Einheiten und Regelung bleiben unverändert. KI-48 (Installation) und KI-51 (COP und Statistik) sind bestätigt und abgeschlossen.

## English

The [Energy dashboard guide](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.1/README.md#energy-dashboard) explains how to monitor heat pump electricity use, track the indoor unit as a downstream device and display heat output separately.

The three power sensors now declare their classes explicitly. A regression test covers these sensors and both energy meters. Keep the existing entry when upgrading. Entity IDs, units and controls remain unchanged. KI-48 (installation) and KI-51 (COP and statistics) have been verified and closed.
