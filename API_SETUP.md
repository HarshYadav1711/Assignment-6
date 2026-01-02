# How to Set Up Binance API Keys

## Step 1: Get Your Binance API Credentials

### For Production (Real Trading)

1. **Log in to Binance**
   - Go to https://www.binance.com/
   - Log in to your account

2. **Navigate to API Management**
   - Click on your profile icon (top right)
   - Go to **API Management** or visit: https://www.binance.com/en/my/settings/api-management

3. **Create a New API Key**
   - Click **Create API** or **Create API Key**
   - Choose **System generated** (recommended for security)
   - Enter a label/name for your API key (e.g., "Trading Bot")
   - Complete the security verification (email, SMS, 2FA)

4. **Set API Restrictions (IMPORTANT)**
   - **Enable Futures Trading**: Check this box
   - **IP Access Restriction**: Recommended - Add your IP address for extra security
   - **Disable Withdrawal**: **IMPORTANT** - Keep this enabled to prevent unauthorized withdrawals
   - **Disable Spot & Margin Trading**: Enable if you only need Futures

5. **Save Your Credentials**
   - **API Key**: Copy this immediately (you'll see it once)
   - **Secret Key**: Copy this immediately (you'll see it once)
   - ⚠️ **WARNING**: You cannot view the Secret Key again after closing the window!

### For Testing (Testnet)

1. **Go to Binance Testnet**
   - Visit: https://testnet.binancefuture.com/
   - Click **Generate HMAC_SHA256 Key**

2. **Copy Your Testnet Credentials**
   - **API Key**: Copy this
   - **Secret Key**: Copy this
   - These are for testing only - no real money involved

## Step 2: Add Keys to Your .env File

1. **Open the `.env` file** in your project root directory

2. **Replace the placeholder values**:

   ```env
   BINANCE_API_KEY=your_actual_api_key_here
   BINANCE_API_SECRET=your_actual_secret_key_here
   BINANCE_TESTNET=false
   ```

   **Example:**
   ```env
   BINANCE_API_KEY=AbCdEf1234567890GhIjKlMnOpQrStUvWxYz
   BINANCE_API_SECRET=XyZaBcDeFgHiJkLmNoPqRsTuVwXyZ1234567890
   BINANCE_TESTNET=false
   ```

3. **For Testnet**, set `BINANCE_TESTNET=true`:
   ```env
   BINANCE_API_KEY=testnet_api_key_here
   BINANCE_API_SECRET=testnet_secret_key_here
   BINANCE_TESTNET=true
   ```

4. **Save the file**

## Step 3: Verify Your Setup

Test that your API keys are working:

```bash
python src/cli.py list
```

This should connect to Binance and show your open orders (or an empty list if you have none).

## Security Best Practices

### ✅ DO:
- ✅ Use **IP whitelisting** on your API key
- ✅ **Disable withdrawal** permissions on your API key
- ✅ Use **testnet** for development and testing
- ✅ Keep your `.env` file **local only** (never commit it)
- ✅ Use **separate API keys** for different bots/projects
- ✅ Regularly **rotate** your API keys
- ✅ Use **read-only** or **trading-only** permissions when possible

### ❌ DON'T:
- ❌ **Never share** your API keys with anyone
- ❌ **Never commit** `.env` file to version control
- ❌ **Never enable withdrawal** permissions unless absolutely necessary
- ❌ **Never use** production keys for testing
- ❌ **Never store** API keys in code files
- ❌ **Never post** API keys in forums, chat, or screenshots

## Troubleshooting

### "Invalid API-key, IP, or permissions for action"
- Check that your API key is correct
- Verify IP whitelisting (if enabled) includes your current IP
- Ensure Futures trading is enabled on the API key
- Make sure you're using the correct environment (testnet vs production)

### "Signature for this request is not valid"
- Check that your Secret Key is correct
- Ensure there are no extra spaces in your `.env` file
- Verify the API key and Secret Key match

### "API-key format invalid"
- Ensure there are no quotes around the values in `.env`
- Check for extra spaces or newlines
- Format should be: `BINANCE_API_KEY=actual_key_here` (no quotes)

### "This IP address is not in the whitelist"
- Add your current IP address to the API key whitelist in Binance
- Or temporarily disable IP whitelisting for testing (less secure)

## API Key Permissions Explained

When creating your API key, you'll see these permission options:

- **Enable Reading**: Allows reading account info, balances, orders
- **Enable Spot & Margin Trading**: For spot trading (not needed for Futures)
- **Enable Futures**: **REQUIRED** - Must be enabled for this bot
- **Enable Withdrawal**: **DISABLE THIS** - Prevents unauthorized fund withdrawals

## Testing Your Setup

1. **Test with testnet first:**
   ```bash
   # Set in .env
   BINANCE_TESTNET=true
   
   # Test connection
   python src/cli.py list
   ```

2. **If testnet works, switch to production:**
   ```bash
   # Set in .env
   BINANCE_TESTNET=false
   
   # Test with a small order first
   python src/cli.py market BTCUSDT BUY 0.001
   ```

## Need Help?

- Binance API Documentation: https://binance-docs.github.io/apidocs/futures/en/
- Binance Support: https://www.binance.com/en/support
- Testnet: https://testnet.binancefuture.com/

