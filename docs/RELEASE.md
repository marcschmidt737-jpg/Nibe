# GitHub-Pre-Release für NIBE 1.0.0-rc.4

## Vorbereitung

1. In [manifest.json](../custom_components/nibe/manifest.json) die Version `1.0.0-rc.4` kontrollieren. Die [Kompatibilität](../COMPATIBILITY.md), die Hinweise im [Changelog](../CHANGELOG.md) und die [offenen Prüfungen](../KNOWN_ISSUES.md) mit dem geplanten Stand abgleichen.
2. Auf GitHub den geprüften Commit auf `main` auswählen. Wenn seitdem Änderungen hinzugekommen sind, den Tag direkt am geprüften Commit erstellen.
3. [Neues Release öffnen](https://github.com/marcschmidt737-jpg/Nibe/releases/new). Unter **Choose a tag** den neuen Tag `1.0.0-rc.4` ohne vorangestelltes v anlegen. Das Ziel muss der geprüfte Stand sein.
4. Titel und Text unten übernehmen. **This is a pre-release** aktivieren. Den Kandidaten nicht als **Latest** markieren. Ein separates ZIP ist bei der aktuellen Ordnerstruktur und [hacs.json](../hacs.json) entbehrlich.
5. Zunächst **Save draft** wählen. Nach der Prüfung **Publish release** auswählen. Ein Entwurf oder ein Tag allein veröffentlicht keine Marketplace-Version.
6. Im [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration) die Versionsauswahl prüfen. Für automatische RC-Updates **Include pre-releases** aktivieren. Nach Installation und Neustart die Versionsnummer in Home Assistant bestätigen.

Die nächsten Änderungen erhalten einen neuen Kandidaten-Tag. Die stabile Version `1.0.0` bleibt einer eigenen Freigabe vorbehalten.

## Titel

NIBE for Home Assistant 1.0.0-rc.4 — Public release candidate

## Veröffentlichungstext

```markdown
This is an unstable public release candidate for private, noncommercial testing. VVM S320 and ERS10-400 controls are enabled on installation and upgrade. Review existing automations before restarting.

### What changed
- The F2050 now has separate local runtime corrections for total hours and hot water hours. Open NIBE → Configure and choose the second correction for hot water.
- The new correction starts at zero. Existing offsets, original counters and averages are preserved. No additional Modbus requests or writes are required.
- The test log includes 24 more field confirmations. The compatibility list distinguishes the tested F2050-6 from simulated F2050-10 model detection.

### Testing
The reference installation uses Home Assistant Core 2026.12.4, VVM S320, F2050-6 and ERS10-400. Please check Marketplace installation, the new correction after restart and current COP statistics. Remove personal data before submitting feedback.

[Installation](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.4/README.md#install-or-update) · [Compatibility](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.4/COMPATIBILITY.md) · [Known issues](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.4/KNOWN_ISSUES.md) · [Report an issue](https://github.com/marcschmidt737-jpg/Nibe/issues)
```
