from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

from stock_position_calc.constants import (
    FIXED_CASH,
    FIXED_RISK,
    TRAILING_STOP,
    STOP_PRICE,
    SHARES,
    EQUITY_AT_RISK,
    POSITION,
    RISK,
    FUNDS,
    ENTRY_PRICE,
)
from stock_position_calc.exceptions import StockPositionCalcException
from stock_position_calc.utils import value1_is_less_than_or_equal_to_value2, value_is_negative, value_is_zero

ENTER_NUMERIC_VALUE = "Only numeric values are allowed"
ENTRY_PRICE_NOT_ZERO = "Entry price cannot be 0"
TRAILING_STOP_NOT_ZERO = "Trailing stop cannot be 0"
ENTRY_PRICE_NO_MORE_THAN_FUNDS = "Entry price cannot be more than funds"
STOP_PRICE_LESS_THAN_ENTRY = "Stop price has to be less than entry price"
NO_NEGATIVE_NUMBERS = "Negative numbers are not allowed"
ENTER_TRAILING_STOP_VALUE = "Please enter a trailing stop value"
ENTER_STOP_PRICE_VALUE = "Please enter a stop price value"
ENTER_RISK_VALUE = "Please enter a risk value"
COULD_NOT_CALCULATE_SHARES = "Could not calculate shares"
COULD_NOT_CALCULATE_POSITION = "Could not calculate position"

PREFIX_PROVIDE_A_VALUE_FOR = "Please provide a value for {}"


class Calculator:
    def calculate(
        self,
        strategy: str,
        stop_type: str,
        funds: str,
        entry_price: str,
        risk: str | None = None,
        trailing_stop: str | None = None,
        stop_price: str | None = None,
    ) -> "Result":
        """
        :param strategy: "fixed_cash" or "fixed_risk".
        :param stop_type: "trailing_stop" or "stop_price".
        :param funds: Funds value.
        :param entry_price: Entry price value.
        :param risk: Risk value.
        :param trailing_stop: Trailing stop value.
        :param stop_price: Stop price value.
        """

        if strategy not in {FIXED_CASH, FIXED_RISK}:
            raise StockPositionCalcException(f"Unknown strategy {strategy}")
        if stop_type not in {TRAILING_STOP, STOP_PRICE}:
            raise StockPositionCalcException(f"Unknown stop type {stop_type}")

        values_as_decimal_dict, values_as_decimal_or_none_dict = self.values_to_decimal(
            funds=funds, entry_price=entry_price, risk=risk, trailing_stop=trailing_stop, stop_price=stop_price
        )
        funds_decimal = values_as_decimal_dict[FUNDS]
        entry_price_decimal = values_as_decimal_dict[ENTRY_PRICE]
        trailing_stop_decimal = values_as_decimal_or_none_dict[TRAILING_STOP]
        stop_price_decimal = values_as_decimal_or_none_dict[STOP_PRICE]
        risk_decimal = values_as_decimal_or_none_dict[RISK]

        # Set mode
        if (strategy, stop_type) == (FIXED_CASH, TRAILING_STOP):
            if not trailing_stop:
                name = TRAILING_STOP.replace("_", " ")
                raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))
            mode = FixedCashTrailingStop(
                funds=funds_decimal, entry_price=entry_price_decimal, trailing_stop=trailing_stop_decimal
            )
        elif (strategy, stop_type) == (FIXED_CASH, STOP_PRICE):
            if not stop_price:
                name = STOP_PRICE.replace("_", " ")
                raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))
            mode = FixedCashStopPrice(
                funds=funds_decimal, entry_price=entry_price_decimal, stop_price=stop_price_decimal
            )
        elif (strategy, stop_type) == (FIXED_RISK, TRAILING_STOP):
            if not risk:
                name = RISK
                raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))
            if not trailing_stop:
                name = TRAILING_STOP.replace("_", " ")
                raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))
            mode = FixedRiskTrailingStop(
                funds=funds_decimal,
                entry_price=entry_price_decimal,
                risk=risk_decimal,
                trailing_stop=trailing_stop_decimal,
            )
        elif (strategy, stop_type) == (FIXED_RISK, STOP_PRICE):
            if not risk:
                name = RISK
                raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))
            if not stop_price:
                name = STOP_PRICE.replace("_", " ")
                raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))
            mode = FixedRiskStopPrice(
                funds=funds_decimal, entry_price=entry_price_decimal, risk=risk_decimal, stop_price=stop_price_decimal
            )
        else:
            raise StockPositionCalcException("Unknown strategy or trailing stop")

        return mode.calculate()

    @staticmethod
    def values_to_decimal(
        funds: str, entry_price: str, risk: str | None, trailing_stop: str | None, stop_price: str | None
    ) -> tuple[dict[str, Decimal], dict[str, Decimal | None]]:
        prefix_invalid_value_provided_for = "Invalid value provided for {}"

        values_as_decimal_dict: dict[str, Decimal] = {}
        values_as_decimal_or_none_dict: dict[str, Decimal | None] = {}

        values_as_str_dict: dict[str, str | None] = {
            FUNDS: funds,
            ENTRY_PRICE: entry_price,
            RISK: risk,
            TRAILING_STOP: trailing_stop,
            STOP_PRICE: stop_price,
        }

        for key, value in values_as_str_dict.items():
            name = key.replace("_", " ")
            name = name.title()
            keys_none_not_allowed = {FUNDS, ENTRY_PRICE}

            if key in keys_none_not_allowed:
                if not value:
                    raise StockPositionCalcException(PREFIX_PROVIDE_A_VALUE_FOR.format(name))

            if not value:
                values_as_decimal_or_none_dict[key] = None
                continue

            value_parsed_for_decimal = value.replace(",", ".")
            if value_parsed_for_decimal.count(".") > 1:
                raise StockPositionCalcException(prefix_invalid_value_provided_for.format(name))

            try:
                if key in keys_none_not_allowed:
                    values_as_decimal_dict[key] = Decimal(value_parsed_for_decimal)
                else:
                    values_as_decimal_or_none_dict[key] = Decimal(value_parsed_for_decimal)
            except InvalidOperation:
                raise StockPositionCalcException(prefix_invalid_value_provided_for.format(name))

        return values_as_decimal_dict, values_as_decimal_or_none_dict


