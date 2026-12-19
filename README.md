# Stock Position Calculator

[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/stock-position-calc?color=blue)](https://pypi.python.org/pypi/stock-position-calc)
[![PyPI](https://img.shields.io/pypi/v/stock-position-calc?color=blue)](https://pypi.python.org/pypi/stock-position-calc)
[![PyPI - License](https://img.shields.io/pypi/l/stock-position-calc)](https://pypi.python.org/pypi/stock-position-calc)

[![tests](https://github.com/zaironjacobs/stock-position-calc/actions/workflows/test.yaml/badge.svg)](https://github.com/zaironjacobs/stock-position-calc/actions/workflows/test.yaml)

A simple program to manage risk and calculate the right amount of shares to buy.

## 1. Install

```bash
pip install stock-position-calc
```

## 2. Launch GUI

### 2.1 Install Tkinter

Install tkinter package on Ubuntu:

```bash
sudo apt install python3-tk
```

Install tkinter package on Fedora:

```bash
sudo dnf install python3-tkinter
```

### 2.2 Launch

```bash
stock-position-calc
```

<img src="https://i.imgur.com/j9jCIxk.png" alt="" width="450">

## 3. Import package

```python
from stock_position_calc import Calculator

result1 = Calculator().calculate(
    strategy="fixed_cash",
    stop_type="trailing_stop",
    funds="30000",
    entry_price="50",
    trailing_stop="8",
)
print(result1)
# Result(shares=600, position=Decimal('30000'), equity_at_risk=None, stop_price=Decimal('46.00'))

result2 = Calculator().calculate(
    strategy="fixed_cash",
    stop_type="stop_price",
    funds="50000",
    entry_price="300",
    stop_price="285",
)
print(result2)
# Result(shares=166, position=Decimal('49800'), equity_at_risk=None, stop_price=Decimal('285'))

result3 = Calculator().calculate(
    strategy="fixed_risk",
    stop_type="trailing_stop",
    funds="70000",
    entry_price="175",
    risk="2",
    trailing_stop="10",
)
print(result3)
# Result(shares=80, position=Decimal('14000'), equity_at_risk=Decimal('1400.00'), stop_price=Decimal('157.5'))

result4 = Calculator().calculate(
    strategy="fixed_risk",
    stop_type="stop_price",
    funds="80000",
    entry_price="225",
    risk="2",
    stop_price="200",
)
print(result4)
# Result(shares=64, position=Decimal('14400'), equity_at_risk=Decimal('1600.00'), stop_price=Decimal('200'))
```

## 4. Strategies

### Fixed Cash Amount

Will calculate the number of shares solely based on the amount you want to invest in a trade.
Example: You have `$10,000` to invest in a stock, and you would like to buy shares of that stock when the price falls
down to `$20`. The amount of shares you will buy will be **500** `($10,000 / $20)`.

### Fixed Risk

Will calculate the number of shares based on how much you are willing to risk.
Example: You have an account size of `$10,000`, and you would like to buy shares of a stock when the price falls down
to `$20`. You decide on a stop loss of 15% `($17)` and you want to risk only 1% `($100)` of your account size.
The amount of shares you will buy will be **33** `($100 / ($20 - $17))`.
