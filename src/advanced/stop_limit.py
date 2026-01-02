from src.binance_client import BinanceClient
from src.logger import TradingLogger
from src.validators import (
    validate_position_side,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
    validate_time_in_force,
)


def execute_stop_limit_order(client: BinanceClient, logger: TradingLogger, args):
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    quantity = validate_quantity(args.quantity)
    price = validate_price(args.price)
    stop_price = validate_price(args.stop_price)
    time_in_force = validate_time_in_force(getattr(args, 'time_in_force', None))
    position_side = validate_position_side(getattr(args, 'position_side', None))
    reduce_only = getattr(args, 'reduce_only', False)
    
    if side == "BUY" and stop_price <= price:
        raise ValueError("For BUY stop-limit orders, stop price must be greater than limit price")
    if side == "SELL" and stop_price >= price:
        raise ValueError("For SELL stop-limit orders, stop price must be less than limit price")
    
    logger.info(
        "Placing stop-limit order",
        context={
            "symbol": symbol,
            "side": side,
            "quantity": str(quantity),
            "price": str(price),
            "stop_price": str(stop_price),
            "time_in_force": time_in_force,
            "position_side": position_side,
            "reduce_only": reduce_only,
        }
    )
    
    result = client.place_order(
        symbol=symbol,
        side=side,
        order_type="STOP",
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        time_in_force=time_in_force,
        position_side=position_side,
        reduce_only=reduce_only,
    )
    
    logger.info("Stop-limit order placed", context=result)
    
    print(f"Stop-limit order placed:")
    print(f"  Order ID: {result.get('orderId')}")
    print(f"  Symbol: {result.get('symbol')}")
    print(f"  Side: {result.get('side')}")
    print(f"  Quantity: {result.get('origQty')}")
    print(f"  Limit Price: {result.get('price')}")
    print(f"  Stop Price: {result.get('stopPrice')}")
    print(f"  Status: {result.get('status')}")

