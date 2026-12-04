from decimal import Decimal, ROUND_HALF_UP

# All money in FinMate is kept to 2 decimal places (rupees and paise).
TWO_PLACES = Decimal("0.01")
ZERO = Decimal("0.00")


def to_money(value):
    """
    Convert text or a number into an exact Decimal amount, rounded to paise.

    - Commas and the rupee sign are ignored:  "₹11,800.00" -> Decimal("11800.00")
    - A missing, blank or unreadable value gives None ("not found").
    - Rounding is "half up": 0.005 becomes 0.01.
    """

    if value is None:
        return None

    if isinstance(value, Decimal):
        amount = value
    else:
        # str() first, so 0.1 becomes "0.1" and not 0.1000000000000000055...
        text = str(value).replace(",", "").replace("₹", "").strip()
        if text == "":
            return None
        try:
            amount = Decimal(text)
        except ArithmeticError:
            return None

    if not amount.is_finite():
        return None

    return amount.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def money_or_zero(value):
    """Like to_money, but a missing or unreadable value counts as 0.00."""
    amount = to_money(value)
    return amount if amount is not None else ZERO