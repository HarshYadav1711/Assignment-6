# Binance USDT-M Futures Trading Bot

A production-grade CLI trading bot for Binance USDT-M Futures supporting market orders, limit orders, and advanced order types including stop-limit, OCO, TWAP, and grid trading strategies.

## Features

- **Market Orders**: Immediate execution at current market price
- **Limit Orders**: Execute at specified price with configurable time-in-force
- **Stop-Limit Orders**: Trigger limit orders when stop price is reached
- **OCO Orders**: One-Cancels-the-Other orders for risk management
- **TWAP Strategy**: Time-Weighted Average Price execution over specified duration
- **Grid Trading**: Automated grid strategy with buy/sell levels

## Requirements

- Python 3.10 or higher
- Binance Futures API credentials (API key and secret)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:

**Option 1: Using .env file (Recommended)**

Create a `.env` file in the project root:
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
```env
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret
BINANCE_TESTNET=true
```

**Option 2: Set environment variables directly**

On Linux/Mac:
```bash
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"
```

On Windows PowerShell:
```powershell
$env:BINANCE_API_KEY="your_api_key"
$env:BINANCE_API_SECRET="your_api_secret"
```

**Environment Variables:**
- `BINANCE_API_KEY` - Your Binance API key (required)
- `BINANCE_API_SECRET` - Your Binance API secret (required)
- `BINANCE_TESTNET=true` - Use Binance testnet (default: false)
- `LOG_DIR=logs` - Directory for log files (default: logs)
- `FEAR_GREED_DATA_PATH=path/to/file.json` - Path to Fear & Greed Index data file (default: data/fear_greed_index.json)

## Usage

### Market Order

Execute an immediate market order:

```bash
python src/cli.py market BTCUSDT BUY 0.001
```

Options:
- `--position-side LONG|SHORT|BOTH` - Position side
- `--reduce-only` - Reduce position only

### Limit Order

Place a limit order:

```bash
python src/cli.py limit BTCUSDT BUY 0.001 50000
```

Options:
- `--time-in-force GTC|IOC|FOK|GTX` - Time in force (default: GTC)
- `--position-side LONG|SHORT|BOTH` - Position side
- `--reduce-only` - Reduce position only

### Stop-Limit Order

Place a stop-limit order:

```bash
python src/cli.py stop-limit BTCUSDT SELL 0.001 49000 49500
```

This places a stop-limit order that triggers a limit order at 49000 when the stop price of 49500 is reached.

Options:
- `--time-in-force GTC|IOC|FOK|GTX` - Time in force (default: GTC)
- `--position-side LONG|SHORT|BOTH` - Position side
- `--reduce-only` - Reduce position only

### OCO Order

Place a One-Cancels-the-Other order:

```bash
python src/cli.py oco BTCUSDT BUY 0.001 50000 51000 50500
```

This creates an OCO order with a limit price of 50000, stop price of 51000, and stop-limit price of 50500.

Note: Arguments are `symbol side quantity price stop_price stop_limit_price`

Options:
- `--position-side LONG|SHORT|BOTH` - Position side
- `--reduce-only` - Reduce position only

### TWAP Strategy

Execute a Time-Weighted Average Price order:

```bash
python src/cli.py twap BTCUSDT BUY 0.01 3600 --intervals 10
```

This executes a buy order for 0.01 BTC over 3600 seconds (1 hour) in 10 equal intervals.

Options:
- `--intervals N` - Number of intervals (default: 10)
- `--position-side LONG|SHORT|BOTH` - Position side
- `--use-sentiment` - Apply Fear & Greed Index sentiment modifiers

### Grid Trading Strategy

Initialize a grid trading strategy:

```bash
python src/cli.py grid BTCUSDT 48000 52000 10 0.001
```

This creates a grid with 10 levels between 48000 and 52000, placing buy and sell orders at each level with 0.001 quantity per grid.

