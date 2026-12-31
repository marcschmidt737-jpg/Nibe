"""Local VVM heating curve preview. Never used for control decisions."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, floor

from homeassistant.components.image import ImageEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DeviceKey
from .coordinator import NibeCoordinator, NibeSnapshot
from .entity import NibeLocalEntity
from .registers import CURVE_POINTS


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Expose the diagram on the VVM device and in standard picture cards."""
    async_add_entities([NibeHeatingCurveImage(entry.runtime_data.coordinator)])


@dataclass(frozen=True, slots=True)
class HeatingCurve:
    """Validated chart data from a single poll, with optional live readings."""

    number: int
    offset: int
    outdoor: float | None
    target: float | None
    minimum: float | None
    maximum: float | None
    points: tuple[float, ...]

    @classmethod
    def from_snapshot(cls, data: NibeSnapshot | None) -> HeatingCurve | None:
        if data is None:
            return None

        def value(key: str, low: float, high: float) -> float | None:
            reading = data.readings.get(key)
            if reading is None or reading.error or reading.value is None:
                return None
            return reading.value if low <= reading.value <= high else None

        number = value("heating_curve", 0, 15)
        offset = value("heating_curve_offset", -10, 10)
        if number is None or offset is None:
            return None
        minimum, maximum = value("curve_min", 5, 80), value("curve_max", 5, 80)
        if minimum is not None and maximum is not None and minimum > maximum:
            minimum = maximum = None
        points = []
        if number == 0:
            for spec in CURVE_POINTS:
                point = value(spec.key, 5, 80)
                if point is None:
                    return None
                points.append(point)
        return cls(
            int(number), int(offset), value("bt1_outdoor", -60, 60),
            value("supply_target", 0, 100), minimum, maximum, tuple(points),
        )

    def supply(self, outdoor: float, offset: int) -> float:
        """Interpolate H39–45 or draw a labelled linear approximation."""
        if self.number == 0:
            # H39 (P7) at +20 °C through H45 (P1) at -40 °C.
            position = min(6.0, max(0.0, (20 - outdoor) / 10))
            index = min(int(position), 5)
            start, end = self.points[index:index + 2]
            base = start + (end - start) * (position - index)
        else:
            # VVM S320 manual, curve 9, offset 0: approx. 41 °C at 0 °C.
            # The factory lookup tables are not exposed over Modbus.
            base = 20 + (20 - outdoor) * (41 - 20) / 20 * self.number / 9
        shifted = base + 2.5 * offset
        if self.minimum is not None:
            shifted = max(shifted, self.minimum)
        if self.maximum is not None:
            shifted = min(shifted, self.maximum)
        return shifted

    @property
    def offset_label(self) -> str:
        return f"{self.offset:+d}" if self.offset else "0"

    def svg(self) -> bytes:
        """Render only validated numbers and static text, without external assets."""
        warm = max(20, ceil((self.outdoor or 0) / 10) * 10)
        cold = min(-40, floor((self.outdoor or 0) / 10) * 10)
        samples = range(warm, cold - 1, -1)
        peak = max(self.target or 0, *(self.supply(t, d) for t in samples for d in (0, self.offset)))
        top = max(40, ceil((peak + 2) / 10) * 10)
        step = 10 if top <= 80 else 20

        def x(temp: float) -> float:
            return 82 + 816 * (warm - temp) / (warm - cold)

        def y(temp: float) -> float:
            return 464 - 296 * max(temp, 0) / top

        def temperature(temp: float | None) -> str:
            return f"{temp:.1f} °C".replace(".", ",") if temp is not None else "–"

        def line(offset: int, style: str) -> str:
            points = " ".join(f"{x(t):.1f},{y(self.supply(t, offset)):.1f}" for t in samples)
            return f'<polyline points="{points}" fill="none" stroke-linejoin="round" {style}/>'

        title = f"Heizkurve {self.number}" if self.number else "Eigene Kurve"
        source = "Näherung" if self.number else "P7 – P1"
        if self.minimum is None or self.maximum is None:
            source += " · Grenzen unvollständig"
        parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" viewBox="0 0 960 600">',
            f'<title>{title} · Offset {self.offset_label} · {source}</title>',
            '<rect width="960" height="600" rx="22" fill="#121e2c"/>',
            '<g font-family="Arial, sans-serif" font-size="24" fill="#b9cada">',
            f'<text x="44" y="52" font-size="32" fill="#ffffff" font-weight="bold">{title}</text>',
            f'<text x="44" y="91">Offset {self.offset_label}</text>',
            '<text x="535" y="45" text-anchor="middle">Außen · BT1</text>',
            f'<text x="535" y="91" text-anchor="middle" fill="#ffcc72" font-size="36">{temperature(self.outdoor)}</text>',
            '<text x="910" y="45" text-anchor="end">Vorlauf Soll · VVM</text>',
            f'<text x="910" y="91" text-anchor="end" fill="#ffffff" font-size="36">{temperature(self.target)}</text>',
            '<path d="M44 114H916" stroke="#394a5d"/>',
            '<text x="44" y="148">Vorlauf (°C)</text>',
            f'<text x="913" y="148" text-anchor="end">{source}</text>',
        ]
        for t in range(0, top + 1, step):
            parts.append(f'<path d="M82 {y(t):.1f}h816" stroke="#394a5d"/>')
            parts.append(f'<text x="65" y="{y(t)+8:.1f}" text-anchor="end">{t}</text>')
        for t in range(warm, cold - 1, -10):
            parts.append(f'<path d="M{x(t):.1f} 168v296" stroke="#394a5d"/>')
            parts.append(f'<text x="{x(t):.1f}" y="499" text-anchor="middle">{t}</text>')
        if self.offset:
            parts.append(line(0, 'stroke="#adbed0" stroke-width="4" stroke-dasharray="10 9"'))
            parts.append('<path d="M44 562h60" stroke="#adbed0" stroke-width="4" stroke-dasharray="10 9"/>')
            parts.append('<text x="115" y="570">Ohne Offset</text>')
        parts.append(line(self.offset, 'stroke="#4ce0ca" stroke-width="6"'))
        parts.append('<path d="M330 562h55" stroke="#4ce0ca" stroke-width="6"/>')
        parts.append(f'<text x="396" y="570">Offset {self.offset_label}</text>')
        if self.outdoor is not None:
            current = x(self.outdoor)
            parts.append(f'<path d="M{current:.1f} 168v296" stroke="#ffcc72" stroke-width="3" stroke-dasharray="7 6"/>')
            if self.target is not None:
                parts.append(f'<circle cx="{current:.1f}" cy="{y(self.target):.1f}" r="10" stroke="#121e2c" stroke-width="3" fill="#ffcc72"/>')
                parts.append('<circle cx="630" cy="562" r="9" fill="#ffcc72"/>')
                parts.append('<text x="651" y="570">Regler-Sollwert</text>')
        parts.append('<text x="490" y="531" text-anchor="middle">Außentemperatur (°C)</text></g></svg>')
        return "".join(parts).encode("utf-8")


class NibeHeatingCurveImage(NibeLocalEntity, ImageEntity):
    """Update the image timestamp only when its input data changes."""

    _attr_content_type = "image/svg+xml"
    _attr_icon = "mdi:chart-line"

    def __init__(self, coordinator: NibeCoordinator) -> None:
        ImageEntity.__init__(self, coordinator.hass)
        NibeLocalEntity.__init__(self, coordinator, DeviceKey.VVM, "heating_curve", "Heizkurve Grafik")
        self._curve: HeatingCurve | None = None
        self._update_curve()

    @property
    def available(self) -> bool:
        return super().available and self._curve is not None

    @callback
    def _update_curve(self) -> None:
        data = self.coordinator.data
        curve = HeatingCurve.from_snapshot(data) if self.coordinator.last_update_success else None
        if self._curve != curve:
            self._curve = curve
            self._attr_image_last_updated = data.updated_at if curve is not None else None

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_curve()
        super()._handle_coordinator_update()

    async def async_image(self) -> bytes | None:
        return self._curve.svg() if self.available else None
