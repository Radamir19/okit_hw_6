"""Fixed-width Java ObjectOutputStream values used by the account protocol."""

import base64
import struct
from dataclasses import dataclass


def _descriptor(name: str, uid: int) -> bytes:
    class_name = f"java.lang.{name}".encode("ascii")
    # TC_CLASSDESC, modified UTF-8 ASCII name, serialVersionUID, SC_SERIALIZABLE.
    return (
        b"\x72"
        + struct.pack(">H", len(class_name))
        + class_name
        + struct.pack(">qB", uid, 2)
    )


_NUMBER = _descriptor("Number", -8742448824652078965) + b"\x00\x00\x78\x70"


@dataclass(frozen=True)
class _Box:
    prefix: bytes
    field: struct.Struct

    def matches(self, wire: bytes) -> bool:
        return len(wire) == len(self.prefix) + self.field.size and wire.startswith(
            self.prefix
        )


def _box(name: str, uid: int, code: str, fmt: str, parent: bytes = _NUMBER) -> _Box:
    # Stream header, TC_OBJECT, class with a single primitive field named "value".
    prefix = b"\xac\xed\x00\x05\x73" + _descriptor(name, uid)
    field = b"\x00\x01" + code.encode("ascii") + b"\x00\x05value\x78"
    return _Box(prefix + field + parent, struct.Struct(">" + fmt))


_LONG = _box("Long", 4290774380558885855, "J", "q")
_DOUBLE = _box("Double", -9172774392245257468, "D", "d")
_BOOLEAN = _box("Boolean", -3665804199014368530, "Z", "?", b"\x70")
_CHAR = _box("Character", 3786198910865385080, "C", "H", b"\x70")
_BOXES = (
    _LONG,
    _DOUBLE,
    _BOOLEAN,
    _CHAR,
    _box("Integer", 1360826667806852920, "I", "i"),
    _box("Float", -2671257302660747028, "F", "f"),
    _box("Short", 7515723908773894738, "S", "h"),
    _box("Byte", -7183698231559129828, "B", "b"),
)


def encode_scalar(value: object) -> str:
    if isinstance(value, bool):
        box = _BOOLEAN
    elif isinstance(value, int):
        box = _LONG
    elif isinstance(value, float):
        box = _DOUBLE
    else:
        raise TypeError("Expected a Java-compatible boolean or number")
    wire = box.prefix + box.field.pack(value)
    return base64.b64encode(wire).decode("ascii")


def decode_scalar(payload: str) -> int | float | bool | str:
    # Every supported boxed primitive fits within 128 Base64 characters.
    if len(payload) > 128:
        raise ValueError("Oversized Java scalar")
    wire = base64.b64decode(payload, validate=True)
    for box in _BOXES:
        if box.matches(wire):
            (value,) = box.field.unpack_from(wire, len(box.prefix))
            return chr(value) if box is _CHAR else value
    raise ValueError("Invalid Java scalar")
