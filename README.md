# Trading Bot - Binance Futures Testnet

A professional-grade Python trading bot for Binance Futures Testnet (USDT-M) with comprehensive CLI support, validation, logging, and error handling.

## 📋 Features

- ✅ **MARKET Orders**: Execute market orders at current market price
- ✅ **LIMIT Orders**: Place limit orders with specified price
- ✅ **STOP-LIMIT Orders**: Advanced stop-limit order execution
- ✅ **BUY & SELL**: Full support for both order sides
- ✅ **Comprehensive Validation**: Input validation for all parameters
- ✅ **Logging**: File and console logging with rotation
- ✅ **Error Handling**: Robust exception handling for API and network errors
- ✅ **Environment Variables**: Secure credential management
- ✅ **CLI Interface**: Easy-to-use command-line interface
- ✅ **Production-Ready**: Type hints, docstrings, and clean code

## 🏗️ Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py              # Package initialization
│   ├── client.py                # Binance API client wrapper
│   ├── orders.py                # Order placement logic
│   ├── validators.py            # Input validation functions
│   └── logging_config.py         # Logging configuration
│
├── logs/
│   └── trading_bot.log          # Log file (auto-created)
│
├── cli.py                       # Command-line interface
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

## 📦 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project

```bash
cd trading_bot
```

### Step 2: Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## 🔐 Environment Setup

### Step 1: Get Binance Testnet Credentials

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com/)
2. Create an account or log in
3. Navigate to API Management
4. Create new API Key and Secret
5. Enable Futures Trading permissions

### Step 2: Configure Environment Variables

1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Edit `.env` and add your credentials:
```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_SECRET_KEY=your_testnet_secret_key_here
```

**⚠️ IMPORTANT**: Never commit `.env` to version control. Keep your API keys secure!

### Step 3: Load Environment Variables

The bot automatically loads variables from `.env` using `python-dotenv`.

Alternatively, set environment variables directly:

**Windows (PowerShell)**:
```powershell
$env:BINANCE_API_KEY="your_key"
$env:BINANCE_SECRET_KEY="your_secret"
```

**Linux/macOS**:
```bash
export BINANCE_API_KEY="your_key"
export BINANCE_SECRET_KEY="your_secret"
```

## 🚀 Usage

### Basic Commands

#### MARKET Order - Buy

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### MARKET Order - Sell

```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 1.5
```

#### LIMIT Order - Buy

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 43000
```

#### LIMIT Order - Sell

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.5 --price 2500
```

#### STOP-LIMIT Order - Buy

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 45000 --stop-price 44500
```

#### STOP-LIMIT Order - Sell

```bash
python cli.py --symbol ETHUSDT --side SELL --type STOP_LIMIT --quantity 1.5 --price 2400 --stop-price 2450
```

### Advanced Options

#### Enable Verbose Logging

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --verbose
```

#### Specify Time In Force

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 43000 --time-in-force IOC
```

#### Get Help

```bash
python cli.py --help
```

## 📊 Output Example

### Market Order Response

```
╔════════════════════════════════════════════╗
║           ORDER SUMMARY                    ║
╠════════════════════════════════════════════╣
║ Order ID:          123456789               ║
║ Symbol:            BTCUSDT                 ║
║ Side:              BUY                     ║
║ Order Type:        MARKET                  ║
║ Status:            FILLED                  ║
║ Quantity:          0.001                   ║
║ Executed Qty:      0.001                   ║
║ Price:             N/A                     ║
║ Average Price:     43500.50                ║
╚════════════════════════════════════════════╝

✅ SUCCESS: Order 123456789 placed successfully (Status: FILLED)
```

## 🛡️ Validation & Error Handling

### Input Validation

The bot validates all inputs before sending to the API:

| Parameter | Validation |
|-----------|-----------|
| **Symbol** | Must match pattern `^[A-Z0-9]{2,10}USDT$` (e.g., BTCUSDT) |
| **Side** | Must be `BUY` or `SELL` |
| **Order Type** | Must be `MARKET`, `LIMIT`, or `STOP_LIMIT` |
| **Quantity** | Must be a positive number |
| **Price** | Required for LIMIT/STOP_LIMIT; must be positive |
| **Stop Price** | Required for STOP_LIMIT; must be positive |

### Validation Examples

**Invalid Symbol**:
```bash
# ❌ Error: Invalid symbol 'BTC'. Expected format: BTCUSDT, ETHUSDT, etc.
python cli.py --symbol BTC --side BUY --type MARKET --quantity 0.001
```

**Missing Price for LIMIT Order**:
```bash
# ❌ Error: Price is required for LIMIT orders
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001
```

**Invalid Quantity**:
```bash
# ❌ Error: Quantity must be positive, got -0.5
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity -0.5
```

### Exception Handling

The bot handles the following exception types:

| Exception | Cause | Recovery |
|-----------|-------|----------|
| **ValidationError** | Invalid input parameters | Check CLI arguments and retry |
| **BinanceClientError** | API request failures | Check API response and logs |
| **ConnectionError** | Network connectivity issues | Verify internet connection |
| **AuthenticationError** | Invalid API credentials | Verify API keys in `.env` |
| **InsufficientBalanceError** | Account has insufficient balance | Check account balance |

### Error Logging

All errors are logged to `logs/trading_bot.log` with:
- Timestamp
- Log level (ERROR, WARNING, INFO, DEBUG)
- Function name and line number
- Detailed error message
- Stack trace for exceptions

Example log entry:
```
2024-01-15 14:32:45 - trading_bot - ERROR - place_order:250 - Binance API Error: -2015 - Invalid API-key, IP, or permissions for action
```

## 📝 Logging

### Log Levels

- **DEBUG**: Detailed diagnostic information (validation, function calls)
- **INFO**: General informational messages (order placement, API calls)
- **WARNING**: Warning messages (ignored parameters, unusual conditions)
- **ERROR**: Error messages (API errors, validation failures)
- **CRITICAL**: Critical errors (authentication failures, system errors)

### Log Rotation

Logs are automatically rotated when they exceed 10 MB, with up to 5 backup files retained.

### Viewing Logs

```bash
# View recent logs
tail -f logs/trading_bot.log

