from tkinter import (
    Tk,
    StringVar,
    OptionMenu,
    Radiobutton,
    Button,
    Frame,
    Entry,
    Label,
    messagebox,
    TOP,
    LEFT,
    END,
    X,
    W,
    NO,
)

from stock_position_calc.calculator import Calculator, Result
from stock_position_calc.constants import (
    STRATEGY,
    STOP_TYPE,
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
from stock_position_calc.constants import USD, EUR
from stock_position_calc.utils import decimal_to_currency_str


def main() -> None:
    App().run()


class App:
    def __init__(self) -> None:
        # Root
        self.__root = Tk()
        self.__root.title("Stock Position Calculator")
        self.__root.geometry("550x685")
        self.__root.resizable(False, False)

        # Currency
        self.__currency_to_symbol_dict = {USD: "$", EUR: "€"}
        self.__current_currency_string_var = StringVar()
        self.__current_currency_string_var.set("USD")

        # Strategy
        self.__strategies_dict = {
            FIXED_RISK: self.code_to_human_readable(FIXED_RISK),
            FIXED_CASH: f"{self.code_to_human_readable(FIXED_CASH)} Amount",
        }
        self.__current_strategy_string_var = StringVar()
        self.__current_strategy_string_var.set(self.__strategies_dict[FIXED_RISK])
        self.__fixed_dollar_strategy = self.__strategies_dict[FIXED_CASH]
        self.__fixed_risk_strategy = self.__strategies_dict[FIXED_RISK]

        # Stop type
        self.__stop_types_dict = {
            TRAILING_STOP: self.code_to_human_readable(TRAILING_STOP),
            STOP_PRICE: self.code_to_human_readable(STOP_PRICE),
        }
        self.__current_stop_type_string_var = StringVar()
        self.__current_stop_type_string_var.set(self.__stop_types_dict[TRAILING_STOP])
        self.__trailing_stop_stop_type = self.__stop_types_dict[TRAILING_STOP]
        self.__stop_price_stop_type = self.__stop_types_dict[STOP_PRICE]

        # UI font
        self.__default_font_style = "Helvetica"
        self.__default_font_size = 14
        self.__default_font_weight = ""
        self.__default_button_width = 18

        # Build UI
        self.__input_entries = self.__create_input_section()
        self.__create_calculate_button()
        self.__result_string_vars = self.__create_result_section()

        # Refresh UI
        self.__reset_input_values()
        self.__reset_strategy()
        self.__reset_stop_type()

        # Result
        self.__result: Result | None = None

    def run(self) -> None:
        self.__root.mainloop()

    def __calculate(self) -> None:
        current_strategy = self.__current_strategy_string_var.get()
        current_stop_type = self.__current_stop_type_string_var.get()

        rev_strategies_dict = {v: k for k, v in self.__strategies_dict.items()}
        rev_stop_types_dict = {v: k for k, v in self.__stop_types_dict.items()}

        try:
            calculator = Calculator()
            self.__result = calculator.calculate(
                strategy=rev_strategies_dict[current_strategy],
                stop_type=rev_stop_types_dict[current_stop_type],
                funds=self.__input_entries[FUNDS].get(),
                entry_price=self.__input_entries[ENTRY_PRICE].get(),
                trailing_stop=self.__input_entries[TRAILING_STOP].get(),
                risk=self.__input_entries[RISK].get(),
                stop_price=self.__input_entries[STOP_PRICE].get(),
            )
        except Exception as e:
            self.__error_message(str(e))
            return

        self.__refresh_result()

    def __refresh_result(self) -> None:
        if not self.__result:
            return

        current_currency = self.__current_currency_string_var.get()
        current_currency_symbol = self.__currency_to_symbol_dict[current_currency]

        # Update shares
        self.__result_string_vars[SHARES].set(str(self.__result.shares))

        # Update position
        self.__result_string_vars[POSITION].set(
            f"{current_currency_symbol}{decimal_to_currency_str(value=self.__result.position, currency=current_currency)}"
        )

        # Update equity at risk
        result_equity_at_risk = self.__result.equity_at_risk
        if result_equity_at_risk is not None:
            equity_at_risk = decimal_to_currency_str(value=result_equity_at_risk, currency=current_currency)
            self.__result_string_vars[EQUITY_AT_RISK].set(f"{current_currency_symbol}{equity_at_risk}")
        else:
            self.__result_string_vars[EQUITY_AT_RISK].set("")

        # Update stop price
        result_stop_price = self.__result.stop_price
        if result_stop_price is not None:
            stop_price = decimal_to_currency_str(value=result_stop_price, currency=current_currency)
            self.__result_string_vars[STOP_PRICE].set(f"{current_currency_symbol}{stop_price}")
        else:
            self.__result_string_vars[STOP_PRICE].set("")

    def __reset_input_values(self) -> None:
        for key, value in self.__input_entries.items():
            if key in {FUNDS, ENTRY_PRICE, STOP_PRICE, RISK, TRAILING_STOP}:
                value.delete(0, END)

        for value in self.__result_string_vars.values():
            value.set("")

    def __on_selected_strategy_change(self):
        self.__result = None
        self.__reset_strategy()
        self.__reset_input_values()

    def __on_selected_currency_change(self):
        self.__refresh_result()

    def __on_selected_stop_type_change(self):
        self.__reset_stop_type()

    def __reset_strategy(self) -> None:
        if self.__current_strategy_string_var.get() == self.__strategies_dict.get(FIXED_CASH):
            self.__input_entries[RISK].delete(0, END)
            self.__input_entries[RISK].config(state="disabled")
        elif self.__current_strategy_string_var.get() == self.__strategies_dict.get(FIXED_RISK):
            self.__input_entries[RISK].config(state="normal")

    def __reset_stop_type(self) -> None:
        if self.__current_stop_type_string_var.get() == self.__stop_types_dict[TRAILING_STOP]:
            self.__input_entries[TRAILING_STOP].config(state="normal")
            self.__input_entries[STOP_PRICE].delete(0, END)
            self.__input_entries[STOP_PRICE].config(state="disabled")
        elif self.__current_stop_type_string_var.get() == self.__stop_types_dict[STOP_PRICE]:
            self.__input_entries[STOP_PRICE].config(state="normal")
            self.__input_entries[TRAILING_STOP].delete(0, END)
            self.__input_entries[TRAILING_STOP].config(state="disabled")

    def __create_input_section(self) -> dict[str, Entry]:
        """
        Create input section.

        :returns: A dict with entries.
        """

        form_entries_dict: dict[str, Entry] = {}

        form_fields_dict = {
            STRATEGY: self.code_to_human_readable(STRATEGY),
            FUNDS: self.code_to_human_readable(FUNDS),
            ENTRY_PRICE: self.code_to_human_readable(ENTRY_PRICE),
            RISK: f"{self.code_to_human_readable(RISK)} (%)",
            STOP_TYPE: self.code_to_human_readable(STOP_TYPE),
            TRAILING_STOP: f"{self.code_to_human_readable(TRAILING_STOP)} (%)",
            STOP_PRICE: self.code_to_human_readable(STOP_PRICE),
        }

        for index, (key, value) in enumerate(form_fields_dict.items()):
            row = Frame(self.__root)
            row.pack(side=TOP, fill=X, padx=50, pady=20 if index == 0 else 5)

            # All field labels
            Label(
                row,
                font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
                width=15,
                text=value,
                anchor="w",
            ).pack(side=LEFT)

            # Strategy
            if key == STRATEGY:
                Label(row, font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight)).pack(
                    side=LEFT
                )

                strategy_option_menu = OptionMenu(
                    row,
                    self.__current_strategy_string_var,
                    *self.__strategies_dict.values(),
                    command=lambda x: self.__on_selected_strategy_change()
                )
                strategy_option_menu.pack(anchor="w")
                strategy_option_menu.config(font=(self.__default_font_style, 12, self.__default_font_weight))

            # Radio buttons
            elif key == STOP_TYPE:
                for stop_type_key, stop_type_value in self.__stop_types_dict.items():
                    Radiobutton(
                        row,
                        font=(self.__default_font_style, 12, self.__default_font_weight),
                        variable=self.__current_stop_type_string_var,
                        text=stop_type_value,
                        value=stop_type_value,
                        command=lambda: self.__on_selected_stop_type_change(),
                    ).pack(anchor=W)

            # Entries
            elif key in {FUNDS, ENTRY_PRICE, STOP_PRICE, RISK, TRAILING_STOP}:
                if key in {FUNDS, ENTRY_PRICE, STOP_PRICE}:
                    Label(
                        row, font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight)
                    ).pack(side=LEFT)
                else:
                    Label(
                        row,
                        font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
                    ).pack(side=LEFT)

                entry = Entry(
                    row, font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight)
                )
                entry.pack(side=LEFT, expand=NO, fill=X)

                if key in {RISK, TRAILING_STOP}:
                    Label(
                        row,
                        font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
                        anchor="w",
                    ).pack(side=LEFT)

                form_entries_dict[key] = entry

        return form_entries_dict

    def __create_calculate_button(self) -> None:
        """
        Create calculate button.
        """

        Button(
            self.__root,
            font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
            width=self.__default_button_width,
            text="Calculate",
            command=lambda: self.__calculate(),
        ).pack(side=TOP, pady=15)

    def __create_result_section(self) -> dict[str, StringVar]:
        """
        Create result section.

        :returns: A dict with string vars.
        """

        result_string_vars_dict: dict[str, StringVar] = {}

        # Spacer
        Frame(self.__root).pack(pady=10)

        # Results top label
        results_row = Frame(self.__root)
        results_row.pack(side=TOP, fill=X, padx=50, pady=5)
        Label(results_row, font=(self.__default_font_style, self.__default_font_size, "bold"), text="Results").pack(
            side=LEFT, expand=NO, fill=X
        )

        # Spacer
        Frame(self.__root).pack(pady=1)

        # Currency
        currency_row = Frame(self.__root)
        currency_row.pack(side=TOP, fill=X, padx=50, pady=5)
        Label(
            currency_row,
            font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
            width=12,
            text="Currency",
            padx=2,
            anchor="w",
        ).pack(side=LEFT)
        currency_option_menu = OptionMenu(
            currency_row,
            self.__current_currency_string_var,
            *self.__currency_to_symbol_dict,
            command=lambda x: self.__on_selected_currency_change()
        )
        currency_option_menu.pack(anchor="w")
        currency_option_menu.config(font=(self.__default_font_style, 12, self.__default_font_weight))

        results_fields_dict = {
            SHARES: self.code_to_human_readable(SHARES),
            POSITION: self.code_to_human_readable(POSITION),
            EQUITY_AT_RISK: self.code_to_human_readable(EQUITY_AT_RISK),
            STOP_PRICE: self.code_to_human_readable(STOP_PRICE),
        }

        for key, value in results_fields_dict.items():
            row = Frame(self.__root)
            row.pack(side=TOP, fill=X, padx=50, pady=5)

            Label(
                row,
                font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
                width=12,
                text=value,
                padx=2,
                anchor="w",
            ).pack(side=LEFT)
            string_var = StringVar()
            entry = Entry(
                row,
                font=(self.__default_font_style, self.__default_font_size, self.__default_font_weight),
                textvariable=string_var,
            )
            entry.pack(side=LEFT)
            entry.config(state="readonly")

            result_string_vars_dict[key] = string_var

        return result_string_vars_dict

    @staticmethod
    def __error_message(message: str) -> None:
        messagebox.showerror("Error", message)

    @staticmethod
    def code_to_human_readable(value: str):
        return value.replace("_", " ").title()

    def __quit(self) -> None:
        self.__root.quit()
