import re
from datetime import date

# Parentheses delimit Application Identifiers in the label presentation.
DATA = r"[0-9A-Za-z!\"%&'*+,\-./:;<=>?_]{1,20}"
HUMAN_PACK = re.compile(rf"\(01\)([0-9]{{14}})\(17\)([0-9]{{6}})\(10\)({DATA})\(21\)({DATA})")
RAW_PACK = re.compile(rf"01([0-9]{{14}})17([0-9]{{6}})10({DATA})\x1d21({DATA})")


def check_digit(stem):
    return str(-sum(int(digit) * (3 if index % 2 == 0 else 1)
                    for index, digit in enumerate(reversed(stem))) % 10)


def gs1_number(value, length):
    if not re.fullmatch(rf"[0-9]{{{length}}}", value) or value[-1] != check_digit(value[:-1]):
        raise ValueError(f"Enter a {length}-digit identifier with a valid check digit")
    return value


def gs1_text(value):
    if not re.fullmatch(DATA, value):
        raise ValueError("Enter 1–20 supported GS1 characters")
    return value


def pack_label(gtin, expiry, lot, serial):
    return f"(01){gs1_number(gtin, 14)}(17){expiry:%y%m%d}(10){gs1_text(lot)}(21){gs1_text(serial)}"


def parse_pack_scan(value):
    match = HUMAN_PACK.fullmatch(value) or RAW_PACK.fullmatch(value.removeprefix("]d2"))
    if not match:
        raise ValueError("Scan a TraceGuard GS1 DataMatrix pack label")
    gtin, expiry, lot, serial = match.groups()
    return {
        "gtin": gs1_number(gtin, 14),
        "expiry_date": date(2000 + int(expiry[:2]), int(expiry[2:4]), int(expiry[4:])),
        "lot": lot,
        "serial": serial,
    }


def test_sscc(sequence):
    stem = f"000000{sequence:011d}"
    if not 1 <= sequence < 10**11:
        raise ValueError("Test SSCC sequence out of range")
    return stem + check_digit(stem)


test_sscc.__test__ = False