@dataclass
class Result:
    shares: int
    position: Decimal
    equity_at_risk: Decimal | None
    stop_price: Decimal | None

    def to_dict(self) -> dict[str, int | Decimal | None]:
        return {
            SHARES: self.shares,
            POSITION: self.position,
            EQUITY_AT_RISK: self.equity_at_risk,
            STOP_PRICE: self.stop_price,
        }


class Mode(ABC):
    def __init__(
        self,
        strategy: str,
        stop_type: str,
        funds: Decimal,
        entry_price: Decimal,
        risk: Decimal | None = None,
        trailing_stop: Decimal | None = None,
        stop_price: Decimal | None = None,
    ) -> None:
        self.__strategy = strategy
        self.__stop_type = stop_type
        self._funds = funds
        self._entry_price = entry_price
        self._risk = risk
        self._trailing_stop = trailing_stop
        self._stop_price = stop_price

    @property
    def strategy(self) -> str:
        return self.__strategy

    @property
    def stop_type(self) -> str:
        return self.__stop_type

    @property
    def funds(self) -> Decimal:
        return self._funds

    @property
    def entry_price(self) -> Decimal:
        return self._entry_price

    @property
    def risk(self) -> Decimal | None:
        return self._risk

    @property
    def trailing_stop(self) -> Decimal | None:
        return self._trailing_stop

    @abstractmethod
    def calc_shares(self) -> int:
        pass

    @abstractmethod
    def calc_position(self) -> Decimal:
        pass

    @abstractmethod
    def calc_equity_at_risk(self) -> Decimal | None:
        pass

    @abstractmethod
    def calc_stop_price(self) -> Decimal | None:
        pass

    @abstractmethod
    def _validate_input_values(self, *args: Any, **kwargs: Any) -> None:
        pass

    def calculate(self) -> Result:
        return Result(
            shares=self.calc_shares(),
            stop_price=self.calc_stop_price(),
            equity_at_risk=self.calc_equity_at_risk(),
            position=self.calc_position(),
        )


