from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.services.custody_rules import RuleViolation, check_dispatch, check_receipt, kenya_date


def test_fr06_matching_receipt_and_kenya_date():
    first = uuid4()
    second = uuid4()
    check_receipt(2, {first, second}, 2, {first, second})
    with pytest.raises(RuleViolation, match="pack quantity") as failure:
        check_receipt(1, {first}, 2, {first, second})
    assert failure.value.code == "RECEIPT_QUANTITY_MISMATCH"
    with pytest.raises(RuleViolation, match="serials") as failure:
        check_receipt(2, {first, uuid4()}, 2, {first, second})
    assert failure.value.code == "RECEIPT_SERIAL_MISMATCH"
    assert kenya_date(datetime(2027, 12, 31, 22, tzinfo=timezone.utc)).isoformat() == "2028-01-01"


def test_fr11_overdispatch_and_serial_eligibility():
    existing = uuid4()
    check_dispatch(1, {existing}, 1, {existing})
    with pytest.raises(RuleViolation) as failure:
        check_dispatch(2, set(), 1, set())
    assert failure.value.code == "INSUFFICIENT_PACKS"
    with pytest.raises(RuleViolation) as failure:
        check_dispatch(1, {uuid4()}, 1, {existing})
    assert failure.value.code == "SERIAL_UNAVAILABLE"
