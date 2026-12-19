from decimal import Decimal, ROUND_HALF_UP

from stock_position_calc.constants import USD, EUR
from stock_position_calc.exceptions import UnknownCurrencyError

INVALID_VALUE_PROVIDED = "Invalid value provided"


def currency_str_to_decimal(value: str, currency: str, decimal_places: int = 2) -> Decimal:
    """
    Format a currency string to decimal.

    USD example: "10,000.50" -> Decimal("10000.50").
    EUR example: "10.000,50" -> Decimal("10000.50").
    """

    if decimal_places < 0:
        decimal_places = 0
    if decimal_places == 0:
        decimal_places_exp = Decimal("1")
    elif decimal_places == 1:
        decimal_places_exp = Decimal("0.1")
    else:
        decimal_places_exp = Decimal(
            "0." + "".join(["0" if (x + 1) < decimal_places else "1" for x in range(decimal_places)])
        )

    if currency.lower() == USD.lower():
        try:
            value_prepared_for_decimal = value.replace(",", "")
            value_as_decimal = Decimal(value_prepared_for_decimal)
            value_as_decimal = value_as_decimal.quantize(Decimal(decimal_places_exp), rounding=ROUND_HALF_UP)

            return value_as_decimal
        except ValueError:
            raise ValueError(INVALID_VALUE_PROVIDED)

    elif currency.lower() == EUR.lower():
        try:
            value_prepared_for_decimal = value.replace(".", "").replace(",", ".")
            value_as_decimal = Decimal(value_prepared_for_decimal)
            value_as_decimal = value_as_decimal.quantize(Decimal(decimal_places_exp), rounding=ROUND_HALF_UP)

            return value_as_decimal
        except ValueError:
            raise ValueError(INVALID_VALUE_PROVIDED)

    raise UnknownCurrencyError(f"Unknown currency: {currency}")


def decimal_to_currency_str(value: Decimal, currency: str, decimal_places: int = 2) -> str:
    """
    Format a Decimal to currency string.

    USD example: Decimal("10000.0") -> "10,000.00".
    EUR example: Decimal("10000.0") -> "10.000,00".
    """

    if decimal_places < 0:
        decimal_places = 0

    decimal_places_format = f".{str(decimal_places)}f"
    value_as_str = f"{value:,{decimal_places_format}}"

    if currency.lower() == USD.lower():
        return value_as_str

    elif currency.lower() == EUR.lower():
        return switch_dot_and_comma(value_as_str)

    raise UnknownCurrencyError(f"Unknown currency: {currency}")


def switch_dot_and_comma(value: str) -> str:
    result_chars = list(value)
    for index, char in enumerate(result_chars):
        if char == ".":
            result_chars[index] = ","
        if char == ",":
            result_chars[index] = "."

    return "".join(result_chars)


def value1_is_less_than_or_equal_to_value2(value1: Decimal, value2: Decimal) -> bool:
    return value1 <= value2


def value1_is_less_than_value2(value1: Decimal, value2: Decimal) -> bool:
    return value1 < value2


def value_is_zero(value: Decimal) -> bool:
    return value == 0


def value_is_negative(value: Decimal) -> bool:
    return value < 0
