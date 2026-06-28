import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime
import matplotlib.pyplot as plt


class Transaction:
    def __init__(self, amount, category, date):
        self.amount = amount
        self.category = category
        self.date = date

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "amount": self.amount,
            "category": self.category,
            "date": self.date
        }


# INHERITANCE

class Income(Transaction):
    pass


class Expense(Transaction):
    pass


# MANAGER CLASS

class FinanceManager:
    def __init__(self):
        self.transactions = []

    def add_transaction(self, transaction):
        self.transactions.append(transaction)

    def get_balance(self):
        balance = 0

        for transaction in self.transactions:
            if isinstance(transaction, Income):
                balance += transaction.amount
            else:
                balance -= transaction.amount

        return balance

    def save_to_file(self):
        data = [t.to_dict() for t in self.transactions]

        with open("finance_data.json", "w") as file:
            json.dump(data, file, indent=4)

    def load_from_file(self):
        try:
            with open("finance_data.json", "r") as file:
                data = json.load(file)

            self.transactions.clear()

            for item in data:
                if item["type"] == "Income":
                    transaction = Income(
                        item["amount"],
                        item["category"],
                        item["date"]
                    )
                else:
                    transaction = Expense(
                        item["amount"],
                        item["category"],
                        item["date"]
                    )

                self.transactions.append(transaction)

        except FileNotFoundError:
            pass

    def get_expense_summary(self):
        summary = {}

        for transaction in self.transactions:
            if isinstance(transaction, Expense):
                category = transaction.category

                if category not in summary:
                    summary[category] = 0

                summary[category] += transaction.amount

        return summary



# GUI CLASS

class FinanceApp:
    def __init__(self, root):
        self.manager = FinanceManager()
        self.manager.load_from_file()

        self.root = root
        self.root.title("Personal Finance Tracker")
        self.root.geometry("700x500")

        
        # TITLE
        
        title = tk.Label(
            root,
            text="Personal Finance Tracker",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        
        # INPUT FRAME
        
        input_frame = tk.Frame(root)
        input_frame.pack(pady=10)

        # Amount
        tk.Label(input_frame, text="Amount").grid(row=0, column=0)
        self.amount_entry = tk.Entry(input_frame)
        self.amount_entry.grid(row=0, column=1)

        # Category
        tk.Label(input_frame, text="Category").grid(row=1, column=0)
        self.category_entry = tk.Entry(input_frame)
        self.category_entry.grid(row=1, column=1)

        # Type
        tk.Label(input_frame, text="Type").grid(row=2, column=0)

        self.type_var = tk.StringVar()
        self.type_var.set("Expense")

        type_menu = ttk.Combobox(
            input_frame,
            textvariable=self.type_var,
            values=["Income", "Expense"],
            state="readonly"
        )
        type_menu.grid(row=2, column=1)

        
        # BUTTONS
        
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        add_button = tk.Button(
            button_frame,
            text="Add Transaction",
            command=self.add_transaction
        )
        add_button.grid(row=0, column=0, padx=5)

        chart_button = tk.Button(
            button_frame,
            text="Show Expense Chart",
            command=self.show_chart
        )
        chart_button.grid(row=0, column=1, padx=5)

        save_button = tk.Button(
            button_frame,
            text="Save Data",
            command=self.save_data
        )
        save_button.grid(row=0, column=2, padx=5)

        
        # BALANCE LABEL
        
        self.balance_label = tk.Label(
            root,
            text="Balance: ₦0",
            font=("Arial", 14, "bold")
        )
        self.balance_label.pack(pady=10)

        
        # TRANSACTION LIST
        
        self.tree = ttk.Treeview(
            root,
            columns=("Type", "Amount", "Category", "Date"),
            show="headings"
        )

        self.tree.heading("Type", text="Type")
        self.tree.heading("Amount", text="Amount")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Date", text="Date")

        self.tree.pack(fill="both", expand=True, pady=10)

        self.refresh_transactions()

    
    # ADD TRANSACTION
    
    def add_transaction(self):
        try:
            amount = float(self.amount_entry.get())
            category = self.category_entry.get()
            transaction_type = self.type_var.get()

            date = datetime.now().strftime("%Y-%m-%d")

            if transaction_type == "Income":
                transaction = Income(amount, category, date)
            else:
                transaction = Expense(amount, category, date)

            self.manager.add_transaction(transaction)

            self.refresh_transactions()

            self.amount_entry.delete(0, tk.END)
            self.category_entry.delete(0, tk.END)

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Please enter a valid amount."
            )

    
    # REFRESH UI
    
    def refresh_transactions(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for transaction in self.manager.transactions:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    transaction.__class__.__name__,
                    f"₦{transaction.amount}",
                    transaction.category,
                    transaction.date
                )
            )

        balance = self.manager.get_balance()

        self.balance_label.config(
            text=f"Balance: ₦{balance}"
        )

    
    # SHOW CHART
    
    def show_chart(self):
        summary = self.manager.get_expense_summary()

        if not summary:
            messagebox.showinfo(
                "No Data",
                "No expenses available for chart."
            )
            return

        categories = list(summary.keys())
        amounts = list(summary.values())

        plt.figure(figsize=(6, 6))
        plt.pie(
            amounts,
            labels=categories,
            autopct='%1.1f%%'
        )

        plt.title("Expense Breakdown")
        plt.show()

    
    # SAVE DATA
    
    def save_data(self):
        self.manager.save_to_file()

        messagebox.showinfo(
            "Saved",
            "Data saved successfully!"
        )



# MAIN PROGRAM

root = tk.Tk()
app = FinanceApp(root)
root.mainloop()