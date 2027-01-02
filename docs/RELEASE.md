# NIBE für Home Assistant v1.0.2

## Freigabe prüfen

1. Vergleiche die Version `1.0.2` im [Manifest](../custom_components/nibe/manifest.json) mit dem [Changelog](../CHANGELOG.md). Prüfe die [Kompatibilität](../COMPATIBILITY.md) und den [Prüfstand](../KNOWN_ISSUES.md).
2. Führe in einer Home-Assistant-Testumgebung `python -m unittest discover -s tests` und mit Node.js `node --test tests/nibe-icons.test.cjs` aus.
3. Prüfe nach dem Update den neuen ERS-Binärsensor, den getrennten Filteralarm und das Dashboard ab 0.4.1. Berücksichtige KI-55. Prüfe die MIT-Lizenz im Paket.
4. Wähle auf [GitHub](https://github.com/marcschmidt737-jpg/Nibe/releases) **Draft a new release** und den geprüften Commit für den Tag `1.0.2`. Verwende den Text unten. Speichere den Entwurf mit **Save draft**. Veröffentliche die stabile Version erst nach Freigabe und prüfe anschließend die Versionsauswahl im Marketplace.

## Titel

NIBE for Home Assistant v1.0.2 — ERS 1 alarms and MIT license

## Deutsch

Der neue Sensor „Störung Wohnraumlüftung“ erkennt sechs ERS-1-Alarmcodes der VVM S320. Filterwartung bleibt separat. Das Dashboard ab 0.4.1 übernimmt die Zuordnung. Die Tests erfolgten mit simulierten Werten. Die Bestätigung im Feld steht aus. Der Projektcode steht nun unter der MIT-Lizenz.

## English

The new “Störung Wohnraumlüftung” sensor recognizes six ERS 1 alarm codes reported by the VVM S320. Filter maintenance remains separate. Dashboard 0.4.1 and later recognize the sensor automatically. Simulated tests passed. Field confirmation is pending. The project code is now MIT licensed.
