"""
Input validation module.

Provides validation functions for order parameters and user input.
"""

import re
from typing import Tuple
from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    """Custom exception for validation errors."""

    pass


class InputValidator:
    """Validates user input for trading orders."""

    # Valid order sides
    VALID_SIDES = {"BUY", "SELL"}

    # Valid order types
    VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP-LIMIT"}

    # Symbol format: letter/number pairs (e.g., BTCUSDT, ETHUSDT)
    SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{6,12}$")

    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading symbol format.

        Args:
            symbol: Trading symbol (e.g., BTCUSDT).

        Returns:
            Validated symbol in uppercase.

        Raises:
            ValidationError: If symbol format is invalid.
        """
        if not isinstance(symbol, str):
            raise ValidationError(f"Symbol must be a string, got {type(symbol).__name__}")

        symbol = symbol.upper().strip()

        if not symbol:
            raise ValidationError("Symbol cannot be empty")

        if not InputValidator.SYMBOL_PATTERN.match(symbol):
            raise ValidationError(
                f"Invalid symbol format: {symbol}. "
                "Expected format: BTCUSDT, ETHUSDT, etc."
            )

        return symbol

    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate order side (BUY or SELL).

        Args:
            side: Order side.

        Returns:
            Validated side in uppercase.

        Raises:
            ValidationError: If side is invalid.
        """
        if not isinstance(side, str):
            raise ValidationError(f"Side must be a string, got {type(side).__name__}")

        side = side.upper().strip()

        if side not in InputValidator.VALID_SIDES:
            raise ValidationError(
                f"Invalid side: {side}. Must be one of {InputValidator.VALID_SIDES}"
            )

        return side

    @staticmethod
    def validate_order_type(order_type: str) -> str:
        """
        Validate order type (MARKET, LIMIT, or STOP-LIMIT).

        Args:
            order_type: Type of order.

        Returns:
            Validated order type in uppercase.

        Raises:
            ValidationError: If order type is invalid.
        """
        if not isinstance(order_type, str):
            raise ValidationError(
                f"Order type must be a string, got {type(order_type).__name__}"
            )

        order_type = order_type.upper().strip()

        if order_type not in InputValidator.VALID_ORDER_TYPES:
            raise ValidationError(
                f"Invalid order type: {order_type}. "
                f"Must be one of {InputValidator.VALID_ORDER_TYPES}"
            )

        return order_type

    @staticmethod
    def validate_quantity(quantity: str | float) -> float:
        """
        Validate order quantity (must be positive).

        Args:
            quantity: Order quantity.

        Returns:
            Validated quantity as float.

        Raises:
            ValidationError: If quantity is invalid or non-positive.
        """
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValidationError(
                f"Quantity must be a valid number, got {quantity}"
            )

        if qty <= 0:
            raise ValidationError(f"Quantity must be positive, got {qty}")

        return qty

    @staticmethod
    def validate_price(price: str | float) -> float:
        """
        Validate order price (must be positive).

        Args:
            price: Order price.

        Returns:
            Validated price as float.

        Raises:
            ValidationError: If price is invalid or non-positive.
        """
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(
                f"Price must be a valid number, got {price}"
            )

        if p <= 0:
            raise ValidationError(f"Price must be positive, got {p}")

        return p

    @staticmethod
    def validate_stop_price(stop_price: str | float) -> float:
        """
        Validate stop price for STOP-LIMIT orders.

        Args:
            stop_price: Stop price value.

        Returns:
            Validated stop price as float.

        Raises:
            ValidationError: If stop price is invalid or non-positive.
        """
        try:
            sp = float(stop_price)
        except (ValueError, TypeError):
            raise ValidationError(
                f"Stop price must be a valid number, got {stop_price}"
            )

        if sp <= 0:
            raise ValidationError(f"Stop price must be positive, got {sp}")

        return sp

    @classmethod
    def validate_order_params(
        cls,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float,
        price: str | float | None = None,
        stop_price: str | float | None = None,
    ) -> dict:
        """
        Validate all order parameters together.

        Args:
            symbol: Trading symbol.
            side: Order side (BUY/SELL).
            order_type: Type of order (MARKET/LIMIT/STOP-LIMIT).
            quantity: Order quantity.
            price: Order price (required for LIMIT and STOP-LIMIT).
            stop_price: Stop price (required for STOP-LIMIT).

        Returns:
            Dictionary of validated parameters.

        Raises:
            ValidationError: If any parameter is invalid or combination is invalid.
        """
        validated = {
            "symbol": cls.validate_symbol(symbol),
            "side": cls.validate_side(side),
            "type": cls.validate_order_type(order_type),
            "quantity": cls.validate_quantity(quantity),
        }

        # MARKET orders don't need price
        if validated["type"] == "MARKET":
            validated["price"] = None
        # LIMIT orders require price
        elif validated["type"] == "LIMIT":
            if price is None:
                raise ValidationError(
                    "LIMIT orders require a price parameter"
                )
            validated["price"] = cls.validate_price(price)
        # STOP-LIMIT orders require both stop_price and price
        elif validated["type"] == "STOP-LIMIT":
            if stop_price is None:
                raise ValidationError(
                    "STOP-LIMIT orders require a stop_price parameter"
                )
            if price is None:
                raise ValidationError(
                    "STOP-LIMIT orders require a price parameter"
                )
            validated["stopPrice"] = cls.validate_stop_price(stop_price)
            validated["price"] = cls.validate_price(price)

        return validated
