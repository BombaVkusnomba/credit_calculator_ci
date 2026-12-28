import tkinter as tk
from tkinter import ttk
from db import init_db, save_rate, get_saved_rate
from api import fetch_rates


class CurrencyConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Калькулятор кредита")
        self.geometry("420x600")
        init_db()
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Сумма кредита").pack(anchor="w", padx=10)
        self.loan_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.loan_var).pack(fill="x", padx=10)

        tk.Label(self, text="Срок кредита (мес)").pack(anchor="w", padx=10)
        self.loan_time_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.loan_time_var).pack(fill="x", padx=10)

        tk.Label(self, text="Процентная ставка (%)").pack(anchor="w", padx=10)
        self.annual_interest_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.annual_interest_var).pack(fill="x", padx=10)

        ttk.Button(self, text="Рассчитать", command=self.calculate_loan).pack(pady=10)

        self.monthly_label = tk.Label(self, text="Ежемесячный платёж: 0 RUB")
        self.monthly_label.pack()
        self.loan_sum_label = tk.Label(self, text="Сумма всех платежей: 0 RUB")
        self.loan_sum_label.pack()
        self.interest_label = tk.Label(self, text="Начисленные проценты: 0 RUB")
        self.interest_label.pack()

        self.base_var = tk.StringVar(value="RUB")
        tk.Label(self, text="Базовая валюта").pack(anchor="w", padx=10)
        tk.Label(self, textvariable=self.base_var).pack(anchor="w", padx=10)

        tk.Label(self, text="Целевая валюта").pack(anchor="w", padx=10)
        self.target_var = tk.StringVar()
        self.target_entry = ttk.Combobox(
            self, textvariable=self.target_var, values=["USD", "EUR", "CNY", "GBP"]
        )
        self.target_entry.pack(fill="x", padx=10)

        ttk.Button(self, text="Конвертировать", command=self.convert).pack(pady=10)

        self.result_label = tk.Label(self, text="")
        self.result_label.pack()

        ttk.Button(self, text="Обновить курсы", command=self.update_db).pack(pady=10)

        self.log_text = tk.Text(self, height=6)
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)

    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)

    def is_loan_invalid(self, value, message):
        try:
            v = float(value)
            if v <= 0:
                self.log(message)
                return True
            return False
        except ValueError:
            self.log(message)
            return True

    def calculate_loan(self):
        if self.is_loan_invalid(self.loan_var.get(), "Сумма должна быть больше 0"):
            return
        if self.is_loan_invalid(self.loan_time_var.get(), "Срок должен быть больше 0"):
            return
        if self.is_loan_invalid(
            self.annual_interest_var.get(), "Ставка должна быть больше 0"
        ):
            return

        P = float(self.loan_var.get())
        n = int(float(self.loan_time_var.get()))
        rate = float(self.annual_interest_var.get()) / 100 / 12

        monthly = P * rate * (1 + rate) ** n / ((1 + rate) ** n - 1)
        total = monthly * n
        interest = total - P

        self.monthly_label.config(text=f"Ежемесячный платёж: {monthly:.2f} RUB")
        self.loan_sum_label.config(text=f"Сумма всех платежей: {total:.2f} RUB")
        self.interest_label.config(text=f"Начисленные проценты: {interest:.2f} RUB")

    def convert(self):
        target = self.target_var.get().strip().upper()
        if not target:
            self.log("Выберите валюту")
            return
        rate = get_saved_rate(target)
        if rate is None:
            self.log(f"Курс для {target} не найден. Обновите курсы.")
            return
        try:
            monthly = float(self.monthly_label.cget("text").split(":")[1].split()[0])
        except Exception:
            self.log("Сначала рассчитайте кредит")
            return
        converted = monthly / rate
        self.result_label.config(text=f"{converted:.2f} {target}")
        self.log(f"Конвертация: {monthly:.2f} RUB -> {converted:.2f} {target}")

    def update_db(self):
        data = fetch_rates()
        if not data:
            self.log("Не удалось получить курсы")
            return
        idx = 1
        for code, info in data.items():
            rate = info.get("Value")
            if rate:
                save_rate(idx, code, rate)
                idx += 1
        self.log("Курсы обновлены")


if __name__ == "__main__":
    app = CurrencyConverterApp()
    app.mainloop()
