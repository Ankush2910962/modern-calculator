import sys
import json
import urllib.request
import tkinter as tk
from tkinter import ttk, messagebox

# Offline fallback exchange rates (Base: USD)
OFFLINE_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "INR": 83.5,
    "GBP": 0.79,
    "JPY": 155.0,
    "AED": 3.67,
    "CAD": 1.37,
    "AUD": 1.52
}

class ModernCalcApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("OmniCalc - GUI")
        self.geometry("380x560")
        self.resizable(False, False)
        self.configure(bg="#111827")

        self.current_expr = ""
        self.rates = OFFLINE_RATES
        self.is_live = False

        self.setup_ui()
        self.fetch_rates_async()

    def fetch_rates_async(self):
        """Fetch live exchange rates in the background."""
        url = "https://api.frankfurter.dev/v1/latest?base=USD"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=3) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode())
                    self.rates = {**data.get("rates", {}), "USD": 1.0}
                    self.is_live = True
                    self.status_lbl.config(text="● Live Rates Connected", fg="#10b981")
        except Exception:
            self.status_lbl.config(text="● Offline Mode (Cached Rates)", fg="#f59e0b")

    def setup_ui(self):
        # Header / Mode Tabs
        header = tk.Frame(self, bg="#111827", pady=10)
        header.pack(fill="x")

        self.status_lbl = tk.Label(header, text="● Fetching Rates...", bg="#111827", fg="#9ca3af", font=("Arial", 9))
        self.status_lbl.pack()

        # Display Area
        disp_frame = tk.Frame(self, bg="#1f2937", padx=15, pady=12, highlightbackground="#374151", highlightthickness=1)
        disp_frame.pack(fill="x", padx=15, pady=5)

        self.sub_display = tk.Label(disp_frame, text="", bg="#1f2937", fg="#9ca3af", font=("Consolas", 10), anchor="e")
        self.sub_display.pack(fill="x")

        self.main_display = tk.Label(disp_frame, text="0", bg="#1f2937", fg="#f9fafb", font=("Consolas", 22, "bold"), anchor="e")
        self.main_display.pack(fill="x", pady=(4, 0))

        # Currency Selection Bar
        curr_frame = tk.Frame(self, bg="#111827", pady=6)
        curr_frame.pack(fill="x", padx=15)

        currencies = ["INR", "USD", "EUR", "GBP", "JPY", "AED", "CAD", "AUD"]

        self.from_curr = ttk.Combobox(curr_frame, values=currencies, width=6, state="readonly")
        self.from_curr.set("INR")
        self.from_curr.pack(side="left")

        swap_btn = tk.Button(curr_frame, text="⇄", command=self.swap_currencies, bg="#374151", fg="white", bd=0, padx=6, relief="flat", cursor="hand2")
        swap_btn.pack(side="left", padx=8)

        self.to_curr = ttk.Combobox(curr_frame, values=currencies, width=6, state="readonly")
        self.to_curr.set("USD")
        self.to_curr.pack(side="left")

        conv_btn = tk.Button(curr_frame, text="Convert", command=self.convert_currency, bg="#2563eb", fg="white", font=("Arial", 9, "bold"), bd=0, padx=10, pady=2, relief="flat", cursor="hand2")
        conv_btn.pack(side="right")

        # Keypad Grid
        btn_frame = tk.Frame(self, bg="#111827", padx=15, pady=10)
        btn_frame.pack(fill="both", expand=True)

        buttons = [
            ("AC", "#ef4444", self.clear), ("⌫", "#374151", self.backspace), ("%", "#374151", self.percent), ("÷", "#f59e0b", lambda: self.append_op("/")),
            ("7", "#1f2937", lambda: self.append_num("7")), ("8", "#1f2937", lambda: self.append_num("8")), ("9", "#1f2937", lambda: self.append_num("9")), ("×", "#f59e0b", lambda: self.append_op("*")),
            ("4", "#1f2937", lambda: self.append_num("4")), ("5", "#1f2937", lambda: self.append_num("5")), ("6", "#1f2937", lambda: self.append_num("6")), ("−", "#f59e0b", lambda: self.append_op("-")),
            ("1", "#1f2937", lambda: self.append_num("1")), ("2", "#1f2937", lambda: self.append_num("2")), ("3", "#1f2937", lambda: self.append_num("3")), ("+", "#f59e0b", lambda: self.append_op("+")),
            ("0", "#1f2937", lambda: self.append_num("0")), (".", "#1f2937", lambda: self.append_num(".")), ("=", "#10b981", self.calculate)
        ]

        for i in range(5):
            btn_frame.rowconfigure(i, weight=1)
        for j in range(4):
            btn_frame.columnconfigure(j, weight=1)

        row, col = 0, 0
        for text, color, cmd in buttons:
            colspan = 2 if text == "0" else 1
            b = tk.Button(btn_frame, text=text, bg=color, fg="white", font=("Arial", 13, "bold"), bd=0, relief="flat", cursor="hand2", command=cmd)
            b.grid(row=row, column=col, columnspan=colspan, sticky="nsew", padx=3, pady=3)
            col += colspan
            if col >= 4:
                col = 0
                row += 1

    def append_num(self, val):
        if self.current_expr == "0" and val != ".":
            self.current_expr = val
        else:
            self.current_expr += val
        self.main_display.config(text=self.current_expr)

    def append_op(self, op):
        if self.current_expr and self.current_expr[-1] not in "+-*/":
            self.current_expr += op
            self.main_display.config(text=self.current_expr)

    def clear(self):
        self.current_expr = ""
        self.sub_display.config(text="")
        self.main_display.config(text="0")

    def backspace(self):
        self.current_expr = self.current_expr[:-1]
        self.main_display.config(text=self.current_expr if self.current_expr else "0")

    def percent(self):
        try:
            val = float(self.current_expr)
            self.current_expr = str(val / 100)
            self.main_display.config(text=self.current_expr)
        except ValueError:
            pass

    def calculate(self):
        try:
            res = eval(self.current_expr, {"__builtins__": None}, {})
            self.sub_display.config(text=f"{self.current_expr} =")
            self.main_display.config(text=f"{res:g}")
            self.current_expr = str(res)
        except Exception:
            self.main_display.config(text="Error")
            self.current_expr = ""

    def swap_currencies(self):
        f, t = self.from_curr.get(), self.to_curr.get()
        self.from_curr.set(t)
        self.to_curr.set(f)

    def convert_currency(self):
        try:
            amount = float(self.current_expr or "0")
            from_c = self.from_curr.get()
            to_c = self.to_curr.get()

            f_rate = self.rates.get(from_c, 1.0)
            t_rate = self.rates.get(to_c, 1.0)

            converted = (amount / f_rate) * t_rate
            self.sub_display.config(text=f"{amount} {from_c} =")
            self.main_display.config(text=f"{converted:,.2f} {to_c}")
            self.current_expr = str(round(converted, 2))
        except ValueError:
            messagebox.showwarning("Input Error", "Enter a valid amount first using the keypad.")

if __name__ == "__main__":
    app = ModernCalcApp()
    app.mainloop()