"""Dummy payment helpers for the College Canteen application.

This module intentionally does NOT connect to a real payment provider.
It creates local dummy payment/order IDs so students can demonstrate the
checkout flow without real money, API keys, or external services.
"""

import uuid


def is_configured():
    """Always true because this is a local demo payment gateway."""
    return True


def create_gateway_order(amount_rupees, receipt):
    """Create a local dummy payment order."""
    amount_paise = int(round(float(amount_rupees) * 100))
    if amount_paise <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    return {
        "id": f"ORDER_{uuid.uuid4().hex[:10].upper()}",
        "amount": amount_paise,
        "currency": "INR",
        "receipt": receipt,
    }


def verify_payment(payment_id, order_id, signature):
    """Validate a local dummy payment response."""
    if not payment_id.startswith("DUMMY_PAY_"):
        raise ValueError("Invalid dummy payment ID.")
    if not order_id.startswith("ORDER_"):
        raise ValueError("Invalid dummy order ID.")
    if signature != "DUMMY_SIGNATURE":
        raise ValueError("Invalid dummy payment signature.")
    return True
