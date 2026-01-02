from decimal import Decimal

from src.binance_client import BinanceClient
from src.logger import TradingLogger
from src.validators import (
    validate_position_side,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


def execute_oco_order(client: BinanceClient, logger: TradingLogger, args):
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    quantity = validate_quantity(args.quantity)
    price = validate_price(args.price)
    stop_price = validate_price(args.stop_price)
    stop_limit_price = validate_price(args.stop_limit_price)
    position_side = validate_position_side(getattr(args, 'position_side', None))
    reduce_only = getattr(args, 'reduce_only', False)
    
    if side == "BUY":
        if stop_price >= price:
            raise ValueError("For BUY OCO, stop price must be less than limit price")
        if stop_limit_price >= stop_price:
            raise ValueError("For BUY OCO, stop limit price must be less than stop price")
    else:
        if stop_price <= price:
            raise ValueError("For SELL OCO, stop price must be greater than limit price")
        if stop_limit_price <= stop_price:
            raise ValueError("For SELL OCO, stop limit price must be greater than stop price")
    
    logger.info(
        "Placing OCO order",
        context={
            "symbol": symbol,
            "side": side,
            "quantity": str(quantity),
            "price": str(price),
            "stop_price": str(stop_price),
            "stop_limit_price": str(stop_limit_price),
            "position_side": position_side,
            "reduce_only": reduce_only,
        }
    )
    
    params = {
        'symbol': symbol,
        'side': side,
        'quantity': str(quantity),
        'price': str(price),
        'stopPrice': str(stop_price),
        'stopLimitPrice': str(stop_limit_price),
        'stopLimitTimeInForce': 'GTC',
    }
    
    if position_side:
        params['positionSide'] = position_side
    
    if reduce_only:
        params['reduceOnly'] = 'true'
    
    result = client._request('POST', '/fapi/v1/order/oco', params=params)
    
    logger.info("OCO order placed", context=result)
    
    print(f"OCO order placed:")
    print(f"  Order List ID: {result.get('orderListId')}")
    print(f"  Symbol: {result.get('symbol')}")
    print(f"  Side: {result.get('side')}")
    print(f"  Quantity: {result.get('quantity')}")
    print(f"  Limit Price: {price}")
    print(f"  Stop Price: {stop_price}")
    print(f"  Stop Limit Price: {stop_limit_price}")
    print(f"  Status: {result.get('listStatusType')}")

