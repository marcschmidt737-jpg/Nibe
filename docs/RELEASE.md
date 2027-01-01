# Erste stabile Version v1.0.0

## Vorbereitung auf GitHub

1. Prüfe [Manifest](../custom_components/nibe/manifest.json), [Changelog](../CHANGELOG.md), [Lizenz](../LICENSE), [Kompatibilität](../COMPATIBILITY.md) und die [offenen Prüfungen](../KNOWN_ISSUES.md). Die Versionsnummer im Manifest und der Git-Tag lauten `1.0.0`. Das vorangestellte v dient nur der Anzeige.
2. Prüfe den vollständigen Dateistand und verwende den geprüften Commit als Ziel. RC4 und RC5 bleiben als frühere Vorabversionen erhalten.
3. Öffne [Releases](https://github.com/marcschmidt737-jpg/Nibe/releases) und bearbeite den Entwurf für 1.0.0. Falls noch keiner existiert, wähle **Draft a new release**. Übernimm den Titel und den zweisprachigen Text unten. Wähle den Tag `1.0.0` für die Erstellung beim Veröffentlichen.
4. Wähle eine reguläre Veröffentlichung ohne **Pre-release**. Verwende **Latest**, falls GitHub diese Option anbietet. Ein zusätzliches ZIP ist bei der aktuellen Ordnerstruktur und [hacs.json](../hacs.json) nicht erforderlich.
5. Speichere mit **Save draft**. Öffne den Entwurf erneut und prüfe Tag, Ziel, Kennzeichnung und Text. Der Entwurf ist noch keine öffentliche Version.

## Nach Freigabe

Erst **Publish release** veröffentlicht die stabile Version. Prüfe anschließend die öffentliche Release-Seite und die Versionsauswahl im [Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=marcschmidt737-jpg&repository=Nibe&category=integration) bei deaktivierten Vorabversionen. Dokumentiere Erstinstallation und Update von RC5 unter KI-48.

## Titel

NIBE for Home Assistant v1.0.0 — First stable release

## Veröffentlichungstext

```markdown
## Deutsch

Erste stabile Version für NIBE VVM S320, F2050 und ERS10-400. Die Integration liest lokale Modbus-Register aus und ordnet die Messwerte den drei Geräten zu. Die getestete Kombination umfasst die F2050-6.

- Die VVM regelt die Wärmepumpe selbstständig. Auto folgt der Heizkurve. Heizen ergänzt den Raumeinfluss mit BT50, Wunschtemperatur und einstellbarem Faktor. Beim Wechsel zurück auf Auto setzt die Integration zuerst den Sollwert auf 20 °C.
- Die beiden PV-Schalter benötigen eine am Hauptgerät konfigurierte PV-Quelle.
- Die Symbole wurden in RC5 bestätigt. Beim Update bleiben Entitäts-IDs, Einstellungen und Laufzeitkorrekturen erhalten. Behalte den vorhandenen Integrationseintrag.
- Die Lizenz erlaubt den privaten, nichtkommerziellen Dauerbetrieb der unveränderten Integration.

[Installation und Update](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0/README.md#installation-und-update) · [Raumthermostat](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0/README.md#raumthermostat) · [Prüfplan](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0/KNOWN_ISSUES.md)

## English

First stable version for NIBE VVM S320, F2050 and ERS10-400. The integration reads local Modbus registers and groups detailed measurements by physical device. The field-tested setup includes the F2050-6.

- NIBE retains control. Auto follows the heating curve. Heat adds BT50 room feedback, a room target and an adjustable influence factor. Switching back to Auto first resets the target to 20 °C.
- Both PV switches require a PV source configured on the main controller.
- The icons passed field testing in RC5. Keep the existing entry when upgrading to preserve entity IDs, settings and runtime corrections.
- The license permits ongoing private, noncommercial use of the unmodified integration.

[Install or update](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0/README.md#install-or-update) · [Compatibility](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0/COMPATIBILITY.md) · [License](https://github.com/marcschmidt737-jpg/Nibe/blob/1.0.0/LICENSE)
```
