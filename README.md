# Binance Futures Testnet Trading Bot

A small, cleanly structured Python CLI for placing orders on the Binance Futures Testnet (USDT-M). No frameworks beyond the standard library and `requests`.

---

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # raw REST client — signing, HTTP, error handling
    orders.py          # order placement logic (MARKET, LIMIT, STOP_MARKET)
    validators.py      # input validation helpers
    logging_config.py  # file + console logging setup
  cli.py               # argparse CLI entry point
  logs/                # created at runtime
  requirements.txt
  README.md
```

---

## Setup

### 1. Testnet credentials

1. Go to https://testnet.binancefuture.com and register / log in.
2. Under **API Key**, generate a new key pair.
3. Keep both the API Key and Secret somewhere safe — the secret is only shown once.

### 2. Python environment

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Export credentials

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

On Windows (PowerShell):
```powershell
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_api_secret_here"
```

---

## Running the bot

### General syntax

```
python cli.py --symbol SYMBOL --side BUY|SELL --type MARKET|LIMIT|STOP_MARKET --quantity QTY [--price PRICE] [--stop-price PRICE] [--tif GTC|IOC|FOK] [--log-level DEBUG|INFO|WARNING]
```

### Examples

**Market BUY**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Limit SELL**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 86000
```

**Stop-Market SELL (bonus order type)**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 82000
```

**Verbose debug output**
```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

### Sample terminal output

```
────────────────────────────────────────────────────────
  ORDER REQUEST
────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────────

────────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────────
  Order ID   : 4551823091
  Status     : FILLED
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Orig Qty   : 0.001
  Exec Qty   : 0.001
  Avg Price  : 84312.50000
────────────────────────────────────────────────────────
  ✓  Order submitted successfully.
────────────────────────────────────────────────────────
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`. Each run appends to the same daily file.

- **DEBUG** level: full request params, raw response body
- **INFO** level: order placed/failed summary lines
- **ERROR** level: API errors with Binance error codes

Console output is INFO+ by default; pass `--log-level DEBUG` to see raw API traffic in the terminal too.

---

## Assumptions

- Only USDT-M Futures (not COIN-M) are targeted.
- Quantity and price precision must match the symbol's rules on Binance. If you hit error `-1111` (precision), round your values to fewer decimal places. For BTCUSDT futures, quantity precision is typically 3 decimal places.
- `STOP_MARKET` orders are the bonus third order type. They place a market order when the `stopPrice` is touched.
- Credentials are passed via environment variables only — no `.env` file parsing is included to keep dependencies minimal, but adding `python-dotenv` is a one-liner if preferred.

---

## Dependencies

| Package    | Purpose                     |
|------------|-----------------------------|
| `requests` | HTTP client for REST calls  |

Everything else (`hashlib`, `hmac`, `argparse`, `decimal`, `logging`) is from the standard library.
