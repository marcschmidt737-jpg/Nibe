# GitHub-Pre-Release für NIBE 1.0.0-rc.5

## Vorbereitung

1. In [manifest.json](../custom_components/nibe/manifest.json) die Version `1.0.0-rc.5` kontrollieren. Die [Kompatibilität](../COMPATIBILITY.md), die Hinweise im [Changelog](../CHANGELOG.md) und die [offenen Prüfungen](../KNOWN_ISSUES.md) mit dem geplanten Stand abgleichen.
2. Auf GitHub den geprüften Commit auf `main` auswählen. Wenn seitdem Änderungen hinzugekommen sind, den Tag direkt am geprüften Commit erstellen.
3. [Neues Release öffnen](https://github.com/marcschmidt737-jpg/Nibe/releases/new). Unter **Choose a tag** den neuen Tag `1.0.0-rc.5` ohne vorangestelltes v anlegen. Das Ziel muss der geprüfte Stand sein.
4. Titel und Text unten übernehmen. Unter **Release label** die Option **Pre-release** wählen. Den Kandidaten nicht als **Latest** markieren. Ein separates ZIP ist bei der aktuellen Ordnerstruktur und [hacs.json](../hacs.json) entbehrlich.
5. Zunächst **Save draft** wählen. Nach der Prüfung **Publish release** auswählen. Ein Entwurf oder ein Tag allein veröffentlicht keine Marketplace-Version.
6. Im [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration) die Versionsauswahl prüfen. Für automatische RC-Updates **Include pre-releases** aktivieren. Nach Installation und Neustart die Versionsnummer in Home Assistant bestätigen.

RC5 ist der letzte geplante Kandidat. Die stabile Version `1.0.0` bleibt einer eigenen Freigabe vorbehalten.

## Titel

NIBE for Home Assistant 1.0.0-rc.5 — Final release candidate

## Veröffentlichungstext

```markdown
This is the final planned release candidate for private, noncommercial testing. It is not a stable release. Review automations before restarting. VVM S320 and ERS10-400 controls remain enabled.

### What changed
- Consistent default icons across the VVM S320, F2050 and ERS10-400. Thermal production and electrical consumption now have distinct symbols.
- Alarm icons change with the reported state. Missing data stays distinct from a confirmed all-clear.
- The optional NIBE dashboard card adds probe colors and live alarm and defrost colors. Native Home Assistant pages keep their theme colors.
- The hot water runtime correction passed field testing. No changes to register access, entity IDs or device commands.

### Upgrade
Keep your existing integration entry. If you use the optional filter reset card, refresh its JavaScript file. The new color card is optional and installed separately. Please check the new icons after restarting.

[Installation](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.5/README.md#install-or-update) · [Icon guide](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.5/README.md#icons-and-dashboard-colors) · [Compatibility](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.5/COMPATIBILITY.md) · [Known issues](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.5/KNOWN_ISSUES.md)
```
