"""
Low-level Binance Futures Testnet REST client.

Handles:
  - request signing (HMAC-SHA256)
  - timestamp / recvWindow
  - HTTP error surfacing
  - structured logging of every request + response
"""

import hashlib
import hmac
import logging
import time
import urllib.parse
from typing import Any

import requests

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000


class BinanceAPIError(Exception):
    """Raised when Binance returns a non-2xx response or an error payload."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret must both be non-empty strings.")
        self._api_key = api_key
        self._api_secret = api_secret
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.debug("BinanceFuturesClient ready (base=%s)", BASE_URL)

    # ------------------------------------------------------------------
    # internal helpers
    # ------------------------------------------------------------------

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> dict:
        query = urllib.parse.urlencode(params)
        sig = hmac.new(
            self._api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = sig
        return params

    def _request(self, method: str, path: str, params: dict | None = None, signed: bool = True) -> Any:
        params = params or {}
        if signed:
            params["timestamp"] = self._timestamp()
            params["recvWindow"] = RECV_WINDOW
            params = self._sign(params)

        url = BASE_URL + path

        # Log sanitised params (hide signature noise)
        log_params = {k: v for k, v in params.items() if k != "signature"}
        logger.debug("→ %s %s  params=%s", method.upper(), path, log_params)

        try:
            if method.upper() == "GET":
                resp = self._session.get(url, params=params, timeout=10)
            else:
                resp = self._session.post(url, data=params, timeout=10)
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error reaching %s: %s", url, exc)
            raise ConnectionError(f"Could not connect to Binance testnet: {exc}") from exc
        except requests.exceptions.Timeout:
            logger.error("Request to %s timed out.", url)
            raise TimeoutError("Request timed out. Check your internet connection.")

        logger.debug("← %d  body=%s", resp.status_code, resp.text[:400])

        try:
            data = resp.json()
        except ValueError:
            logger.error("Non-JSON response from Binance: %s", resp.text[:200])
            resp.raise_for_status()
            return {}

        if not resp.ok:
            code = data.get("code", resp.status_code)
            msg = data.get("msg", resp.reason)
            logger.error("API error %s: %s", code, msg)
            raise BinanceAPIError(code, msg)

        return data

    # ------------------------------------------------------------------
    # public API surface
    # ------------------------------------------------------------------

    def get_exchange_info(self, symbol: str) -> dict:
        """Fetch symbol metadata from exchange info."""
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def place_order(self, **kwargs) -> dict:
        """
        Place an order. Caller is responsible for passing correct params.
        Returns the raw order response dict.
        """
        return self._request("POST", "/fapi/v1/order", params=dict(kwargs))

    def get_order(self, symbol: str, order_id: int) -> dict:
        return self._request("GET", "/fapi/v1/order", params={"symbol": symbol, "orderId": order_id})

    def get_account(self) -> dict:
        return self._request("GET", "/fapi/v2/account")
