from decimal import Decimal, DecimalException


def parse_paise(value):
    """Rupee amount ("100.00", 100, "Rs 100") -> whole paise. Refuses bools, junk, sub-paise."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("amount")
    text = value.strip() if isinstance(value, str) else str(value)
    text = text.replace("₹", "").replace("Rs", "").strip()
    try:
        paise = Decimal(text) * 100
    except (DecimalException, ValueError) as err:
        raise ValueError("amount") from err
    if not paise.is_finite() or paise != paise.to_integral_value():
        raise ValueError("amount")
    return int(paise)


def format_paise(paise):
    sign = "-" if paise < 0 else ""
    rupees, cents = divmod(abs(paise), 100)
    return f"{sign}{rupees}.{cents:02d}"
