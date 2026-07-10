import tkinter as tk
from tkinter import messagebox
import json
import os

# ============================================
# BANK ACCOUNT CLASS
# ============================================

class BankAccount:
    def __init__(self, username, password, email):
        self.username = username
        self.password = password
        self.email = email


# ============================================
# DATA MANAGER CLASS
# ============================================

class DataManager:
    FILE_NAME = "users.json"

    @classmethod
    def load_users(cls):
        if not os.path.exists(cls.FILE_NAME):
            return {}

        with open(cls.FILE_NAME, "r") as file:
            try:
                return json.load(file)
            except:
                return {}

    @classmethod
    def save_users(cls, users):
        with open(cls.FILE_NAME, "w") as file:
            json.dump(users, file, indent=4)

    @classmethod
    def create_account(cls, username, password, email):
        users = cls.load_users()

        if username in users:
            return False

        users[username] = {
            "password": password,
            "email": email
        }

        cls.save_users(users)
        return True

    @classmethod
    def login(cls, username, password):
        users = cls.load_users()

        if username in users:
            return users[username]["password"] == password

        return False

    @classmethod
    def recover_password(cls, username, email):
        users = cls.load_users()

        if username in users:
            if users[username]["email"] == email:
                return users[username]["password"]

        return None


# ============================================
# MAIN APPLICATION CLASS
# ============================================

class BankingApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Moola Vault Banking")
        self.root.geometry("500x550")
        self.root.resizable(False, False)

        self.show_login_page()
 
    def transfer_money(self):
        transfer_window = tk.Toplevel(self.root)
        transfer_window.title("Transfer Money")
        transfer_window.geometry("350x250")

        tk.Label(
            transfer_window,
            text="Recipient Account"
        ).pack(pady=5)

        recipient = tk.Entry(transfer_window)
        recipient.pack()

        tk.Label(
            transfer_window,
            text="Amount"
        ).pack(pady=5)

        amount = tk.Entry(transfer_window)
        amount.pack()

        def send_money():
            messagebox.showinfo(
                "Success",
                f"₦{amount.get()} transferred successfully"
            )

        tk.Button(
            transfer_window,
            text="Transfer",
            command=send_money
        ).pack(pady=15)

        def show_transactions(self):
            history_window = tk.Toplevel(self.root)
            history_window.title("Transaction History")
            history_window.geometry("400x300")

            history = [
                "01/06/2026 - Transfer - ₦15,000",
                "02/06/2026 - Airtime - ₦2,000",
                "03/06/2026 - Electricity - ₦12,500",
                "04/06/2026 - Received - ₦50,000"
            ]

            for item in history:
                tk.Label(
                    history_window,
                    text=item,
                    anchor="w"
                ).pack(fill="x", padx=10, pady=5)

    # ========================================
    # LOGIN PAGE
    # ========================================

    def show_login_page(self):
        self.clear_window()

        tk.Label(
            self.root,
            text="MOOLA VAULT",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        # -----------------------------------
        # INSERT LOGO HERE
        # Example:
        # logo = tk.PhotoImage(file="logo.png")
        # tk.Label(self.root, image=logo).pack()
        # -----------------------------------

        tk.Label(self.root, text="Username").pack()
        self.login_username = tk.Entry(self.root, width=30)
        self.login_username.pack(pady=5)

        tk.Label(self.root, text="Password").pack()
        self.login_password = tk.Entry(
            self.root,
            show="*",
            width=30
        )
        self.login_password.pack(pady=5)

        tk.Button(
            self.root,
            text="Login",
            width=20,
            command=self.login_user
        ).pack(pady=10)

        tk.Button(
            self.root,
            text="Create Account",
            width=20,
            command=self.show_create_account_page
        ).pack(pady=5)

        tk.Button(
            self.root,
            text="Forgot Password?",
            width=20,
            command=self.show_forgot_password_page
        ).pack(pady=5)

    # ========================================
    # CREATE ACCOUNT PAGE
    # ========================================

    def show_create_account_page(self):
        self.clear_window()

        tk.Label(
            self.root,
            text="Create Account",
            font=("Arial", 18, "bold")
        ).pack(pady=20)

        tk.Label(self.root, text="Username").pack()
        self.new_username = tk.Entry(self.root, width=30)
        self.new_username.pack()

        tk.Label(self.root, text="Email").pack()
        self.new_email = tk.Entry(self.root, width=30)
        self.new_email.pack()

        tk.Label(self.root, text="Password").pack()
        self.new_password = tk.Entry(
            self.root,
            show="*",
            width=30
        )
        self.new_password.pack()

        tk.Button(
            self.root,
            text="Create Account",
            command=self.create_account
        ).pack(pady=15)

        tk.Button(
            self.root,
            text="Back",
            command=self.show_login_page
        ).pack()

    # ========================================
    # FORGOT PASSWORD PAGE
    # ========================================

    def show_forgot_password_page(self):
        self.clear_window()

        tk.Label(
            self.root,
            text="Forgot Password",
            font=("Arial", 18, "bold")
        ).pack(pady=20)

        tk.Label(self.root, text="Username").pack()
        self.fp_username = tk.Entry(self.root, width=30)
        self.fp_username.pack()

        tk.Label(self.root, text="Registered Email").pack()
        self.fp_email = tk.Entry(self.root, width=30)
        self.fp_email.pack()

        tk.Button(
            self.root,
            text="Recover Password",
            command=self.recover_password
        ).pack(pady=10)

        tk.Button(
            self.root,
            text="Back",
            command=self.show_login_page
        ).pack()

    # ========================================
    # DASHBOARD
    # ========================================

    def show_dashboard(self, username):
        self.clear_window()

        self.root.configure(bg="#F5F7FA")

        # Top Header
        header = tk.Frame(self.root, bg="#0A3D62", height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text="MOOLA VAULT",
            fg="white",
            bg="#0A3D62",
            font=("Arial", 18, "bold")
        ).pack(side="left", padx=20, pady=20)

        tk.Label(
            header,
            text=f"Welcome {username}",
            fg="white",
            bg="#0A3D62",
            font=("Arial", 12)
        ).pack(side="right", padx=20)

        # Balance Card
        balance_frame = tk.Frame(
            self.root,
            bg="#1E90FF",
            bd=2,
            relief="ridge"
        )
        balance_frame.pack(
            fill="x",
            padx=20,
            pady=15
        )

        tk.Label(
            balance_frame,
            text="Available Balance",
            bg="#1E90FF",
            fg="white",
            font=("Arial", 12)
        ).pack(pady=5)

        tk.Label(
            balance_frame,
            text="₦500,000.00",
            bg="#1E90FF",
            fg="white",
            font=("Arial", 24, "bold")
        ).pack()

        tk.Label(
            balance_frame,
            text="Acct No: 3056789123",
            bg="#1E90FF",
            fg="white"
        ).pack(pady=5)

        # Services
        service_frame = tk.Frame(self.root, bg="#F5F7FA")
        service_frame.pack(pady=15)

        tk.Button(
            service_frame,
            text="Transfer",
            width=15,
            height=2,
            bg="#4CAF50",
            fg="white",
            command=self.transfer_money
        ).grid(row=0, column=0, padx=10, pady=10)

        tk.Button(
            service_frame,
            text="Airtime",
            width=15,
            height=2,
            bg="#FF9800",
            fg="white",
            command=self.transfer_money
        ).grid(row=0, column=1, padx=10)

        tk.Button(
            service_frame,
            text="Pay Bills",
            width=15,
            height=2,
            bg="#9C27B0",
            fg="white"
        ).grid(row=1, column=0, padx=10, pady=10)

        tk.Button(
            service_frame,
            text="History",
            width=15,
            height=2,
            bg="#2196F3",
            fg="white",
            command=self.show_transactions
        ).grid(row=1, column=1, padx=10)

        # Recent Transactions
        transaction_frame = tk.LabelFrame(
            self.root,
            text="Recent Transactions",
            padx=10,
            pady=10
        )
        transaction_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        transactions = [
            "Transfer to John  - ₦15,000",
            "Airtime Purchase - ₦2,000",
            "Electricity Bill - ₦12,500",
            "Received from Sarah + ₦50,000"
        ]

        for item in transactions:
            tk.Label(
                transaction_frame,
                text=item,
                anchor="w"
            ).pack(fill="x")

        tk.Button(
            self.root,
            text="Logout",
            bg="red",
            fg="white",
            width=20,
            command=self.show_login_page
        ).pack(pady=15)

    # ========================================
    # FUNCTIONS
    # ========================================

    def login_user(self):
        username = self.login_username.get()
        password = self.login_password.get()

        if DataManager.login(username, password):
            self.show_dashboard(username)
        else:
            messagebox.showerror(
                "Error",
                "Invalid Login Details"
            )

    def create_account(self):
        username = self.new_username.get()
        email = self.new_email.get()
        password = self.new_password.get()

        success = DataManager.create_account(
            username,
            password,
            email
        )

        if success:
            messagebox.showinfo(
                "Success",
                "Account Created Successfully"
            )
            self.show_login_page()
        else:
            messagebox.showerror(
                "Error",
                "Username Already Exists"
            )

    def recover_password(self):
        username = self.fp_username.get()
        email = self.fp_email.get()

        password = DataManager.recover_password(
            username,
            email
        )

        if password:
            messagebox.showinfo(
                "Recovered Password",
                f"Your Password Is: {password}"
            )
        else:
            messagebox.showerror(
                "Error",
                "Information Not Found"
            )

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()


# ============================================
# RUN APPLICATION
# ============================================

if __name__ == "__main__":
    root = tk.Tk()
    app = BankingApp(root)
    root.mainloop()