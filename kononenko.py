import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker v1.0")
        self.root.geometry("700x550")
        
        self.expenses = self.load_data()
        self.setup_ui()

    def setup_ui(self):
        # --- ФОРМА ВВОДА ---
        frame_input = tk.LabelFrame(self.root, text="Новая запись", padx=10, pady=10)
        frame_input.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_input, text="Сумма:").grid(row=0, column=0)
        self.entry_amount = tk.Entry(frame_input)
        self.entry_amount.grid(row=0, column=1, padx=5)

        tk.Label(frame_input, text="Категория:").grid(row=0, column=2)
        self.combo_category = ttk.Combobox(frame_input, values=["Еда", "Транспорт", "Развлечения", "Связь", "Прочее"])
        self.combo_category.grid(row=0, column=3, padx=5)

        tk.Label(frame_input, text="Дата (ГГГГ-ММ-ДД):").grid(row=1, column=0)
        self.entry_date = tk.Entry(frame_input)
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_date.grid(row=1, column=1, pady=5)

        btn_add = tk.Button(frame_input, text="Добавить расход", command=self.add_expense, bg="#4CAF50", fg="white")
        btn_add.grid(row=1, column=2, columnspan=2, sticky="we", padx=5)

        # --- ФИЛЬТРЫ И ПЕРИОД ---
        frame_filter = tk.LabelFrame(self.root, text="Фильтрация и период", padx=10, pady=10)
        frame_filter.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_filter, text="С:").grid(row=0, column=0)
        self.date_from = tk.Entry(frame_filter, width=12)
        self.date_from.insert(0, "2023-01-01")
        self.date_from.grid(row=0, column=1)

        tk.Label(frame_filter, text="По:").grid(row=0, column=2)
        self.date_to = tk.Entry(frame_filter, width=12)
        self.date_to.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_to.grid(row=0, column=3)

        tk.Label(frame_filter, text="Категория:").grid(row=0, column=4)
        self.filter_cat = ttk.Combobox(frame_filter, values=["Все", "Еда", "Транспорт", "Развлечения", "Связь", "Прочее"], width=12)
        self.filter_cat.set("Все")
        self.filter_cat.grid(row=0, column=5, padx=5)

        btn_apply = tk.Button(frame_filter, text="Применить", command=self.update_table)
        btn_apply.grid(row=0, column=6, padx=5)

        # --- ТАБЛИЦА ---
        self.tree = ttk.Treeview(self.root, columns=("Сумма", "Категория", "Дата"), show="headings")
        self.tree.heading("Сумма", text="Сумма")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Дата", text="Дата")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # --- ИТОГО ---
        self.label_total = tk.Label(self.root, text="Итого за период: 0", font=("Arial", 12, "bold"))
        self.label_total.pack(pady=10)
        
        self.update_table()

    def add_expense(self):
        try:
            amount = float(self.entry_amount.get())
            if amount <= 0: raise ValueError
            date_val = datetime.strptime(self.entry_date.get(), "%Y-%m-%d")
            category = self.combo_category.get()
            if not category: raise IndexError
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть > 0, дата в формате ГГГГ-ММ-ДД")
            return
        except IndexError:
            messagebox.showwarning("Внимание", "Выберите категорию")
            return

        self.expenses.append({
            "amount": amount,
            "category": category,
            "date": self.entry_date.get()
        })
        self.save_data()
        self.update_table()
        self.entry_amount.delete(0, tk.END)

    def update_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        total = 0
        cat_filter = self.filter_cat.get()
        try:
            start_d = datetime.strptime(self.date_from.get(), "%Y-%m-%d")
            end_d = datetime.strptime(self.date_to.get(), "%Y-%m-%d")
        except:
            messagebox.showerror("Ошибка", "Неверный формат даты в фильтре")
            return

        for exp in self.expenses:
            exp_date = datetime.strptime(exp["date"], "%Y-%m-%d")
            category_match = (cat_filter == "Все" or exp["category"] == cat_filter)
            date_match = (start_d <= exp_date <= end_d)

            if category_match and date_match:
                self.tree.insert("", "end", values=(f"{exp['amount']:.2f}", exp["category"], exp["date"]))
                total += exp["amount"]
        
        self.label_total.config(text=f"Итого за период: {total:.2f}")

    def save_data(self):
        with open("expenses.json", "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)

    def load_data(self):
        try:
            with open("expenses.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except: return []

if __name__ == "__main__":
    root = tk.Tk()
    ExpenseTracker(root)
    root.mainloop()
