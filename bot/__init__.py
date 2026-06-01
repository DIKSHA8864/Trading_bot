"""
Binance Futures Testnet trading bot package.
"""

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import get_logger, logger, setup_logging
from bot.orders import OrderManager, create_order_manager
from bot.validators import InputValidator, ValidationError

__version__ = "1.0.0"

__all__ = [
    "BinanceClient",
    "BinanceClientError",
    "InputValidator",
    "OrderManager",
    "ValidationError",
    "create_order_manager",
    "get_logger",
    "logger",
    "setup_logging",
]
