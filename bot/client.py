"""
Binance Futures API Client Module
Wrapper for Binance Futures Testnet API interactions.
"""
import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

from binance.um_futures import UMFutures
from binance.error import ClientError
from bot.logging_config import logger

class BinanceClientError(Exception):
    """Custom exception for Binance API errors."""
    pass


class BinanceClient:
    """
    Wrapper for Binance Futures Testnet API.
    
    Handles authentication and provides methods for order placement,
    market data retrieval, and account information.
    """
    
    # Testnet API endpoints
    TESTNET_API = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: Optional[str] = None, secret_key: Optional[str] = None):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key (defaults to BINANCE_API_KEY env var)
            secret_key: Binance secret key (defaults to BINANCE_SECRET_KEY env var)
            
        Raises:
            BinanceClientError: If API keys are not provided
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.secret_key = secret_key or os.getenv("BINANCE_SECRET_KEY")
        
        if not self.api_key or not self.secret_key:
            raise BinanceClientError(
                "API keys not found. Set BINANCE_API_KEY and BINANCE_SECRET_KEY "
                "environment variables or pass them as arguments."
            )
        
        # Initialize testnet client
        self.client = UMFutures(
            key=self.api_key,
            secret=self.secret_key,
            base_url=self.TESTNET_API
        )
        
        logger.info("Binance Futures Testnet client initialized successfully")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            order_type: Order type ('MARKET', 'LIMIT', or 'STOP_LIMIT')
            quantity: Order quantity
            price: Limit price (required for LIMIT and STOP_LIMIT orders)
            stop_price: Stop price (required for STOP_LIMIT orders)
            time_in_force: Time in force ('GTC', 'IOC', 'FOK', etc.)
            
        Returns:
            Order response dictionary
            
        Raises:
            BinanceClientError: If order placement fails
        """
        try:
            logger.info(
                f"Placing {order_type} {side} order: {quantity} {symbol} @ {price or 'market'}"
            )
            
            # Build order parameters
            params = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
            }
            
            # Add price/stop price for LIMIT and STOP_LIMIT orders
            if order_type in ("LIMIT", "STOP_LIMIT"):
                params["timeInForce"] = time_in_force
                params["price"] = price
                
                if order_type == "STOP_LIMIT":
                    params["stopPrice"] = stop_price
            
            # Place order
            response = self.client.new_order(**params)
            
            logger.info(f"Order placed successfully. Order ID: {response.get('orderId')}")
            logger.debug(f"Order response: {response}")
            
            return response
            
        except ClientError as e:
            error_msg = f"Binance API Error: {e.error_code} - {e.error_message}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
        except ConnectionError as e:
            error_msg = f"Connection Error: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error during order placement: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order status from Binance.
        
        Args:
            symbol: Trading pair
            order_id: Order ID
            
        Returns:
            Order status dictionary
            
        Raises:
            BinanceClientError: If request fails
        """
        try:
            logger.debug(f"Fetching order status for Order ID: {order_id}")
            
            response = self.client.query_order(
                symbol=symbol,
                orderId=order_id
            )
            
            logger.debug(f"Order status: {response}")
            return response
            
        except ClientError as e:
            error_msg = f"Failed to get order status: {e.error_message}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error fetching order status: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Account information dictionary
            
        Raises:
            BinanceClientError: If request fails
        """
        try:
            logger.debug("Fetching account information")
            
            response = self.client.account()
            logger.debug(f"Account info retrieved successfully")
            
            return response
            
        except ClientError as e:
            error_msg = f"Failed to get account info: {e.error_message}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error fetching account info: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
    
    def get_balance(self, asset: str = "USDT") -> Optional[float]:
        """
        Get balance for specific asset.
        
        Args:
            asset: Asset symbol (default: USDT)
            
        Returns:
            Available balance or None if asset not found
            
        Raises:
            BinanceClientError: If request fails
        """
        try:
            account = self.get_account_info()
            
            for balance in account.get("assets", []):
                if balance.get("asset") == asset:
                    available = float(balance.get("availableBalance", 0))
                    logger.debug(f"{asset} balance: {available}")
                    return available
            
            logger.warning(f"Asset {asset} not found in account")
            return None
            
        except Exception as e:
            error_msg = f"Failed to get {asset} balance: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an open order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID to cancel
            
        Returns:
            Cancellation response
            
        Raises:
            BinanceClientError: If cancellation fails
        """
        try:
            logger.info(f"Cancelling order ID: {order_id}")
            
            response = self.client.cancel_order(
                symbol=symbol,
                orderId=order_id
            )
            
            logger.info(f"Order cancelled successfully")
            logger.debug(f"Cancellation response: {response}")
            
            return response
            
        except ClientError as e:
            error_msg = f"Failed to cancel order: {e.error_message}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error cancelling order: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
    
    def get_symbol_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get symbol trading rules and limits.
        
        Args:
            symbol: Trading pair
            
        Returns:
            Symbol information dictionary
            
        Raises:
            BinanceClientError: If request fails
        """
        try:
            logger.debug(f"Fetching symbol info for {symbol}")
            
            response = self.client.exchange_info()
            
            for sym in response.get("symbols", []):
                if sym.get("symbol") == symbol:
                    logger.debug(f"Symbol info found for {symbol}")
                    return sym
            
            raise BinanceClientError(f"Symbol {symbol} not found")
            
        except Exception as e:
            error_msg = f"Failed to get symbol info: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg) from e