Note: Arguments are `symbol lower_price upper_price grid_count quantity_per_grid`

Options:
- `--position-side LONG|SHORT|BOTH` - Position side
- `--use-sentiment` - Apply Fear & Greed Index sentiment modifiers

### Order Management

Check order status:

```bash
python src/cli.py status BTCUSDT --order-id 12345678
```

Cancel an order:

```bash
python src/cli.py cancel BTCUSDT --order-id 12345678
```

List open orders:

```bash
python src/cli.py list --symbol BTCUSDT
```

## Project Structure

```
src/
  cli.py                 # Main CLI entry point
  config.py              # Configuration management
  validators.py          # Input validation
  logger.py              # Structured logging
  binance_client.py      # Binance API client
  orders/
    market_orders.py     # Market order execution
    limit_orders.py      # Limit order execution
  advanced/
    stop_limit.py        # Stop-limit order execution
    oco.py               # OCO order execution
    twap.py              # TWAP strategy execution
    grid.py              # Grid trading strategy
  sentiment/
    fear_greed.py        # Fear & Greed Index integration
  ui/
    dashboard.py         # Optional Streamlit dashboard
```

## Logging

The bot generates structured logs with timestamps, log levels, and contextual information. Logs are written to:
- Console (INFO level and above)
- Daily log files in the `logs/` directory (DEBUG level and above)

Log format: `YYYY-MM-DD HH:MM:SS | LEVEL | logger_name | message | context`

## Error Handling

The bot includes comprehensive error handling for:
- Network connectivity issues
- API rate limits and errors
- Invalid input parameters
- Order execution failures

All errors are logged with appropriate context for debugging.

## Security Considerations

- API keys are loaded from environment variables only
- No credentials are stored in code or configuration files
- All API requests are signed using HMAC-SHA256
- Use testnet mode for development and testing

## Risk Management

- All orders support `--reduce-only` flag to prevent position expansion
- Input validation prevents invalid order parameters
- Position side can be specified to control hedging behavior
- Grid and TWAP strategies include error recovery mechanisms

## Optional Features

### Fear & Greed Index Integration

The bot supports sentiment-aware execution modifiers using the Fear & Greed Index. This feature adjusts execution parameters (not trading signals) based on market sentiment.

**Usage:**
- Enable sentiment modifiers for TWAP: `--use-sentiment` flag
- Enable sentiment modifiers for Grid: `--use-sentiment` flag

**Data Format:**
Place a JSON file at `data/fear_greed_index.json` with the following format:
```json
{"value": 45}
```
Or use environment variable `FEAR_GREED_DATA_PATH` to specify a custom path.

**Behavior:**
- TWAP: Adjusts interval count and delay based on sentiment
- Grid: Adjusts price spacing between grid levels based on sentiment

### Optional UI Dashboard

A lightweight Streamlit-based operator console is available for observability and manual order execution.

**Usage:**
```bash
streamlit run src/ui/dashboard.py
```

**Features:**
- Display current Fear & Greed Index sentiment
- Manual order execution (Market, Limit, TWAP, Grid)
- View open orders
- All actions are logged with UI context

**Note:** The UI is completely optional. The CLI remains the primary interface. The UI imports backend modules; backend never depends on UI.

## Limitations

- Grid strategy places orders immediately; does not automatically rebalance
- TWAP execution may not complete if network issues occur during intervals
- OCO orders require careful price relationship validation
- No automatic position management or risk limits
- Sentiment data must be provided externally (not fetched automatically)

## Testing

Before using with real funds, test thoroughly on Binance testnet:

```bash
export BINANCE_TESTNET=true
export BINANCE_API_KEY="testnet_api_key"
export BINANCE_API_SECRET="testnet_api_secret"
```

## Support

For Binance API documentation, refer to:
- [Binance Futures API Documentation](https://binance-docs.github.io/apidocs/futures/en/)

## License

This project is provided as-is for educational and development purposes.

