import time
from decimal import Decimal
from typing import Optional

from src.binance_client import BinanceClient
from src.logger import TradingLogger
from src.validators import (
    validate_position_side,
    validate_quantity,
    validate_side,
    validate_symbol,
)


def execute_twap_order(client: BinanceClient, logger: TradingLogger, args, sentiment_modifier: Optional[object] = None):
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    total_quantity = validate_quantity(args.quantity)
    duration = args.duration
    base_intervals = getattr(args, 'intervals', 10)
    position_side = validate_position_side(getattr(args, 'position_side', None))
    
    if duration <= 0:
        raise ValueError("Duration must be greater than zero")
    if base_intervals <= 0:
        raise ValueError("Number of intervals must be greater than zero")
    
    intervals = base_intervals
    delay_multiplier = 1.0
    
    if sentiment_modifier:
        try:
            adjusted_intervals, delay_mult = sentiment_modifier.get_twap_modifiers()
            intervals = max(5, min(int(adjusted_intervals), duration))
            delay_multiplier = delay_mult
            logger.info(
                "Sentiment modifier applied to TWAP",
                context={
                    "sentiment_level": sentiment_modifier.get_sentiment_name(),
                    "index_value": sentiment_modifier.get_index_value(),
                    "original_intervals": base_intervals,
                    "adjusted_intervals": intervals,
                    "delay_multiplier": delay_multiplier,
                }
            )
        except Exception as e:
            logger.warning(f"Failed to apply sentiment modifier: {e}")
    
    if intervals > duration:
        intervals = duration
    
    quantity_per_interval = total_quantity / Decimal(intervals)
    interval_duration = (duration / intervals) * delay_multiplier
    
    logger.info(
        "Starting TWAP execution",
        context={
            "symbol": symbol,
            "side": side,
            "total_quantity": str(total_quantity),
            "duration": duration,
            "intervals": intervals,
            "quantity_per_interval": str(quantity_per_interval),
            "interval_duration": interval_duration,
            "sentiment_modified": sentiment_modifier is not None,
        }
    )
    
    executed_quantity = Decimal(0)
    start_time = time.time()
    
    for i in range(intervals):
        if time.time() - start_time >= duration:
            logger.warning("TWAP duration exceeded, stopping execution")
            break
        
        try:
            current_price = client.get_current_price(symbol)
            logger.debug(
                f"TWAP interval {i+1}/{intervals}",
                context={
                    "current_price": str(current_price),
                    "quantity": str(quantity_per_interval),
                }
            )
            
            result = client.place_order(
                symbol=symbol,
                side=side,
                order_type="MARKET",
                quantity=quantity_per_interval,
                position_side=position_side,
            )
            
            executed_qty = Decimal(result.get('executedQty', 0))
            executed_quantity += executed_qty
            
            logger.info(
                f"TWAP interval {i+1}/{intervals} executed",
                context={
                    "order_id": result.get('orderId'),
                    "executed_quantity": str(executed_qty),
                    "total_executed": str(executed_quantity),
                }
            )
            
            print(f"Interval {i+1}/{intervals}: Executed {executed_qty} @ {result.get('avgPrice', 'N/A')}")
        
        except Exception as e:
            logger.error(f"TWAP interval {i+1} failed", context={"error": str(e)})
            print(f"Warning: Interval {i+1} failed: {e}")
        
        if i < intervals - 1:
            time.sleep(interval_duration)
    
    elapsed_time = time.time() - start_time
    logger.info(
        "TWAP execution completed",
        context={
            "total_executed": str(executed_quantity),
            "target_quantity": str(total_quantity),
            "elapsed_time": elapsed_time,
        }
    )
    
    print(f"\nTWAP execution summary:")
    print(f"  Total executed: {executed_quantity} / {total_quantity}")
    print(f"  Completion: {(executed_quantity / total_quantity * 100):.2f}%")
    print(f"  Elapsed time: {elapsed_time:.2f}s")