class FixedCashTrailingStop(Mode):
    """
    Fixed Cash and Trailing Stop.

    Strategy: Fixed Cash Amount.
    Stop type: Trailing stop.
    """

    def __init__(self, funds, entry_price, trailing_stop):
        if not trailing_stop:
            raise StockPositionCalcException(ENTER_TRAILING_STOP_VALUE)

        self._validate_input_values(funds=funds, entry_price=entry_price, trailing_stop=trailing_stop)

        super().__init__(
            strategy=FIXED_CASH,
            stop_type=TRAILING_STOP,
            funds=funds,
            entry_price=entry_price,
            trailing_stop=trailing_stop,
        )

    def calc_shares(self) -> int:
        return int(self.funds / self.entry_price)

    def calc_position(self) -> Decimal:
        shares = self.calc_shares()
        return shares * self.entry_price

    def calc_equity_at_risk(self) -> Decimal | None:
        return None

    def calc_stop_price(self) -> Decimal | None:
        trailing_stop = self._trailing_stop
        if trailing_stop is not None:
            return self.entry_price * ((100 - trailing_stop) / 100)

        return None

    def _validate_input_values(self, funds: Decimal, entry_price: Decimal, trailing_stop: Decimal) -> None:
        if value_is_zero(entry_price):
            raise ValueError(ENTRY_PRICE_NOT_ZERO)
        if not value1_is_less_than_or_equal_to_value2(entry_price, funds):
            raise ValueError(ENTRY_PRICE_NO_MORE_THAN_FUNDS)
        if value_is_negative(trailing_stop):
            raise ValueError(NO_NEGATIVE_NUMBERS)
        if value_is_zero(trailing_stop):
            raise ValueError(TRAILING_STOP_NOT_ZERO)


class FixedCashStopPrice(Mode):
    """
    Fixed Cash and Stop Price.

    Strategy: Fixed Cash Amount.
    Stop type: Stop price.
    """

    def __init__(self, funds, entry_price, stop_price):
        if not stop_price:
            raise StockPositionCalcException(ENTER_STOP_PRICE_VALUE)

        self._validate_input_values(funds=funds, entry_price=entry_price, stop_price=stop_price)

        super().__init__(
            strategy=FIXED_CASH,
            stop_type=STOP_PRICE,
            funds=funds,
            entry_price=entry_price,
            stop_price=stop_price,
        )

    def calc_shares(self) -> int:
        return int(self.funds / self.entry_price)

    def calc_position(self) -> Decimal:
        shares = self.calc_shares()
        return shares * self.entry_price

    def calc_equity_at_risk(self) -> Decimal | None:
        return None

    def calc_stop_price(self) -> Decimal | None:
        return self._stop_price

    def _validate_input_values(self, funds: Decimal, entry_price: Decimal, stop_price: Decimal) -> None:
        if value_is_zero(entry_price):
            raise ValueError(ENTRY_PRICE_NOT_ZERO)
        if not value1_is_less_than_or_equal_to_value2(entry_price, funds):
            raise ValueError(ENTRY_PRICE_NO_MORE_THAN_FUNDS)
        if value1_is_less_than_or_equal_to_value2(entry_price, stop_price):
            raise ValueError(STOP_PRICE_LESS_THAN_ENTRY)
        if value_is_negative(stop_price):
            raise ValueError(NO_NEGATIVE_NUMBERS)


