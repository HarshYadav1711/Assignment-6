import re
from decimal import Decimal, InvalidOperation
from typing import Optional


class ValidationError(Exception):
    pass


def validate_symbol(symbol: str) -> str:
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol must be a non-empty string")
    
    symbol = symbol.upper().strip()
    if not re.match(r'^[A-Z0-9]+$', symbol):
        raise ValidationError(f"Invalid symbol format: {symbol}")
    
    if not symbol.endswith("USDT"):
        raise ValidationError(f"Symbol must be a USDT pair: {symbol}")
    
    return symbol


def validate_quantity(quantity: str) -> Decimal:
    try:
        qty = Decimal(str(quantity))
        if qty <= 0:
            raise ValidationError("Quantity must be greater than zero")
        return qty
    except (InvalidOperation, ValueError) as e:
        raise ValidationError(f"Invalid quantity format: {quantity}") from e


def validate_price(price: str) -> Decimal:
    try:
        p = Decimal(str(price))
        if p <= 0:
            raise ValidationError("Price must be greater than zero")
        return p
    except (InvalidOperation, ValueError) as e:
        raise ValidationError(f"Invalid price format: {price}") from e


def validate_side(side: str) -> str:
    side = side.upper().strip()
    if side not in ("BUY", "SELL"):
        raise ValidationError(f"Side must be BUY or SELL, got: {side}")
    return side


def validate_time_in_force(tif: Optional[str]) -> str:
    if not tif:
        return "GTC"
    
    tif = tif.upper().strip()
    valid_tif = ("GTC", "IOC", "FOK", "GTX")
    if tif not in valid_tif:
        raise ValidationError(f"Time in force must be one of {valid_tif}, got: {tif}")
    return tif


def validate_position_side(position_side: Optional[str]) -> Optional[str]:
    if not position_side:
        return None
    
    position_side = position_side.upper().strip()
    if position_side not in ("LONG", "SHORT", "BOTH"):
        raise ValidationError(
            f"Position side must be LONG, SHORT, or BOTH, got: {position_side}"
        )
    return position_side


def validate_interval(interval: str) -> str:
    valid_intervals = (
        "1m", "3m", "5m", "15m", "30m", "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d", "1w", "1M"
    )
    if interval not in valid_intervals:
        raise ValidationError(f"Invalid interval: {interval}")
    return interval


def validate_percentage(value: str, name: str = "percentage") -> Decimal:
    try:
        pct = Decimal(str(value))
        if pct < 0 or pct > 100:
            raise ValidationError(f"{name} must be between 0 and 100, got: {value}")
        return pct
    except (InvalidOperation, ValueError) as e:
        raise ValidationError(f"Invalid {name} format: {value}") from e

