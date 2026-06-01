"""
Click command-line interface for the Binance Futures Testnet trading bot.
"""

from __future__ import annotations

import sys

import click

from bot.client import BinanceClientError
from bot.logging_config import logger
from bot.orders import create_order_manager
from bot.validators import ValidationError


ORDER_TYPE_CHOICES = ["MARKET", "LIMIT", "STOP-LIMIT"]
TIME_IN_FORCE_CHOICES = ["GTC", "IOC", "FOK", "GTX", "GTD"]


def _normalize_order_type(ctx: click.Context, param: click.Parameter, value: str) -> str:
    del ctx, param
    return value.upper().strip().replace("_", "-")


def _validate_order_options(
    order_type: str,
    price: str | None,
    stop_price: str | None,
) -> None:
    if order_type == "LIMIT" and price is None:
        raise click.BadParameter("--price is required for LIMIT orders")

    if order_type == "STOP-LIMIT":
        if price is None:
            raise click.BadParameter("--price is required for STOP-LIMIT orders")
        if stop_price is None:
            raise click.BadParameter("--stop-price is required for STOP-LIMIT orders")


def _print_response(order_manager, response: dict, show_details: bool) -> None:
    click.echo()
    click.echo(order_manager.format_order_summary(response))

    if show_details:
        click.echo()
        click.echo("Response Details")
        click.echo("-" * 16)
        click.echo(order_manager.format_response_details(response))


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.option("--symbol", required=True, help="Trading pair symbol, for example BTCUSDT.")
@click.option(
    "--side",
    required=True,
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    help="Order side.",
)
@click.option(
    "--type",
    "order_type",
    required=True,
    callback=_normalize_order_type,
    help="Order type: MARKET, LIMIT, or STOP-LIMIT.",
)
@click.option("--quantity", required=True, help="Positive order quantity.")
@click.option("--price", default=None, help="Limit price for LIMIT and STOP-LIMIT orders.")
@click.option("--stop-price", default=None, help="Stop price for STOP-LIMIT orders.")
@click.option(
    "--time-in-force",
    default="GTC",
    show_default=True,
    type=click.Choice(TIME_IN_FORCE_CHOICES, case_sensitive=False),
    help="Time in force for LIMIT and STOP-LIMIT orders.",
)
@click.option(
    "--details/--no-details",
    default=True,
    show_default=True,
    help="Show the full Binance response details.",
)
def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
    stop_price: str | None,
    time_in_force: str,
    details: bool,
) -> None:
    """Place a MARKET, LIMIT, or STOP-LIMIT futures testnet order."""
    try:
        if order_type not in ORDER_TYPE_CHOICES:
            raise click.BadParameter(
                f"--type must be one of: {', '.join(ORDER_TYPE_CHOICES)}"
            )

        side = side.upper()
        time_in_force = time_in_force.upper()
        _validate_order_options(order_type, price, stop_price)

        logger.info(
            "CLI order request: symbol=%s side=%s type=%s quantity=%s price=%s stop_price=%s",
            symbol,
            side,
            order_type,
            quantity,
            price,
            stop_price,
        )

        click.echo("Placing order...")
        order_manager = create_order_manager()
        response = order_manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=time_in_force,
        )

        _print_response(order_manager, response, details)

        order_id = response.get("orderId", "N/A")
        status = response.get("status", "UNKNOWN")
        click.secho(
            f"\nOrder {order_id} submitted successfully. Status: {status}",
            fg="green",
        )

    except click.ClickException:
        raise
    except ValidationError as exc:
        logger.error("Validation error from CLI: %s", exc)
        raise click.ClickException(f"Invalid input: {exc}") from exc
    except BinanceClientError as exc:
        logger.error("Binance client error from CLI: %s", exc)
        raise click.ClickException(f"Binance API error: {exc}") from exc
    except Exception as exc:
        logger.exception("Unexpected CLI error")
        raise click.ClickException(f"Unexpected error: {exc}") from exc


def main() -> int:
    """CLI entry point."""
    try:
        place_order.main(standalone_mode=True)
        return 0
    except SystemExit as exc:
        return int(exc.code or 0)


if __name__ == "__main__":
    sys.exit(main())
