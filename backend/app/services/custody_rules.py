from zoneinfo import ZoneInfo

KENYA = ZoneInfo("Africa/Nairobi")


class RuleViolation(ValueError):
    def __init__(self, code, message, **evidence):
        super().__init__(message)
        self.code = code
        self.evidence = evidence


def kenya_date(timestamp):
    return timestamp.astimezone(KENYA).date()


def check_dispatch(quantity, serials, available, eligible):
    if quantity > available:
        raise RuleViolation("INSUFFICIENT_PACKS", "Dispatch exceeds available packs",
                            requested=quantity, available=available)
    if not serials <= eligible:
        raise RuleViolation("SERIAL_UNAVAILABLE", "One or more pack serials are unavailable at the source",
                            unavailable=len(serials - eligible))


def check_receipt(quantity, serials, expected_quantity, expected_serials):
    if quantity != expected_quantity:
        raise RuleViolation("RECEIPT_QUANTITY_MISMATCH", "Receipt pack quantity must match the dispatch",
                            received=quantity, dispatched=expected_quantity)
    if serials != expected_serials:
        raise RuleViolation("RECEIPT_SERIAL_MISMATCH", "Receipt serials must match the dispatch",
                            missing=len(expected_serials - serials), unexpected=len(serials - expected_serials))
