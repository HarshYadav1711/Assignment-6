import time
from decimal import Decimal
from typing import Optional

from src.binance_client import BinanceClient
from src.logger import TradingLogger
from src.validators import (
    validate_position_side,
    validate_price,
    validate_quantity,
    validate_symbol,
)


def execute_grid_strategy(client: BinanceClient, logger: TradingLogger, args, sentiment_modifier: Optional[object] = None):
    symbol = validate_symbol(args.symbol)
    lower_price = validate_price(args.lower_price)
    upper_price = validate_price(args.upper_price)
    grid_count = args.grid_count
    quantity_per_grid = validate_quantity(args.quantity_per_grid)
    position_side = validate_position_side(getattr(args, 'position_side', None))
    
    if lower_price >= upper_price:
        raise ValueError("Lower price must be less than upper price")
    if grid_count < 2:
        raise ValueError("Grid count must be at least 2")
    
    base_price_range = upper_price - lower_price
    spacing_modifier = 1.0
    
    if sentiment_modifier:
        try:
            spacing_modifier = sentiment_modifier.get_grid_spacing_modifier()
            logger.info(
                "Sentiment modifier applied to Grid",
                context={
                    "sentiment_level": sentiment_modifier.get_sentiment_name(),
                    "index_value": sentiment_modifier.get_index_value(),
                    "spacing_modifier": spacing_modifier,
                }
            )
        except Exception as e:
            logger.warning(f"Failed to apply sentiment modifier: {e}")
    
    adjusted_price_range = base_price_range * Decimal(str(spacing_modifier))
    price_step = adjusted_price_range / Decimal(grid_count - 1)
    grid_levels = [lower_price + price_step * Decimal(i) for i in range(grid_count)]
    
    logger.info(
        "Starting grid strategy",
        context={
            "symbol": symbol,
            "lower_price": str(lower_price),
            "upper_price": str(upper_price),
            "grid_count": grid_count,
            "quantity_per_grid": str(quantity_per_grid),
            "price_step": str(price_step),
            "sentiment_modified": sentiment_modifier is not None,
            "spacing_modifier": spacing_modifier,
        }
    )
    
    current_price = client.get_current_price(symbol)
    logger.info(f"Current market price: {current_price}")
    
    placed_orders = []
    
    for i, grid_price in enumerate(grid_levels):
        try:
            buy_result = client.place_order(
                symbol=symbol,
                side="BUY",
                order_type="LIMIT",
                quantity=quantity_per_grid,
                price=grid_price,
                time_in_force="GTC",
                position_side=position_side,
            )
            
            placed_orders.append({
                "order_id": buy_result.get('orderId'),
                "side": "BUY",
                "price": str(grid_price),
                "quantity": str(quantity_per_grid),
            })
            
            logger.info(
                f"Grid buy order placed at level {i+1}",
                context={
                    "order_id": buy_result.get('orderId'),
                    "price": str(grid_price),
                }
            )
            
            sell_price = grid_price * Decimal("1.01")
            sell_result = client.place_order(
                symbol=symbol,
                side="SELL",
                order_type="LIMIT",
                quantity=quantity_per_grid,
                price=sell_price,
                time_in_force="GTC",
                position_side=position_side,
            )
            
            placed_orders.append({
                "order_id": sell_result.get('orderId'),
                "side": "SELL",
                "price": str(sell_price),
                "quantity": str(quantity_per_grid),
            })
            
            logger.info(
                f"Grid sell order placed at level {i+1}",
                context={
                    "order_id": sell_result.get('orderId'),
                    "price": str(sell_price),
                }
            )
            
            print(f"Grid level {i+1}/{grid_count}: BUY @ {grid_price}, SELL @ {sell_price}")
        
        except Exception as e:
            logger.error(f"Failed to place grid orders at level {i+1}", context={"error": str(e)})
            print(f"Warning: Failed to place orders at level {i+1}: {e}")
    
    logger.info(
        "Grid strategy initialized",
        context={
            "total_orders_placed": len(placed_orders),
            "grid_levels": grid_count,
        }
    )
    
    print(f"\nGrid strategy initialized:")
    print(f"  Total orders placed: {len(placed_orders)}")
    print(f"  Grid levels: {grid_count}")
    print(f"  Price range: {lower_price} - {upper_price}")
    print(f"  Quantity per grid: {quantity_per_grid}")