class FixedRiskTrailingStop(Mode):
    """
    Fixed Risk and Trailing Stop.

    Strategy: Fixed Risk.
    Stop type: Trailing stop.
    """

    def __init__(self, funds, entry_price, risk, trailing_stop):
        if not risk:
            raise StockPositionCalcException(ENTER_RISK_VALUE)
        if not trailing_stop:
            raise StockPositionCalcException(ENTER_TRAILING_STOP_VALUE)

        self._validate_input_values(funds=funds, entry_price=entry_price, risk=risk, trailing_stop=trailing_stop)

        super().__init__(
            strategy=FIXED_RISK,
            stop_type=TRAILING_STOP,
            funds=funds,
            entry_price=entry_price,
            risk=risk,
            trailing_stop=trailing_stop,
        )

    def calc_shares(self) -> int:
        equity_at_risk = self.calc_equity_at_risk()
        stop_price = self.calc_stop_price()
        if equity_at_risk is not None and stop_price is not None:
            return int(equity_at_risk / (self.entry_price - stop_price))

        raise StockPositionCalcException(COULD_NOT_CALCULATE_SHARES)

    def calc_position(self) -> Decimal:
        shares = self.calc_shares()
        return shares * self.entry_price

    def calc_equity_at_risk(self) -> Decimal | None:
        risk = self.risk
        if risk is not None:
            return self.funds * (risk / 100)

        return None

    def calc_stop_price(self) -> Decimal | None:
        trailing_stop = self.trailing_stop
        if trailing_stop is not None:
            return self.entry_price * ((100 - trailing_stop) / 100)

        return None

    def _validate_input_values(
        self, funds: Decimal, entry_price: Decimal, risk: Decimal, trailing_stop: Decimal
    ) -> None:
        if value_is_zero(entry_price):
            raise ValueError(ENTRY_PRICE_NOT_ZERO)
        if not value1_is_less_than_or_equal_to_value2(entry_price, funds):
            raise ValueError(ENTRY_PRICE_NO_MORE_THAN_FUNDS)
        if value_is_negative(risk) or value_is_negative(trailing_stop):
            raise ValueError(NO_NEGATIVE_NUMBERS)
        if value_is_zero(trailing_stop):
            raise ValueError(TRAILING_STOP_NOT_ZERO)


class FixedRiskStopPrice(Mode):
    """
    Fixed Risk and Stop Price.

    Strategy: Fixed Risk.
    Stop type: Stop price.
    """

    def __init__(self, funds, entry_price, risk, stop_price):
        if not risk:
            raise StockPositionCalcException(ENTER_RISK_VALUE)
        if not stop_price:
            raise StockPositionCalcException(ENTER_STOP_PRICE_VALUE)

        self._validate_input_values(funds=funds, entry_price=entry_price, risk=risk, stop_price=stop_price)

        super().__init__(
            strategy=FIXED_RISK,
            stop_type=STOP_PRICE,
            funds=funds,
            entry_price=entry_price,
            risk=risk,
            stop_price=stop_price,
        )

    def calc_shares(self) -> int:
        equity_at_risk = self.calc_equity_at_risk()
        stop_price = self.calc_stop_price()
        if equity_at_risk is not None and stop_price is not None:
            return int(equity_at_risk / (self.entry_price - stop_price))

        raise StockPositionCalcException(COULD_NOT_CALCULATE_SHARES)

    def calc_position(self) -> Decimal:
        shares = self.calc_shares()
        return shares * self.entry_price

    def calc_equity_at_risk(self) -> Decimal | None:
        risk = self.risk
        if risk is not None:
            return self.funds * (risk / 100)

        return None

    def calc_stop_price(self) -> Decimal | None:
        return self._stop_price

    def _validate_input_values(self, funds: Decimal, entry_price: Decimal, risk: Decimal, stop_price: Decimal) -> None:
        if value_is_zero(entry_price):
            raise ValueError(ENTRY_PRICE_NOT_ZERO)
        if not value1_is_less_than_or_equal_to_value2(entry_price, funds):
            raise ValueError(ENTRY_PRICE_NO_MORE_THAN_FUNDS)
        if value1_is_less_than_or_equal_to_value2(entry_price, stop_price):
            raise ValueError(STOP_PRICE_LESS_THAN_ENTRY)
        if value_is_negative(risk) or value_is_negative(stop_price):
            raise ValueError(NO_NEGATIVE_NUMBERS)
