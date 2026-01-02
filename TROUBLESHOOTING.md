# Troubleshooting Guide

## Error: Invalid API-key, IP, or permissions for action (Error -2015)

This error means your API credentials can connect, but trading operations are blocked.

### Quick Diagnosis

Run the test command:
```bash
python src/cli.py test
```

**If you see:**
- `[OK] API connection successful` - Your API key and secret are correct
- `[WARNING] Could not verify trading permissions` - Trading is blocked

### Common Causes & Solutions

#### 1. IP Whitelist Restriction (Most Common)

**Problem:** Your API key has IP whitelisting enabled, but your current IP isn't whitelisted.

**Solution:**
1. Go to https://www.binance.com/en/my/settings/api-management
2. Find your API key
3. Click "Edit restrictions"
4. Either:
   - Add your current IP address to the whitelist, OR
   - Temporarily disable IP whitelisting (less secure, but good for testing)

**How to find your IP:**
- Visit https://whatismyipaddress.com/
- Copy your IPv4 address
- Add it to the whitelist in Binance API settings

#### 2. Futures Trading Permission Not Enabled

**Problem:** Your API key doesn't have Futures trading enabled.

**Solution:**
1. Go to https://www.binance.com/en/my/settings/api-management
2. Find your API key
3. Click "Edit restrictions"
4. Enable **"Enable Futures"** or **"Enable Futures Trading"**
5. Save changes

#### 3. Testnet vs Production Mismatch

**Problem:** Using testnet API keys with production mode (or vice versa).

**Check your .env file:**
```env
BINANCE_TESTNET=false  # Should match your API key type
```

**Solution:**
- If using testnet keys: Set `BINANCE_TESTNET=true`
- If using production keys: Set `BINANCE_TESTNET=false`
- Get matching API keys from:
  - Testnet: https://testnet.binancefuture.com/
  - Production: https://www.binance.com/en/my/settings/api-management

#### 4. API Key Expired or Revoked

**Problem:** The API key was deleted or expired.

**Solution:**
- Create a new API key
- Update your `.env` file with the new credentials

#### 5. API Key Format Issues

**Problem:** Extra spaces or quotes in `.env` file.

**Check your .env file:**
```env
# CORRECT:
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here

# WRONG (has quotes):
BINANCE_API_KEY="your_key_here"
BINANCE_API_SECRET="your_secret_here"

# WRONG (has spaces):
BINANCE_API_KEY = your_key_here
```

## Step-by-Step Fix

1. **Test your connection:**
   ```bash
   python src/cli.py test
   ```

2. **If connection works but trading fails:**
   - Check IP whitelist in Binance API settings
   - Verify Futures trading is enabled
   - Check testnet/production mode matches your keys

3. **Update API key settings:**
   - Go to https://www.binance.com/en/my/settings/api-management
   - Edit your API key
   - Enable Futures trading
   - Add your IP or disable IP whitelist (for testing)

4. **Test again:**
   ```bash
   python src/cli.py test
   ```

5. **Try a small order:**
   ```bash
   python src/cli.py market BTCUSDT BUY 0.001
   ```

## Other Common Errors

### "Configuration error: BINANCE_API_KEY and BINANCE_API_SECRET environment variables must be set"

**Solution:** Make sure your `.env` file exists and has the correct values.

### "ModuleNotFoundError: No module named 'src'"

**Solution:** Run from the project root directory:
```bash
cd "D:\Fun\Assignment 6"
python src/cli.py --help
```

### "Request timeout" or "Connection failed"

**Solution:** 
- Check your internet connection
- Check if Binance API is accessible
- Try again in a few moments

## Still Having Issues?

1. **Verify API key works in Binance web interface:**
   - Try placing a small order manually on Binance
   - If that works, the issue is with the bot configuration

2. **Check Binance API status:**
   - Visit https://www.binance.com/en/support/announcement
   - Check for API maintenance or issues

3. **Use testnet first:**
   - Always test on testnet before using production
   - Get testnet keys: https://testnet.binancefuture.com/
   - Set `BINANCE_TESTNET=true` in `.env`

4. **Review API_SETUP.md:**
   - Follow the complete setup guide
   - Ensure all permissions are correct

