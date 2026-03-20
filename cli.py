#!/usr/bin/env python3
"""
cli.py — entry point for the Binance Futures Testnet trading bot.

Usage examples (see README for full details):

  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 75000
"""

import argparse
import os
import sys
import textwrap
from decimal import Decimal

from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order, place_stop_market_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)


# ── pretty printing ────────────────────────────────────────────────────────────

SEP = "─" * 56


def _print_request_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print(f"\n{SEP}")
    print("  ORDER REQUEST")
    print(SEP)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print(SEP)


def _print_order_result(result: dict):
    print(f"\n{SEP}")
    print("  ORDER RESPONSE")
    print(SEP)
    print(f"  Order ID   : {result['orderId']}")
    print(f"  Status     : {result['status']}")
    print(f"  Symbol     : {result['symbol']}")
    print(f"  Side       : {result['side']}")
    print(f"  Type       : {result['type']}")
    print(f"  Orig Qty   : {result['origQty']}")
    print(f"  Exec Qty   : {result['executedQty']}")

    avg = result.get("avgPrice", "0")
    if avg and avg != "0":
        print(f"  Avg Price  : {avg}")

    lmt = result.get("price", "0")
    if lmt and lmt != "0" and result["type"] == "LIMIT":
        print(f"  Limit Price: {lmt}")

    stp = result.get("stopPrice")
    if stp and stp != "0":
        print(f"  Stop Price : {stp}")

    print(SEP)
    print(f"  ✓  Order submitted successfully.")
    print(SEP + "\n")


# ── argument parsing ───────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=textwrap.dedent(
            """\
            Binance Futures Testnet — order placement CLI
            ---------------------------------------------
            Credentials are read from environment variables:
              BINANCE_API_KEY
              BINANCE_API_SECRET
            """
        ),
    )

    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], help="BUY or SELL")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Quantity to trade")
    parser.add_argument("--price", default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        default=None,
        help="Trigger price (required for STOP_MARKET orders)",
    )
    parser.add_argument(
        "--tif",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for LIMIT orders (default: GTC)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING"],
        help="Console log verbosity (default: INFO)",
    )

    return parser


# ── main ───────────────────────────────────────────────────────────────────────

def main():
    parser = build_parser()
    args = parser.parse_args()

    logger = setup_logging(args.log_level)

    # --- credentials from env ---
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        parser.error(
            "BINANCE_API_KEY and BINANCE_API_SECRET must be set as environment variables."
        )

    # --- validate inputs ---
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)

        price: Decimal | None = None
        stop_price: Decimal | None = None

        if order_type == "LIMIT":
            if not args.price:
                parser.error("--price is required for LIMIT orders.")
            price = validate_price(args.price)

        if order_type == "STOP_MARKET":
            if not args.stop_price:
                parser.error("--stop-price is required for STOP_MARKET orders.")
            stop_price = validate_stop_price(args.stop_price)

    except ValueError as exc:
        print(f"\n  ✗  Validation error: {exc}\n")
        sys.exit(1)

    # --- print what we're about to do ---
    _print_request_summary(symbol, side, order_type, quantity, price, stop_price)

    # --- build client and fire ---
    client = BinanceFuturesClient(api_key, api_secret)

    try:
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            result = place_limit_order(client, symbol, side, quantity, price, args.tif)
        else:
            result = place_stop_market_order(client, symbol, side, quantity, stop_price)

    except BinanceAPIError as exc:
        print(f"\n{SEP}")
        print(f"  ✗  API Error ({exc.code}): {exc.message}")
        print(f"{SEP}\n")
        sys.exit(1)

    except (ConnectionError, TimeoutError) as exc:
        print(f"\n{SEP}")
        print(f"  ✗  Network error: {exc}")
        print(f"{SEP}\n")
        sys.exit(1)

    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        print(f"\n  ✗  Unexpected error: {exc}\n")
        sys.exit(1)

    _print_order_result(result)


if __name__ == "__main__":
    main()
