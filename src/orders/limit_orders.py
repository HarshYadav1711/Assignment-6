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


def execute_limit_order(client: BinanceClient, logger: TradingLogger, args):
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    quantity = validate_quantity(args.quantity)
    price = validate_price(args.price)
    time_in_force = validate_time_in_force(getattr(args, 'time_in_force', None))
    position_side = validate_position_side(getattr(args, 'position_side', None))
    reduce_only = getattr(args, 'reduce_only', False)
    
    logger.info(
        "Placing limit order",
        context={
            "symbol": symbol,
            "side": side,
            "quantity": str(quantity),
            "price": str(price),
            "time_in_force": time_in_force,
            "position_side": position_side,
            "reduce_only": reduce_only,
        }
    )
    
    result = client.place_order(
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price,
        time_in_force=time_in_force,
        position_side=position_side,
        reduce_only=reduce_only,
    )
    
    logger.info("Limit order placed", context=result)
    
    print(f"Limit order placed:")
    print(f"  Order ID: {result.get('orderId')}")
    print(f"  Symbol: {result.get('symbol')}")
    print(f"  Side: {result.get('side')}")
    print(f"  Quantity: {result.get('origQty')}")
    print(f"  Price: {result.get('price')}")
    print(f"  Time in Force: {result.get('timeInForce')}")
    print(f"  Status: {result.get('status')}")