# View logs with timestamp and level filtering
grep "ERROR" logs/trading_bot.log
grep "2024-01-15" logs/trading_bot.log
```

## 🔧 Module Reference

### bot/client.py

**BinanceClient Class**

```python
from bot.client import BinanceClient

# Initialize client
client = BinanceClient(api_key="...", secret_key="...")

# Place order
response = client.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="MARKET",
    quantity=0.001
)

# Get order status
status = client.get_order_status("BTCUSDT", order_id=123456789)

# Get account info
account = client.get_account_info()

# Get balance
balance = client.get_balance("USDT")

# Cancel order
result = client.cancel_order("BTCUSDT", order_id=123456789)
```

### bot/orders.py

**OrderManager Class**

```python
from bot.orders import create_order_manager

# Create manager
manager = create_order_manager()

# Place order
response = manager.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="LIMIT",
    quantity=0.001,
    price=43000
)

# Get formatted summary
summary = manager.format_order_summary(response)
print(summary)

# Cancel order
result = manager.cancel_order("BTCUSDT", order_id=123456789)
```

### bot/validators.py

**Validation Functions**

```python
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_order_params
)

# Individual validators
symbol = validate_symbol("BTCUSDT")  # Returns: BTCUSDT
side = validate_side("buy")          # Returns: BUY
order_type = validate_order_type("limit")  # Returns: LIMIT
quantity = validate_quantity("0.001")      # Returns: 0.001
price = validate_price("43000")            # Returns: 43000.0

# Comprehensive validation
symbol, side, ot, qty, price, stop_price = validate_order_params(
    symbol="BTCUSDT",
    side="BUY",
    order_type="LIMIT",
    quantity="0.001",
    price="43000"
)
```

## 🧪 Testing

### Unit Tests (Optional)

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=bot

# Run specific test file
pytest tests/test_validators.py -v
```

## 🌐 Binance Testnet Resources

- **Testnet Website**: https://testnet.binancefuture.com/
- **API Documentation**: https://binance-docs.github.io/apidocs/futures/
- **Python-Binance Docs**: https://python-binance.readthedocs.io/

## ⚠️ Important Notes

### Testnet Only

This bot is configured for **Binance Futures Testnet** only. To use with real trading:

1. Change API endpoints in `bot/client.py`:
```python
# Change from:
TESTNET_API = "https://testnet.binancefuture.com"
# To:
TESTNET_API = "https://fapi.binance.com"  # Mainnet
```

2. Use **real API credentials** (not testnet)
3. **Thoroughly test** before live trading
4. Use proper risk management and position sizing

### Security Best Practices

- ✅ Never commit `.env` file to version control
- ✅ Use environment variables for sensitive data
- ✅ Restrict API key permissions to necessary operations
- ✅ Monitor logs for suspicious activity
- ✅ Use IP whitelisting in Binance API settings
- ✅ Rotate API keys periodically
- ✅ Keep dependencies updated for security patches

### Trading Best Practices

- ✅ Start with small quantities on testnet
- ✅ Validate your order parameters before placing
- ✅ Monitor logs for any warnings or errors
- ✅ Implement position sizing limits
- ✅ Use stop-loss orders to manage risk
- ✅ Test thoroughly before live trading
- ✅ Keep API rate limits in mind

## 🐛 Troubleshooting

### API Key Not Found

**Error**: `API keys not found. Set BINANCE_API_KEY and BINANCE_SECRET_KEY environment variables`

**Solution**:
1. Create `.env` file from `.env.example`
2. Add your testnet credentials
3. Ensure Python-dotenv is installed: `pip install python-dotenv`

### Authentication Failed

**Error**: `Invalid API-key, IP, or permissions for action`

**Solution**:
1. Verify API key is correct
2. Check API key permissions (should include Futures Trading)
3. Verify IP whitelist settings (if enabled)
4. Generate new API key if needed

### Insufficient Balance

**Error**: `Account has insufficient balance for requested action`

**Solution**:
1. Check account balance: Binance Testnet dashboard
2. Request testnet funds
3. Reduce order quantity

### Connection Timeout

**Error**: `Connection timeout or network error`

**Solution**:
1. Check internet connection
2. Verify Binance Testnet is accessible
3. Check firewall/proxy settings
4. Retry after a few seconds

## 📞 Support

For issues related to:

- **Binance API**: See [Binance Futures API Docs](https://binance-docs.github.io/apidocs/futures/)
- **Python-Binance Library**: See [python-binance GitHub](https://github.com/sammchardy/python-binance)
- **Bot Code**: Review code comments and docstrings

## 📄 License

This project is provided as-is for educational and testing purposes.

## ✨ Credits

- Built with [python-binance](https://github.com/sammchardy/python-binance)
- Binance Futures Testnet API
- Python 3.10+

---

**Last Updated**: January 2024
**Status**: Production Ready
**Testnet Only**: Yes ⚠️
