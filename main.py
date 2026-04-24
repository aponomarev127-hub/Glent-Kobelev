import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

API_KEY = "YOUR_API_KEY"
BASE_URL = "https://v6.exchangerate-api.com/v6/"
FILE_NAME = "history.json"


class CurrencyConverter:
    def __init__(self, window):
        self.window = window
        self.window.title("Currency Converter")
        self.window.geometry("900x600")

        self.currencies = [
            "USD", "EUR", "GBP", "RUB",
            "KZT", "JPY", "CNY", "TRY"
        ]

        self.history = []

        self.create_widgets()
        self.load_history()

    def create_widgets(self):
        top = tk.Frame(self.window)
        top.pack(pady=15)

        tk.Label(top, text="Из").grid(row=0, column=0, padx=5)

        self.from_box = ttk.Combobox(
            top,
            values=self.currencies,
            state="readonly",
            width=10
        )
        self.from_box.grid(row=0, column=1, padx=5)
        self.from_box.current(0)

        tk.Label(top, text="В").grid(row=0, column=2, padx=5)

        self.to_box = ttk.Combobox(
            top,
            values=self.currencies,
            state="readonly",
            width=10
        )
        self.to_box.grid(row=0, column=3, padx=5)
        self.to_box.current(1)

        tk.Label(top, text="Сумма").grid(row=0, column=4, padx=5)

        self.amount_entry = tk.Entry(top, width=15)
        self.amount_entry.grid(row=0, column=5, padx=5)

        tk.Button(
            top,
            text="Конвертировать",
            command=self.convert_currency
        ).grid(row=0, column=6, padx=10)

        self.result_label = tk.Label(
            self.window,
            text="Введите сумму для конвертации",
            font=("Arial", 14)
        )
        self.result_label.pack(pady=10)

        self.tree = ttk.Treeview(
            self.window,
            columns=("date", "from", "to", "amount", "result"),
            show="headings",
            height=20
        )

        self.tree.heading("date", text="Дата")
        self.tree.heading("from", text="Из")
        self.tree.heading("to", text="В")
        self.tree.heading("amount", text="Сумма")
        self.tree.heading("result", text="Результат")

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Button(
            self.window,
            text="Сохранить историю",
            command=self.save_history
        ).pack(pady=5)

    def get_rates(self, base):
        url = BASE_URL + API_KEY + "/latest/" + base

        try:
            response = requests.get(url)
            data = response.json()

            if data["result"] == "success":
                return data["conversion_rates"]
            else:
                return None

        except:
            return None

    def convert_currency(self):
        try:
            amount = float(self.amount_entry.get())

            if amount <= 0:
                raise ValueError

        except:
            messagebox.showerror(
                "Ошибка",
                "Сумма должна быть положительным числом"
            )
            return

        from_currency = self.from_box.get()
        to_currency = self.to_box.get()

        rates = self.get_rates(from_currency)

        if rates is None:
            messagebox.showerror(
                "Ошибка",
                "Не удалось получить курс валют"
            )
            return

        rate = rates[to_currency]
        result = round(amount * rate, 2)

        text = (
            str(amount) + " " +
            from_currency + " = " +
            str(result) + " " +
            to_currency
        )

        self.result_label.config(text=text)

        row = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "from": from_currency,
            "to": to_currency,
            "amount": amount,
            "result": result
        }

        self.history.append(row)

        self.show_history()
        self.save_history()

    def show_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in self.history:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["date"],
                    row["from"],
                    row["to"],
                    row["amount"],
                    row["result"]
                )
            )

    def save_history(self):
        with open(
            FILE_NAME,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.history,
                file,
                ensure_ascii=False,
                indent=4
            )

    def load_history(self):
        if os.path.exists(FILE_NAME):
            with open(
                FILE_NAME,
                "r",
                encoding="utf-8"
            ) as file:

                self.history = json.load(file)

        self.show_history()


window = tk.Tk()
app = CurrencyConverter(window)
window.mainloop()
