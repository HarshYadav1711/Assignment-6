#!/usr/bin/env python3
import argparse
import sys
from decimal import Decimal
from pathlib import Path

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.binance_client import BinanceClient
from src.config import Config
from src.logger import TradingLogger
from src.validators import (
    ValidationError,
    validate_interval,
    validate_percentage,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
    validate_time_in_force,
    validate_position_side,
)


def create_parser():
    parser = argparse.ArgumentParser(
        description="Binance USDT-M Futures Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    test_parser = subparsers.add_parser('test', help='Test API connection and credentials')
    
    market_parser = subparsers.add_parser('market', help='Place a market order')
    market_parser.add_argument('symbol', type=str, help='Trading symbol (e.g., BTCUSDT)')
    market_parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help='Order side')
    market_parser.add_argument('quantity', type=str, help='Order quantity')
    market_parser.add_argument('--position-side', type=str, choices=['LONG', 'SHORT', 'BOTH'], help='Position side')
    market_parser.add_argument('--reduce-only', action='store_true', help='Reduce only order')
    
    limit_parser = subparsers.add_parser('limit', help='Place a limit order')
    limit_parser.add_argument('symbol', type=str, help='Trading symbol')
    limit_parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help='Order side')
    limit_parser.add_argument('quantity', type=str, help='Order quantity')
    limit_parser.add_argument('price', type=str, help='Limit price')
    limit_parser.add_argument('--time-in-force', type=str, choices=['GTC', 'IOC', 'FOK', 'GTX'], default='GTC', help='Time in force')
    limit_parser.add_argument('--position-side', type=str, choices=['LONG', 'SHORT', 'BOTH'], help='Position side')
    limit_parser.add_argument('--reduce-only', action='store_true', help='Reduce only order')
    
    stop_limit_parser = subparsers.add_parser('stop-limit', help='Place a stop-limit order')
    stop_limit_parser.add_argument('symbol', type=str, help='Trading symbol')
    stop_limit_parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help='Order side')
    stop_limit_parser.add_argument('quantity', type=str, help='Order quantity')
    stop_limit_parser.add_argument('price', type=str, help='Limit price')
    stop_limit_parser.add_argument('stop_price', type=str, help='Stop price')
    stop_limit_parser.add_argument('--time-in-force', type=str, choices=['GTC', 'IOC', 'FOK', 'GTX'], default='GTC', help='Time in force')
    stop_limit_parser.add_argument('--position-side', type=str, choices=['LONG', 'SHORT', 'BOTH'], help='Position side')
    stop_limit_parser.add_argument('--reduce-only', action='store_true', help='Reduce only order')
    
    oco_parser = subparsers.add_parser('oco', help='Place an OCO (One-Cancels-the-Other) order')
    oco_parser.add_argument('symbol', type=str, help='Trading symbol')
    oco_parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help='Order side')
    oco_parser.add_argument('quantity', type=str, help='Order quantity')
    oco_parser.add_argument('price', type=str, help='Limit price')
    oco_parser.add_argument('stop_price', type=str, help='Stop price')
    oco_parser.add_argument('stop_limit_price', type=str, help='Stop limit price')
    oco_parser.add_argument('--position-side', type=str, choices=['LONG', 'SHORT', 'BOTH'], help='Position side')
    oco_parser.add_argument('--reduce-only', action='store_true', help='Reduce only order')
    
    twap_parser = subparsers.add_parser('twap', help='Execute a TWAP (Time-Weighted Average Price) order')
    twap_parser.add_argument('symbol', type=str, help='Trading symbol')
    twap_parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help='Order side')
    twap_parser.add_argument('quantity', type=str, help='Total order quantity')
    twap_parser.add_argument('duration', type=int, help='Duration in seconds')
    twap_parser.add_argument('--intervals', type=int, default=10, help='Number of intervals (default: 10)')
    twap_parser.add_argument('--position-side', type=str, choices=['LONG', 'SHORT', 'BOTH'], help='Position side')
    twap_parser.add_argument('--use-sentiment', action='store_true', help='Apply Fear & Greed Index sentiment modifiers')
    
    grid_parser = subparsers.add_parser('grid', help='Execute a grid trading strategy')
    grid_parser.add_argument('symbol', type=str, help='Trading symbol')
    grid_parser.add_argument('lower_price', type=str, help='Lower grid price')
    grid_parser.add_argument('upper_price', type=str, help='Upper grid price')
    grid_parser.add_argument('grid_count', type=int, help='Number of grid levels')
    grid_parser.add_argument('quantity_per_grid', type=str, help='Quantity per grid level')
    grid_parser.add_argument('--position-side', type=str, choices=['LONG', 'SHORT', 'BOTH'], help='Position side')
    grid_parser.add_argument('--use-sentiment', action='store_true', help='Apply Fear & Greed Index sentiment modifiers')
    
    cancel_parser = subparsers.add_parser('cancel', help='Cancel an order')
    cancel_parser.add_argument('symbol', type=str, help='Trading symbol')
    cancel_parser.add_argument('--order-id', type=int, dest='order_id', help='Order ID')
    cancel_parser.add_argument('--client-order-id', type=str, dest='client_order_id', help='Client order ID')
    
    status_parser = subparsers.add_parser('status', help='Check order status')
    status_parser.add_argument('symbol', type=str, help='Trading symbol')
    status_parser.add_argument('--order-id', type=int, dest='order_id', help='Order ID')
    status_parser.add_argument('--client-order-id', type=str, dest='client_order_id', help='Client order ID')
    
    list_parser = subparsers.add_parser('list', help='List open orders')
    list_parser.add_argument('--symbol', type=str, help='Filter by symbol')
    
    return parser


