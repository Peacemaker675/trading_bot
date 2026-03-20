"""
Light validation helpers. Raises ValueError with a human-readable message
on bad input so the CLI layer can surface it cleanly.
"""

from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s:
        raise ValueError("Symbol cannot be empty.")
    if not s.isalnum():
        raise ValueError(f"Symbol '{s}' looks wrong — only letters and digits expected (e.g. BTCUSDT).")
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValueError(f"Side must be one of {VALID_SIDES}, got '{side}'.")
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValueError(f"Order type must be one of {VALID_ORDER_TYPES}, got '{order_type}'.")
    return t


def validate_quantity(qty: str) -> Decimal:
    try:
        d = Decimal(str(qty))
    except InvalidOperation:
        raise ValueError(f"Quantity '{qty}' is not a valid number.")
    if d <= 0:
        raise ValueError(f"Quantity must be positive, got {d}.")
    return d


def validate_price(price: str) -> Decimal:
    try:
        d = Decimal(str(price))
    except InvalidOperation:
        raise ValueError(f"Price '{price}' is not a valid number.")
    if d <= 0:
        raise ValueError(f"Price must be positive, got {d}.")
    return d


def validate_stop_price(stop_price: str) -> Decimal:
    return validate_price(stop_price)
