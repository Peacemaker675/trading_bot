"""
Order placement logic — sits between the raw client and the CLI.

Each function builds the correct parameter set for its order type,
calls the client, logs what happened, and returns a structured result dict.
"""

import logging
from decimal import Decimal

from .client import BinanceFuturesClient, BinanceAPIError

logger = logging.getLogger("trading_bot.orders")


def _parse_response(raw: dict) -> dict:
    """Pull the fields we care about into a normalised dict."""
    return {
        "orderId": raw.get("orderId"),
        "symbol": raw.get("symbol"),
        "side": raw.get("side"),
        "type": raw.get("type"),
        "origQty": raw.get("origQty"),
        "executedQty": raw.get("executedQty", "0"),
        "avgPrice": raw.get("avgPrice", "0"),
        "price": raw.get("price", "0"),
        "stopPrice": raw.get("stopPrice"),
        "status": raw.get("status"),
        "timeInForce": raw.get("timeInForce"),
        "updateTime": raw.get("updateTime"),
    }


def place_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: Decimal) -> dict:
    logger.info(
        "Placing MARKET order — symbol=%s side=%s qty=%s",
        symbol, side, quantity,
    )
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": str(quantity),
    }
    try:
        raw = client.place_order(**params)
    except BinanceAPIError as exc:
        logger.error("MARKET order failed: %s", exc)
        raise
    result = _parse_response(raw)
    logger.info(
        "MARKET order placed ✓  orderId=%s status=%s executedQty=%s avgPrice=%s",
        result["orderId"], result["status"], result["executedQty"], result["avgPrice"],
    )
    return result


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: Decimal,
    price: Decimal,
    time_in_force: str = "GTC",
) -> dict:
    logger.info(
        "Placing LIMIT order — symbol=%s side=%s qty=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": str(quantity),
        "price": str(price),
        "timeInForce": time_in_force,
    }
    try:
        raw = client.place_order(**params)
    except BinanceAPIError as exc:
        logger.error("LIMIT order failed: %s", exc)
        raise
    result = _parse_response(raw)
    logger.info(
        "LIMIT order placed ✓  orderId=%s status=%s price=%s qty=%s",
        result["orderId"], result["status"], result["price"], result["origQty"],
    )
    return result


def place_stop_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: Decimal,
    stop_price: Decimal,
) -> dict:
    """BONUS: STOP_MARKET — triggers a market order when stopPrice is hit."""
    logger.info(
        "Placing STOP_MARKET order — symbol=%s side=%s qty=%s stopPrice=%s",
        symbol, side, quantity, stop_price,
    )
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": str(quantity),
        "stopPrice": str(stop_price),
    }
    try:
        raw = client.place_order(**params)
    except BinanceAPIError as exc:
        logger.error("STOP_MARKET order failed: %s", exc)
        raise
    result = _parse_response(raw)
    logger.info(
        "STOP_MARKET order placed ✓  orderId=%s status=%s stopPrice=%s qty=%s",
        result["orderId"], result["status"], result["stopPrice"], result["origQty"],
    )
    return result