def main():
    try:
        config = Config()
        logger = TradingLogger("trading_bot", config.log_dir)
        client = BinanceClient(config, logger)
    except Exception as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == 'test':
            logger.info("Testing API connection")
            try:
                exchange_info = client.get_exchange_info()
                logger.info("API connection successful", context={"symbols_count": len(exchange_info.get('symbols', []))})
                print("[OK] API connection successful")
                print(f"  Exchange has {len(exchange_info.get('symbols', []))} trading pairs")
                
                try:
                    current_price = client.get_current_price("BTCUSDT")
                    print(f"  Current BTCUSDT price: {current_price}")
                except Exception as e:
                    print(f"  Warning: Could not fetch price: {e}")
                
                try:
                    orders = client.get_open_orders()
                    print(f"  Open orders: {len(orders)}")
                    print("  [OK] Trading permissions verified")
                except Exception as e:
                    logger.warning(f"Could not fetch open orders: {e}")
                    print(f"  [WARNING] Could not verify trading permissions")
                    print(f"  Error: {e}")
                    print("  This might indicate missing Futures trading permission on your API key")
                
            except Exception as e:
                logger.error(f"API connection test failed: {e}")
                print("[ERROR] API connection failed")
                print(f"  Error: {e}")
                sys.exit(1)
        
        elif args.command == 'market':
            from src.orders.market_orders import execute_market_order
            execute_market_order(client, logger, args)
        
        elif args.command == 'limit':
            from src.orders.limit_orders import execute_limit_order
            execute_limit_order(client, logger, args)
        
        elif args.command == 'stop-limit':
            from src.advanced.stop_limit import execute_stop_limit_order
            execute_stop_limit_order(client, logger, args)
        
        elif args.command == 'oco':
            from src.advanced.oco import execute_oco_order
            execute_oco_order(client, logger, args)
        
        elif args.command == 'twap':
            from src.advanced.twap import execute_twap_order
            sentiment_modifier = None
            if getattr(args, 'use_sentiment', False):
                try:
                    from src.sentiment.fear_greed import FearGreedIndex
                    sentiment_modifier = FearGreedIndex()
                    logger.info(
                        "Sentiment awareness enabled",
                        context={
                            "sentiment_level": sentiment_modifier.get_sentiment_name(),
                            "index_value": sentiment_modifier.get_index_value(),
                        }
                    )
                except Exception as e:
                    logger.warning(f"Failed to load sentiment data: {e}")
            execute_twap_order(client, logger, args, sentiment_modifier)
        
        elif args.command == 'grid':
            from src.advanced.grid import execute_grid_strategy
            sentiment_modifier = None
            if getattr(args, 'use_sentiment', False):
                try:
                    from src.sentiment.fear_greed import FearGreedIndex
                    sentiment_modifier = FearGreedIndex()
                    logger.info(
                        "Sentiment awareness enabled",
                        context={
                            "sentiment_level": sentiment_modifier.get_sentiment_name(),
                            "index_value": sentiment_modifier.get_index_value(),
                        }
                    )
                except Exception as e:
                    logger.warning(f"Failed to load sentiment data: {e}")
            execute_grid_strategy(client, logger, args, sentiment_modifier)
        
        elif args.command == 'cancel':
            if not args.order_id and not args.client_order_id:
                print("Error: Either --order-id or --client-order-id must be provided", file=sys.stderr)
                sys.exit(1)
            
            result = client.cancel_order(
                symbol=validate_symbol(args.symbol),
                order_id=args.order_id,
                orig_client_order_id=args.client_order_id
            )
            logger.info("Order cancelled", context=result)
            print(f"Order cancelled: {result.get('orderId')}")
        
        elif args.command == 'status':
            if not args.order_id and not args.client_order_id:
                print("Error: Either --order-id or --client-order-id must be provided", file=sys.stderr)
                sys.exit(1)
            
            result = client.get_order_status(
                symbol=validate_symbol(args.symbol),
                order_id=args.order_id,
                orig_client_order_id=args.client_order_id
            )
            logger.info("Order status retrieved", context=result)
            print(f"Order Status: {result.get('status')}")
            print(f"Symbol: {result.get('symbol')}")
            print(f"Side: {result.get('side')}")
            print(f"Type: {result.get('type')}")
            print(f"Quantity: {result.get('origQty')}")
            print(f"Price: {result.get('price', 'N/A')}")
        
        elif args.command == 'list':
            orders = client.get_open_orders(symbol=validate_symbol(args.symbol) if args.symbol else None)
            logger.info(f"Retrieved {len(orders)} open orders")
            if orders:
                for order in orders:
                    print(f"Order ID: {order.get('orderId')} | "
                          f"Symbol: {order.get('symbol')} | "
                          f"Side: {order.get('side')} | "
                          f"Type: {order.get('type')} | "
                          f"Quantity: {order.get('origQty')} | "
                          f"Status: {order.get('status')}")
            else:
                print("No open orders")
    
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        print(f"Validation error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"Execution error: {e}", context={"command": args.command})
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

