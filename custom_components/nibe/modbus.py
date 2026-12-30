"""Register planning and decoding over Home Assistant's shared Modbus unit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias

from modbus_connection import ModbusError, ModbusUnit

from .const import RegisterType
from .registers import RegisterSpec

RawValue: TypeAlias = int | float


class RegisterDecodeError(ValueError):
    """A raw Modbus word sequence does not match its register definition."""


@dataclass(frozen=True, slots=True)
class RegisterBlock:
    """A contiguous read from one Modbus register space."""

    register_type: RegisterType
    start: int
    count: int
    specs: tuple[RegisterSpec, ...]


@dataclass(frozen=True, slots=True)
class RegisterReading:
    """Decoded register value plus raw words for diagnostics."""

    spec: RegisterSpec
    raw_words: tuple[int, ...]
    raw_value: int | None
    value: RawValue | None
    error: str | None = None


def build_read_plan(
    specs: tuple[RegisterSpec, ...], *, max_words: int = 120
) -> tuple[RegisterBlock, ...]:
    """Coalesce adjacent addresses without crossing register spaces or holes."""
    ordered = sorted(specs, key=lambda spec: (spec.register_type.value, spec.address))
    blocks: list[RegisterBlock] = []
    current: list[RegisterSpec] = []
    current_type: RegisterType | None = None
    start = end = 0

    def flush() -> None:
        if current:
            blocks.append(
                RegisterBlock(current_type, start, end - start + 1, tuple(current))
            )

    for spec in ordered:
        spec_end = spec.address + spec.width - 1
        can_extend = (
            current
            and spec.register_type == current_type
            and spec.address <= end + 1
            and spec_end - start + 1 <= max_words
        )
        if not can_extend:
            flush()
            current = [spec]
            current_type = spec.register_type
            start = spec.address
            end = spec_end
        else:
            current.append(spec)
            end = max(end, spec_end)
    flush()
    return tuple(blocks)


def decode_words(
    spec: RegisterSpec, words: tuple[int, ...], *, word_order: str = "little"
) -> tuple[int, RawValue]:
    """Decode signed/unsigned NIBE data and apply its CSV divisor."""
    if len(words) != spec.width:
        raise RegisterDecodeError(
            f"{spec.key} needs {spec.width} words, received {len(words)}"
        )
    if word_order not in {"big", "little"}:
        raise RegisterDecodeError(f"Unknown word order: {word_order}")
    if any(not 0 <= word <= 0xFFFF for word in words):
        raise RegisterDecodeError(f"{spec.key} contains a word outside uint16")

    data_type = spec.data_type
    if data_type in {"u8", "s8"}:
        raw = words[0] & 0xFF
        bits = 8
    elif data_type in {"u16", "s16"}:
        raw = words[0]
        bits = 16
    elif data_type in {"u32", "s32"}:
        high, low = words if word_order == "big" else words[::-1]
        raw = (high << 16) | low
        bits = 32
    else:
        raise RegisterDecodeError(f"Unsupported NIBE datatype {data_type!r}")

    if data_type.startswith("s") and raw & (1 << (bits - 1)):
        raw -= 1 << bits
    divisor = spec.divisor
    if divisor <= 0:
        raise RegisterDecodeError(f"Invalid divisor {divisor} for {spec.key}")
    value: RawValue = raw if divisor == 1 else raw / divisor
    return raw, value


async def read_block(unit: ModbusUnit, block: RegisterBlock) -> list[int]:
    """Read one contiguous register block through the shared ModbusUnit."""
    if block.register_type == RegisterType.INPUT:
        return await unit.read_input_registers(block.start, block.count)
    return await unit.read_holding_registers(block.start, block.count)


__all__ = [
    "ModbusError",
    "RawValue",
    "RegisterBlock",
    "RegisterDecodeError",
    "RegisterReading",
    "build_read_plan",
    "decode_words",
    "read_block",
]
