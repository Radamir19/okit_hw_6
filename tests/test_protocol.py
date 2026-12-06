"""Reference bytes were emitted by java.io.ObjectOutputStream on OpenJDK 21."""

import base64

import javaobj
import pytest

from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse as Response


@pytest.mark.parametrize(
    ("kind", "value", "payload"),
    [
        (
            "Long",
            42,
            "rO0ABXNyAA5qYXZhLmxhbmcuTG9uZzuL5JDMjyPfAgABSgAFdmFsdWV4cgAQamF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHAAAAAAAAAAKg==",
        ),
        (
            "Double",
            12.5,
            "rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhyABBqYXZhLmxhbmcuTnVtYmVyhqyVHQuU4IsCAAB4cEApAAAAAAAA",
        ),
        (
            "Boolean",
            True,
            "rO0ABXNyABFqYXZhLmxhbmcuQm9vbGVhbs0gcoDVnPruAgABWgAFdmFsdWV4cAE=",
        ),
        (
            "Integer",
            42,
            "rO0ABXNyABFqYXZhLmxhbmcuSW50ZWdlchLioKT3gYc4AgABSQAFdmFsdWV4cgAQamF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHAAAAAq",
        ),
        (
            "Float",
            12.5,
            "rO0ABXNyAA9qYXZhLmxhbmcuRmxvYXTa7cmi2zzw7AIAAUYABXZhbHVleHIAEGphdmEubGFuZy5OdW1iZXKGrJUdC5TgiwIAAHhwQUgAAA==",
        ),
        (
            "Short",
            42,
            "rO0ABXNyAA9qYXZhLmxhbmcuU2hvcnRoTTcTNGDaUgIAAVMABXZhbHVleHIAEGphdmEubGFuZy5OdW1iZXKGrJUdC5TgiwIAAHhwACo=",
        ),
        (
            "Byte",
            42,
            "rO0ABXNyAA5qYXZhLmxhbmcuQnl0ZZxOYITuUPUcAgABQgAFdmFsdWV4cgAQamF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHAq",
        ),
        (
            "Character",
            "A",
            "rO0ABXNyABNqYXZhLmxhbmcuQ2hhcmFjdGVyNItH2WsaJngCAAFDAAV2YWx1ZXhwAEE=",
        ),
    ],
)
def test_java_scalar_interoperability(kind, value, payload):
    wire = f"0|2|{payload}"
    response = Response.from_string(wire)
    assert response.code == Response.SUCCEED
    assert type(response.body) is type(value)
    assert response.body == value
    if kind in {"Long", "Double", "Boolean"}:
        assert Response(0, value).to_result_string() == wire
        encoded = Response(0, value).to_result_string().split("|", 2)[2]
        assert javaobj.loads(base64.b64decode(encoded)).value == value


def test_nested_response_and_text_containing_delimiters():
    result = Response(Response.INCORRECT_RESPONSE, Response(7, "a|b"))
    wire = result.to_result_string()
    assert wire == "4|3|7|1|a|b"
    parsed = Response.from_string(wire)
    assert parsed.to_result_string() == wire
    assert (
        str(parsed)
        == f"{Response.code_to_error_message(4)}[{Response.code_to_error_message(7)}[a|b]]"
    )
    assert OperationException(parsed).to_result_string() == wire


@pytest.mark.parametrize(
    "wire", ["", "-1", "x|1|body", "0|2|%%%%", "0|2|AA==", "0|7|?", "0|1"]
)
def test_malformed_response(wire):
    assert Response.from_string(wire).code == Response.UNDEFINED_ERROR
