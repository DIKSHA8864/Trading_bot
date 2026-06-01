"""
Order management for Binance Futures Testnet.

This module validates user order input, delegates API calls to BinanceClient,
and formats order responses for CLI output.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import logger
from bot.validators import InputValidator, ValidationError


class OrderManager:
    """High-level order placement service for Binance Futures Testnet."""

    CLIENT_ORDER_TYPE_MAP = {
        "MARKET": "MARKET",
        "LIMIT": "LIMIT",
        "STOP-LIMIT": "STOP_LIMIT",
    }

    def __init__(self, client: BinanceClient):
        """
        Initialize the order manager.

        Args:
            client: Configured BinanceClient instance.
        """
        self.client = client
        logger.info("OrderManager initialized")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float,
        price: str | float | None = None,
        stop_price: str | float | None = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Validate and place an order.

        Args:
            symbol: Trading pair, for example BTCUSDT.
            side: BUY or SELL.
            order_type: MARKET, LIMIT, or STOP-LIMIT.
            quantity: Positive order quantity.
            price: Required for LIMIT and STOP-LIMIT orders.
            stop_price: Required for STOP-LIMIT orders.
            time_in_force: Time in force for non-market orders.

        Returns:
            Binance order response.

        Raises:
            ValidationError: If order input is invalid.
            BinanceClientError: If Binance client initialization or API call fails.
        """
        try:
            normalized_type = self._normalize_order_type(order_type)
            logger.info(
                "Validating order request: symbol=%s side=%s type=%s quantity=%s",
                symbol,
                side,
                normalized_type,
                quantity,
            )

            validated = InputValidator.validate_order_params(
                symbol=symbol,
                side=side,
                order_type=normalized_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
            )

            client_order_type = self.CLIENT_ORDER_TYPE_MAP[validated["type"]]

            logger.info(
                "Placing order: symbol=%s side=%s type=%s quantity=%s price=%s stop_price=%s",
                validated["symbol"],
                validated["side"],
                validated["type"],
                validated["quantity"],
                validated.get("price"),
                validated.get("stopPrice"),
            )

            response = self.client.place_order(
                symbol=validated["symbol"],
                side=validated["side"],
                order_type=client_order_type,
                quantity=validated["quantity"],
                price=validated.get("price"),
                stop_price=validated.get("stopPrice"),
                time_in_force=time_in_force,
            )

            logger.info(
                "Order placed successfully: order_id=%s status=%s",
                response.get("orderId"),
                response.get("status"),
            )
            return response

        except ValidationError:
            logger.exception("Order validation failed")
            raise
        except BinanceClientError:
            logger.exception("Order placement failed")
            raise
        except Exception as exc:
            logger.exception("Unexpected order placement error")
            raise BinanceClientError(f"Unexpected order placement error: {exc}") from exc

    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Fetch order status from Binance."""
        try:
            validated_symbol = InputValidator.validate_symbol(symbol)
            response = self.client.get_order_status(validated_symbol, order_id)
            logger.info("Fetched order status: order_id=%s", order_id)
            return response
        except (ValidationError, BinanceClientError):
            logger.exception("Failed to fetch order status")
            raise

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an open order."""
        try:
            validated_symbol = InputValidator.validate_symbol(symbol)
            response = self.client.cancel_order(validated_symbol, order_id)
            logger.info("Cancelled order: order_id=%s", order_id)
            return response
        except (ValidationError, BinanceClientError):
            logger.exception("Failed to cancel order")
            raise

    def format_order_summary(self, order_response: Dict[str, Any]) -> str:
        """Return a compact, readable order summary."""
        fields = [
            ("Order ID", order_response.get("orderId", "N/A")),
            ("Client Order ID", order_response.get("clientOrderId", "N/A")),
            ("Symbol", order_response.get("symbol", "N/A")),
            ("Side", order_response.get("side", "N/A")),
            ("Type", self._display_order_type(order_response.get("type", "N/A"))),
            ("Status", order_response.get("status", "N/A")),
            ("Original Qty", order_response.get("origQty", "N/A")),
            ("Executed Qty", order_response.get("executedQty", "N/A")),
            ("Price", order_response.get("price", "N/A")),
            ("Average Price", order_response.get("avgPrice", "N/A")),
            ("Stop Price", order_response.get("stopPrice", "N/A")),
            ("Time In Force", order_response.get("timeInForce", "N/A")),
        ]

        lines = ["Order Summary", "-" * 13]
        lines.extend(f"{label}: {value}" for label, value in fields)
        return "\n".join(lines)

    def format_response_details(self, order_response: Dict[str, Any]) -> str:
        """Return the full Binance response as formatted JSON."""
        return json.dumps(order_response, indent=2, sort_keys=True, default=str)

    @staticmethod
    def _normalize_order_type(order_type: str) -> str:
        """Accept STOP_LIMIT as a convenience, but display and validate STOP-LIMIT."""
        if not isinstance(order_type, str):
            return order_type
        return order_type.upper().strip().replace("_", "-")

    @staticmethod
    def _display_order_type(order_type: Any) -> Any:
        if isinstance(order_type, str) and order_type == "STOP_LIMIT":
            return "STOP-LIMIT"
        return order_type


def create_order_manager(
    api_key: Optional[str] = None,
    secret_key: Optional[str] = None,
) -> OrderManager:
    """
    Create an OrderManager with a Binance Futures Testnet client.

    Args:
        api_key: Optional Binance API key. Defaults to BINANCE_API_KEY.
        secret_key: Optional Binance secret key. Defaults to BINANCE_SECRET_KEY.

    Returns:
        Configured OrderManager instance.
    """
    try:
        client = BinanceClient(api_key=api_key, secret_key=secret_key)
        return OrderManager(client)
    except BinanceClientError:
        logger.exception("Failed to create order manager")
        raise
