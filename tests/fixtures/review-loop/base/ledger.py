"""Ledger limits for invoice lines."""

MAX_QUANTITY = 10_000


def check_line(quantity, unit_pence):
    """Reject a line the ledger cannot hold."""
    if not 1 <= quantity <= MAX_QUANTITY:
        raise ValueError(f"Quantity must be 1-{MAX_QUANTITY}, got {quantity}")
    if unit_pence < 0:
        raise ValueError(f"Unit price cannot be negative, got {unit_pence}")
