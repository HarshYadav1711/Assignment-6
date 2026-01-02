# Quick Start Guide

## Prerequisites

- Python 3.10 or higher
- Binance Futures API credentials (API key and secret)
- Internet connection

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `requests` - For Binance API communication
- `streamlit` - For optional UI dashboard (if you want to use it)

## Step 2: Get Your Binance API Keys

### Quick Setup Guide

1. **For Testing (Recommended First)**: Get testnet API keys from https://testnet.binancefuture.com/
2. **For Production**: Get API keys from https://www.binance.com/en/my/settings/api-management

**Important Security Settings:**
- ✅ Enable **Futures Trading**
- ✅ Enable **IP Access Restriction** (recommended)
- ❌ **Disable Withdrawal** (keep this enabled for security)

📖 **Detailed API setup instructions**: See `API_SETUP.md` for complete step-by-step guide.

## Step 3: Set Up Environment Variables

### Option 1: Using .env File (Recommended)

1. Copy the example file:
```bash
cp .env.example .env
```

Or on Windows PowerShell:
```powershell
Copy-Item .env.example .env
```

2. Edit `.env` file and add your credentials:
```env
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
BINANCE_TESTNET=true
```

The `.env` file will be automatically loaded when you run the bot.

**Important**: Never commit the `.env` file to version control! It's already in `.gitignore`.

### Option 2: Set Environment Variables Directly

#### On Linux/Mac (bash/zsh):

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

#### On Windows (PowerShell):

```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

#### On Windows (Command Prompt):

```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_api_secret_here
```

### Optional: Use Testnet (Recommended for Testing)

In `.env` file:
```env
BINANCE_TESTNET=true
```

Or set directly:
```bash
export BINANCE_TESTNET=true
```

Or in PowerShell:
```powershell
$env:BINANCE_TESTNET="true"
```

## Step 4: Run the CLI

### Basic Usage

```bash
python src/cli.py --help
```

### Example Commands

#### Market Order
```bash
python src/cli.py market BTCUSDT BUY 0.001
```

#### Limit Order
```bash
python src/cli.py limit BTCUSDT BUY 0.001 50000
```

#### TWAP Strategy
```bash
python src/cli.py twap BTCUSDT BUY 0.01 3600 --intervals 10
```

#### TWAP with Sentiment Modifiers
```bash
python src/cli.py twap BTCUSDT BUY 0.01 3600 --intervals 10 --use-sentiment
```

#### Grid Strategy
```bash
python src/cli.py grid BTCUSDT 48000 52000 10 0.001
```

Note: Grid command arguments use underscores: `lower_price upper_price grid_count quantity_per_grid`

#### Check Order Status
```bash
python src/cli.py status BTCUSDT --order-id 12345678
```

#### List Open Orders
```bash
python src/cli.py list --symbol BTCUSDT
```

## Step 5: (Optional) Run the UI Dashboard

```bash
streamlit run src/ui/dashboard.py
```

This will open a web interface in your browser (usually at http://localhost:8501)

## Step 6: (Optional) Set Up Fear & Greed Index Data

If you want to use sentiment modifiers:

1. Create the data file:
```bash
mkdir -p data
```

2. Create `data/fear_greed_index.json`:
```json
{
  "value": 45
}
```

The value should be between 0-100:
- 0-24: Extreme Fear
- 25-44: Fear
- 45-55: Neutral
- 56-75: Greed
- 76-100: Extreme Greed

## Troubleshooting

### Test Your API Connection

First, test your API setup:
```bash
python src/cli.py test
```

This will verify:
- API key and secret are correct
- Connection to Binance works
- Trading permissions are enabled

### Common Issues

#### "Invalid API-key, IP, or permissions for action (Error -2015)"

This means your API key works, but trading is blocked. Common causes:

1. **IP Whitelist Restriction** (Most Common)
   - Your API key has IP whitelisting enabled
   - Add your current IP to the whitelist in Binance API settings
   - Or temporarily disable IP whitelisting for testing

2. **Futures Trading Not Enabled**
   - Go to Binance API settings
   - Enable "Futures Trading" permission on your API key

3. **Testnet/Production Mismatch**
   - Using testnet keys with `BINANCE_TESTNET=false` (or vice versa)
   - Make sure your `.env` matches your API key type

**See `TROUBLESHOOTING.md` for detailed solutions.**

### "Configuration error: BINANCE_API_KEY and BINANCE_API_SECRET environment variables must be set"

Make sure you've set the environment variables correctly for your shell/terminal, or that your `.env` file exists and has the correct values.

### "ModuleNotFoundError: No module named 'src'"

Make sure you're running the command from the project root directory (where `src/` folder is located).

### UI Dashboard shows "Configuration error"

Make sure environment variables are set in the same terminal session where you run Streamlit.

## Testing on Testnet

**IMPORTANT**: Always test on Binance testnet before using real funds!

1. Get testnet API credentials from: https://testnet.binancefuture.com/
2. Set `BINANCE_TESTNET=true`
3. Use your testnet API key and secret
4. Test all commands with small quantities

## Project Structure

```
.
├── src/
│   ├── cli.py              # Main CLI entry point
│   ├── config.py           # Configuration
│   ├── logger.py           # Logging
│   ├── binance_client.py   # API client
│   ├── orders/             # Market & Limit orders
│   ├── advanced/           # TWAP, Grid, OCO, Stop-Limit
│   ├── sentiment/          # Fear & Greed Index
│   └── ui/                 # Optional Streamlit dashboard
├── data/                   # Fear & Greed data (optional)
├── logs/                   # Log files (auto-created)
├── requirements.txt
└── README.md
```

## Getting Help

Run any command with `--help` to see available options:
```bash
python src/cli.py twap --help
```

