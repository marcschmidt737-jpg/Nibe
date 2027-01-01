# GitHub-Pre-Release für NIBE 1.0.0-rc.2

## Vorbereitung

1. In [manifest.json](../custom_components/nibe/manifest.json) die Version `1.0.0-rc.2` kontrollieren. Die Hinweise im [Changelog](../CHANGELOG.md) und die [offenen Prüfungen](../KNOWN_ISSUES.md) mit dem geplanten Stand abgleichen.
2. Auf GitHub den geprüften Commit auf `main` auswählen. Wenn seitdem Änderungen hinzugekommen sind, den Tag direkt am geprüften Commit erstellen.
3. [Neues Release öffnen](https://github.com/marcschmidt737-jpg/Nibe/releases/new). Unter **Choose a tag** den neuen Tag `1.0.0-rc.2` ohne vorangestelltes v anlegen. Das Ziel muss der geprüfte Stand sein.
4. Titel und Text unten übernehmen. **This is a pre-release** aktivieren. Den Kandidaten nicht als **Latest** markieren. Ein separates ZIP ist bei der aktuellen Ordnerstruktur und [hacs.json](../hacs.json) entbehrlich.
5. Zunächst **Save draft** wählen. Nach der Prüfung **Publish release** auswählen. Ein Entwurf oder ein Tag allein veröffentlicht keine Marketplace-Version.
6. Im [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration) die Versionsauswahl prüfen. Für automatische RC-Updates **Include pre-releases** aktivieren. Nach Installation und Neustart die Versionsnummer in Home Assistant bestätigen.

Die nächsten Änderungen erhalten einen neuen Kandidaten-Tag. Die stabile Version `1.0.0` bleibt einer eigenen Freigabe vorbehalten.

## Titel

NIBE for Home Assistant 1.0.0-rc.2 — Public release candidate

## Release-Text zum Kopieren

```markdown
**Release candidate for public testing. This build is unstable and can change equipment settings.**

Anyone may test the unmodified integration for private, noncommercial evaluation under the repository license. No invitation is required.

### Before updating

- Review automations that read the room target number. It is now an input-only field. It no longer publishes a stored setpoint.
- Switching the room thermostat from Heat to Auto resets the target to 20 °C before disabling room influence. Check both settings at the controller on first use.
- If you use the optional room target dashboard card, replace its JavaScript file with the version in this release and reload the dashboard.

### What to test

- In Heat mode, submit a new room target between 16 and 25 °C. Confirm it at the controller.
- Switch to Auto and confirm the 20 °C reset. Check that the input is disabled.
- Verify your VVM S320, F2050 and ERS10-400 readings. Please include firmware and integration versions in reports and remove identifying information.

[Installation](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.2/README.md#install-or-update) · [Known issues](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0-rc.2/KNOWN_ISSUES.md) · [Report an issue](https://github.com/marcschmidt737-jpg/Nibe/issues)
```

Die Schritte folgen den Anleitungen für [GitHub-Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) und [Versionen im Home Assistant Marketplace](https://contributors.home-assistant.io/marketplace/guides/releases/).
