from datetime import date

import pytest

from app.services.identifiers import gs1_number, parse_pack_scan, pack_label, test_sscc as make_sscc


def test_fr05_pack_roundtrip():
    label = pack_label("09504000059118", date(2027, 12, 31), "LOT-1", "SERIAL-2")
    assert label == "(01)09504000059118(17)271231(10)LOT-1(21)SERIAL-2"
    expected = {"gtin": "09504000059118", "expiry_date": date(2027, 12, 31), "lot": "LOT-1", "serial": "SERIAL-2"}
    assert parse_pack_scan(label) == expected
    assert parse_pack_scan("]d201095040000591181727123110LOT-1\x1d21SERIAL-2") == expected


def test_fr05_bad_digits_and_scan():
    with pytest.raises(ValueError):
        gs1_number("09504000059119", 14)
    with pytest.raises(ValueError):
        parse_pack_scan("(01)09504000059118(17)270231(10)LOT(21)S")


def test_p01_test_logistics_numbers():
    number = make_sscc(42)
    assert len(number) == 18
    assert gs1_number(number, 18) == number
    assert make_sscc(43) != number
