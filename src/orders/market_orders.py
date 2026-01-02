from src.binance_client import BinanceClient
from src.logger import TradingLogger
from src.validators import (
    validate_position_side,
    validate_quantity,
    validate_side,
    validate_symbol,
)


def execute_market_order(client: BinanceClient, logger: TradingLogger, args):
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    quantity = validate_quantity(args.quantity)
    position_side = validate_position_side(getattr(args, 'position_side', None))
    reduce_only = getattr(args, 'reduce_only', False)
    
    logger.info(
        "Placing market order",
        context={
            "symbol": symbol,
            "side": side,
            "quantity": str(quantity),
            "position_side": position_side,
            "reduce_only": reduce_only,
        }
    )
    
    result = client.place_order(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity,
        position_side=position_side,
        reduce_only=reduce_only,
    )
    
    logger.info("Market order placed", context=result)
    
    print(f"Market order executed:")
    print(f"  Order ID: {result.get('orderId')}")
    print(f"  Symbol: {result.get('symbol')}")
    print(f"  Side: {result.get('side')}")
    print(f"  Executed Quantity: {result.get('executedQty')}")
    print(f"  Average Price: {result.get('avgPrice', 'N/A')}")
    print(f"  Status: {result.get('status')}")

