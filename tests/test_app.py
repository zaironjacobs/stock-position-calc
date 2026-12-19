from decimal import Decimal

from stock_position_calc import Calculator


class TestApp:
    def test_fixed_cash_trailing_stop(self):
        result = Calculator().calculate(
            strategy="fixed_cash",
            stop_type="trailing_stop",
            funds="30000",
            entry_price="122.57",
            trailing_stop="8",
        )

        shares = result.shares
        position = result.position
        equity_at_risk = result.equity_at_risk
        stop_price = result.stop_price

        actual = [
            shares,
            round(position, 2) if position else None,
            equity_at_risk,
            round(stop_price, 2) if stop_price else None,
        ]
        expected = [244, Decimal("29907.08"), None, Decimal("112.76")]

        assert actual == expected

    def test_fixed_cash_stop_price(self):
        result = Calculator().calculate(
            strategy="fixed_cash",
            stop_type="stop_price",
            funds="50000",
            entry_price="324.78",
            stop_price="311.11",
        )

        shares = result.shares
        position = result.position
        equity_at_risk = result.equity_at_risk
        stop_price = result.stop_price

        actual = [
            shares,
            round(position, 2) if position else None,
            equity_at_risk,
            round(stop_price, 2) if stop_price else None,
        ]
        expected = [153, Decimal("49691.34"), None, Decimal("311.11")]

        assert actual == expected

    def test_fixed_risk_trailing_stop(self):
        result = Calculator().calculate(
            strategy="fixed_risk",
            stop_type="trailing_stop",
            funds="120000",
            entry_price="179.77",
            risk="2",
            trailing_stop="10",
        )

        shares = result.shares
        position = result.position
        equity_at_risk = result.equity_at_risk
        stop_price = result.stop_price

        actual = [
            shares,
            round(position, 2) if position else None,
            round(equity_at_risk, 2) if equity_at_risk else None,
            round(stop_price, 2) if stop_price else None,
        ]
        expected = [133, Decimal("23909.41"), Decimal("2400.0"), Decimal("161.79")]

        assert actual == expected

    def test_fixed_risk_stop_price(self):
        result = Calculator().calculate(
            strategy="fixed_risk",
            stop_type="stop_price",
            funds="80000",
            entry_price="224.99",
            risk="2",
            stop_price="150.68",
        )

        shares = result.shares
        position = result.position
        equity_at_risk = result.equity_at_risk
        stop_price = result.stop_price

        actual = [
            shares,
            round(position, 2) if position else None,
            round(equity_at_risk, 2) if equity_at_risk else None,
            round(stop_price, 2) if stop_price else None,
        ]
        expected = [21, Decimal("4724.79"), Decimal("1600"), Decimal("150.68")]

        assert actual == expected
