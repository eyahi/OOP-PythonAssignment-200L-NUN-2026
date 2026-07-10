import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
import random
from datetime import datetime

# ============================================
# DATA MANAGER CLASS (Persistent Storage Layer)
# ============================================
class DataManager:
    FILE_NAME = "users.json"

    @classmethod
    def load_users(cls):
        if not os.path.exists(cls.FILE_NAME):
            return {}
        try:
            with open(cls.FILE_NAME, "r") as file:
                return json.load(file)
        except:
            return {}

    @classmethod
    def save_users(cls, users):
        with open(cls.FILE_NAME, "w") as file:
            json.dump(users, file, indent=4)

    @classmethod
    def create_account(cls, username, password, email, pin):
        users = cls.load_users()

        if username in users:
            return False

        # Merged features: Starting balance, generated account numbers, and dynamic transaction lists
        users[username] = {
            "password": password,
            "email": email,
            "pin": pin,
            "balance": 500000.00,
            "account_number": str(random.randint(3000000000, 3999999999)),
            "transactions": [f"{datetime.now().strftime('%d/%m/%Y')} - Account Opened - ₦500,000.00"]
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
# MAIN APPLICATION CLASS (UI & Business Logic)
# ============================================
class BankingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Moola Vault Digital Banking")
        self.root.geometry("550x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#F5F7FA")
        self.current_user = None
        
        self.show_login_page()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ========================================
    # SECURITY & TRANSACTION LOGIC
    # ========================================
    def verify_pin(self, user_data):
        pin = simpledialog.askstring(
            "PIN Verification",
            "Enter your 4-digit transaction PIN to authorize:",
            show="*"
        )
        if pin == user_data["pin"]:
            return True
        messagebox.showerror("Denied", "Incorrect Transaction PIN")
        return False

    def execute_transaction(self, amount, transaction_desc):
        users = DataManager.load_users()
        user_data = users[self.current_user]

        if amount > user_data["balance"]:
            messagebox.showerror("Error", "Insufficient Funds")
            return False

        if not self.verify_pin(user_data):
            return False

        user_data["balance"] -= amount
        date_str = datetime.now().strftime("%d/%m/%Y")
        user_data["transactions"].append(f"{date_str} - {transaction_desc} - ₦{amount:,.2f}")
        
        DataManager.save_users(users)
        self.show_dashboard(self.current_user)
        return True

    # ========================================
    # PAGE ROUTING & INTERFACES
    # ========================================
    def show_login_page(self):
        self.clear_window()
        self.root.configure(bg="#FFFFFF")

        frame = tk.Frame(self.root, bg="#FFFFFF")
        frame.pack(pady=40, padx=40, fill="both", expand=True)

        tk.Label(frame, text="MOOLA VAULT", font=("Segoe UI", 26, "bold"), fg="#0A3D62", bg="#FFFFFF").pack(pady=10)
        tk.Label(frame, text="Secure Digital Banking Ecosystem", font=("Segoe UI", 10), fg="#7F8C8D", bg="#FFFFFF").pack(pady=5)

        # Form Fields
        tk.Label(frame, text="Username", font=("Segoe UI", 11, "bold"), fg="#2C3E50", bg="#FFFFFF").pack(anchor="w", pady=(20, 2))
        self.login_username = tk.Entry(frame, font=("Segoe UI", 12), bd=1, relief="solid", bg="#F8F9FA")
        self.login_username.pack(fill="x", ipady=6)

        tk.Label(frame, text="Password", font=("Segoe UI", 11, "bold"), fg="#2C3E50", bg="#FFFFFF").pack(anchor="w", pady=(15, 2))
        self.login_password = tk.Entry(frame, show="*", font=("Segoe UI", 12), bd=1, relief="solid", bg="#F8F9FA")
        self.login_password.pack(fill="x", ipady=6)

        # Interactive Buttons
        tk.Button(frame, text="Sign In", font=("Segoe UI", 12, "bold"), bg="#1E90FF", fg="white", 
                  bd=0, cursor="hand2", command=self.login_user).pack(fill="x", pady=25, ipady=6)

        tk.Button(frame, text="Open Premium Account", font=("Segoe UI", 10), fg="#1E90FF", bg="#FFFFFF", 
                  bd=0, cursor="hand2", command=self.show_create_account_page).pack(pady=5)

        tk.Button(frame, text="Forgot Access Credentials?", font=("Segoe UI", 10), fg="#7F8C8D", bg="#FFFFFF", 
                  bd=0, cursor="hand2", command=self.show_forgot_password_page).pack()

    def show_create_account_page(self):
        self.clear_window()
        self.root.configure(bg="#FFFFFF")

        frame = tk.Frame(self.root, bg="#FFFFFF")
        frame.pack(pady=30, padx=40, fill="both", expand=True)

        tk.Label(frame, text="Enrollment Portal", font=("Segoe UI", 20, "bold"), fg="#0A3D62", bg="#FFFFFF").pack(pady=10)

        # Fields
        tk.Label(frame, text="Username", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(anchor="w", pady=(10,2))
        self.new_username = tk.Entry(frame, font=("Segoe UI", 11), bd=1, relief="solid", bg="#F8F9FA")
        self.new_username.pack(fill="x", ipady=4)

        tk.Label(frame, text="Email Address", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(anchor="w", pady=(10,2))
        self.new_email = tk.Entry(frame, font=("Segoe UI", 11), bd=1, relief="solid", bg="#F8F9FA")
        self.new_email.pack(fill="x", ipady=4)

        tk.Label(frame, text="Account Password", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(anchor="w", pady=(10,2))
        self.new_password = tk.Entry(frame, show="*", font=("Segoe UI", 11), bd=1, relief="solid", bg="#F8F9FA")
        self.new_password.pack(fill="x", ipady=4)

        tk.Label(frame, text="Create 4-Digit Transaction PIN", font=("Segoe UI", 10, "bold"), fg="#E74C3C", bg="#FFFFFF").pack(anchor="w", pady=(10,2))
        self.new_pin = tk.Entry(frame, show="*", font=("Segoe UI", 11), bd=1, relief="solid", bg="#F8F9FA")
        self.new_pin.pack(fill="x", ipady=4)

        tk.Button(frame, text="Generate Vault Key", font=("Segoe UI", 12, "bold"), bg="#2ECC71", fg="white", 
                  bd=0, cursor="hand2", command=self.create_account).pack(fill="x", pady=20, ipady=6)

        tk.Button(frame, text="Return to Login", font=("Segoe UI", 10), fg="#7F8C8D", bg="#FFFFFF", 
                  bd=0, cursor="hand2", command=self.show_login_page).pack()

    def show_forgot_password_page(self):
        self.clear_window()
        self.root.configure(bg="#FFFFFF")

        frame = tk.Frame(self.root, bg="#FFFFFF")
        frame.pack(pady=40, padx=40, fill="both", expand=True)

        tk.Label(frame, text="Credential Recovery", font=("Segoe UI", 20, "bold"), fg="#0A3D62", bg="#FFFFFF").pack(pady=10)

        tk.Label(frame, text="Username", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(anchor="w", pady=(15,2))
        self.fp_username = tk.Entry(frame, font=("Segoe UI", 11), bd=1, relief="solid", bg="#F8F9FA")
        self.fp_username.pack(fill="x", ipady=5)

        tk.Label(frame, text="Registered Email", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(anchor="w", pady=(15,2))
        self.fp_email = tk.Entry(frame, font=("Segoe UI", 11), bd=1, relief="solid", bg="#F8F9FA")
        self.fp_email.pack(fill="x", ipady=5)

        tk.Button(frame, text="Extract Password", font=("Segoe UI", 11, "bold"), bg="#1E90FF", fg="white", 
                  bd=0, cursor="hand2", command=self.recover_password).pack(fill="x", pady=25, ipady=6)

        tk.Button(frame, text="Cancel", font=("Segoe UI", 10), fg="#7F8C8D", bg="#FFFFFF", 
                  bd=0, cursor="hand2", command=self.show_login_page).pack()

    def show_dashboard(self, username):
        self.clear_window()
        self.root.configure(bg="#F5F7FA")

        users = DataManager.load_users()

        if username not in users:
            messagebox.showerror(
                "Session Error",
                "User session expired. Please login again."
            )
            self.show_login_page()
            return

        user_data = users[username]

        # Auto-upgrade older accounts
        updated = False

        if "balance" not in user_data:
            user_data["balance"] = 500000.00
            updated = True

        if "account_number" not in user_data:
            user_data["account_number"] = str(
                random.randint(3000000000, 3999999999)
            )
            updated = True

        if "transactions" not in user_data:
            user_data["transactions"] = []
            updated = True

        if "pin" not in user_data:
            user_data["pin"] = "1234"
            updated = True

        if updated:
            DataManager.save_users(users)

        # Header
        header = tk.Frame(self.root, bg="#0A3D62", height=80)
        header.pack(fill="x")

        tk.Label(
            header,
            text="MOOLA VAULT",
            fg="white",
            bg="#0A3D62",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left", padx=25, pady=20)

        tk.Label(
            header,
            text=f"Welcome, {username}",
            fg="#E0E6ED",
            bg="#0A3D62",
            font=("Segoe UI", 11)
        ).pack(side="right", padx=25)

        # Balance card
        balance_frame = tk.Frame(self.root, bg="#1E90FF")
        balance_frame.pack(fill="x", padx=25, pady=20)

        tk.Label(
            balance_frame,
            text="TOTAL LEDGER BALANCE",
            bg="#1E90FF",
            fg="white"
        ).pack(pady=(15, 5))

        tk.Label(
            balance_frame,
            text=f"₦{user_data['balance']:,.2f}",
            bg="#1E90FF",
            fg="white",
            font=("Segoe UI", 26, "bold")
        ).pack()

        tk.Label(
            balance_frame,
            text=f"ACCOUNT NO: {user_data['account_number']}",
            bg="#1E90FF",
            fg="white"
        ).pack(pady=(5, 15))

        # Service buttons
        service_frame = tk.Frame(self.root, bg="#F5F7FA")
        service_frame.pack(pady=10)

        tk.Button(
            service_frame,
            text="Transfer",
            width=15,
            command=self.transfer_money_popup
        ).grid(row=0, column=0, padx=10, pady=10)

        tk.Button(
            service_frame,
            text="Airtime",
            width=15,
            command=self.buy_airtime_popup
        ).grid(row=0, column=1, padx=10, pady=10)

        tk.Button(
            service_frame,
            text="Pay Bills",
            width=15,
            command=self.pay_bills_popup
        ).grid(row=1, column=0, padx=10, pady=10)

        tk.Button(
            service_frame,
            text="Statement",
            width=15,
            command=self.show_transactions_popup
        ).grid(row=1, column=1, padx=10, pady=10)

        transaction_frame = tk.LabelFrame(
            self.root,
            text="Recent Transactions"
        )
        transaction_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        recent = user_data["transactions"][-4:]

        for item in reversed(recent):
            tk.Label(
                transaction_frame,
                text=item,
                anchor="w"
            ).pack(fill="x", padx=10, pady=2)

        tk.Button(
            self.root,
            text="Logout",
            bg="red",
            fg="white",
            command=self.show_login_page
        ).pack(pady=15)


    def transfer_money_popup(self):
        pop = tk.Toplevel(self.root)
        pop.title("Inter-Bank Electronic Transfer")
        pop.geometry("360x280")
        pop.resizable(False, False)
        pop.configure(bg="#FFFFFF")

        tk.Label(pop, text="Recipient Destination Account", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(pady=(20, 2))
        recipient = tk.Entry(pop, font=("Segoe UI", 11), bd=1, relief="solid", justify="center")
        recipient.pack(
            fill="x",
            padx=50,
            ipady=10
        )

        tk.Label(pop, text="Amount (NGN)", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(pady=(15, 2))
        amount = tk.Entry(pop, font=("Segoe UI", 11), bd=1, relief="solid", justify="center")
        amount.pack(
            fill="x",
            padx=50,
            ipady=10
        )

        def proceed():
            try:
                amt = float(amount.get())
                if amt <= 0: raise ValueError
            except:
                messagebox.showerror("Error", "Invalid Amount Field Input Format")
                return

            desc = f"Transfer to {recipient.get()}"
            if self.execute_transaction(amt, desc):
                messagebox.showinfo("Success", f"Successfully dispatched ₦{amt:,.2f} to Destination Account.")
                pop.destroy()

        tk.Button(pop, text="Authorize Transfer", font=("Segoe UI", 11, "bold"), bg="#2ECC71", fg="white", bd=0, command=proceed).pack(pady=25, ipady=5, fill="x", padx=40)

    def buy_airtime_popup(self):
        pop = tk.Toplevel(self.root)
        pop.title("Airtime Top-Up Engine")
        pop.geometry("360x280")
        pop.resizable(False, False)
        pop.configure(bg="#FFFFFF")

        tk.Label(pop, text="Mobile Identification Number", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(pady=(20, 2))
        phone = tk.Entry(pop, font=("Segoe UI", 11), bd=1, relief="solid", justify="center")
        phone.pack(
            fill="x",
            padx=50,
            ipady=10
        )

        tk.Label(pop, text="Recharge Value (NGN)", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(pady=(15, 2))
        amount = tk.Entry(pop, font=("Segoe UI", 11), bd=1, relief="solid", justify="center")
        amount.pack(
            fill="x",
            padx=50,
            ipady=10
        )

        def proceed():
            try:
                amt = float(amount.get())
                if amt <= 0: raise ValueError
            except:
                messagebox.showerror("Error", "Invalid Topup Value Specified")
                return

            desc = f"Airtime Purchase for {phone.get()}"
            if self.execute_transaction(amt, desc):
                messagebox.showinfo("Success", "Airtime Dispatched Successfully")
                pop.destroy()

        tk.Button(pop, text="Recharge Now", font=("Segoe UI", 11, "bold"), bg="#E67E22", fg="white", bd=0, command=proceed).pack(pady=25, ipady=5, fill="x", padx=40)

    def pay_bills_popup(self):
        pop = tk.Toplevel(self.root)
        pop.title("Utility Settlement Matrix")
        pop.geometry("360x280")
        pop.resizable(False, False)
        pop.configure(bg="#FFFFFF")

        tk.Label(pop, text="Select Utility Category Vendor", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(pady=(20, 2))
        vendor_var = tk.StringVar(value="Electricity Distribution")
        vendor_opt = tk.OptionMenu(pop, vendor_var, "Electricity Distribution", "Broadband Internet", "Cable Network Subscription")
        vendor_opt.config(font=("Segoe UI", 10), bg="#F8F9FA")
        vendor_opt.pack(fill="x", padx=50)

        tk.Label(pop, text="Amount (NGN)", font=("Segoe UI", 10, "bold"), bg="#FFFFFF").pack(pady=(15, 2))
        amount = tk.Entry(pop, font=("Segoe UI", 11), bd=1, relief="solid", justify="center")
        amount.pack(
            fill="x",
            padx=50,
            ipady=10
        )

        def proceed():
            try:
                amt = float(amount.get())
                if amt <= 0: raise ValueError
            except:
                messagebox.showerror("Error", "Invalid Bill Value Input Field Format")
                return

    def execute_transaction(self, amount, transaction_desc):
        users = DataManager.load_users()
        user_data = users[self.current_user]

        if amount > user_data["balance"]:
            messagebox.showerror(
                "Error",
                "Insufficient Funds"
            )
            return False

        if not self.verify_pin(user_data):
            return False

        user_data["balance"] -= amount

        date_str = datetime.now().strftime("%d/%m/%Y")

        user_data["transactions"].append(
            f"{date_str} - {transaction_desc} - ₦{amount:,.2f}"
        )

        DataManager.save_users(users)

        self.root.after(
            100,
            lambda: self.show_dashboard(self.current_user)
        )

        return True

    def show_transactions_popup(self):
        pop = tk.Toplevel(self.root)
        pop.title("Audit Ledger Statement Sheet")
        pop.geometry("450x400")
        pop.configure(bg="#F8F9FA")

        tk.Label(pop, text="Comprehensive Transaction History", font=("Segoe UI", 12, "bold"), bg="#F8F9FA", fg="#0A3D62").pack(pady=15)

        users = DataManager.load_users()
        user_data = users[self.current_user]

        canvas_frame = tk.Frame(pop, bg="#FFFFFF", bd=1, relief="solid")
        canvas_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Generating List layout with chronological reversal
        for item in reversed(user_data["transactions"]):
            tk.Label(canvas_frame, text=item, font=("Consolas", 10), anchor="w", bg="#FFFFFF", fg="#2C3E50").pack(fill="x", padx=15, pady=4)

        tk.Button(pop, text="Dismiss Ledger", font=("Segoe UI", 10, "bold"), bg="#34495E", fg="white", bd=0, command=pop.destroy).pack(pady=15, ipady=4, fill="x", padx=20)

    # ========================================
    # INTERFACE CALLBACK ACTIONS EXECUTIONS
    # ========================================
    def login_user(self):
        username = self.login_username.get()
        password = self.login_password.get()

        if DataManager.login(username, password):
            self.current_user = username
            self.show_dashboard(username)
        else:
            messagebox.showerror("Access Control Alert", "Invalid Access Credentials Supplied")

    def create_account(self):
        username = self.new_username.get()
        email = self.new_email.get()
        password = self.new_password.get()
        pin = self.new_pin.get()

        if not username or not email or not password:
            messagebox.showerror(
                "Input Validation Error",
                "All Identity Matrix Fields Required"
            )
            return

        if not pin.isdigit() or len(pin) != 4:
            messagebox.showerror(
                "PIN Error",
                "PIN must be exactly 4 digits."
            )
            return

        weak_pins = [
            "0000",
            "1111",
            "1234",
            "2222",
            "3333",
            "4444"
        ]

        if pin in weak_pins:
            messagebox.showerror(
                "Weak PIN",
                "Choose a stronger PIN."
            )
            return

        if DataManager.create_account(
            username,
            password,
            email,
            pin
        ):
            messagebox.showinfo(
                "Success",
                "Account created successfully.\n₦500,000 welcome bonus credited."
            )
            self.show_login_page()
        else:
            messagebox.showerror(
                "Registration Error",
                "Username already exists."
            )

    def login_user(self):
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()

        if not username or not password:
            messagebox.showerror(
                "Error",
                "Enter username and password."
            )
            return

        if DataManager.login(username, password):
            self.current_user = username
            self.show_dashboard(username)
        else:
            messagebox.showerror(
                "Access Denied",
                "Invalid credentials."
            )

    def recover_password(self):
        username = self.fp_username.get()
        email = self.fp_email.get()

        password = DataManager.recover_password(username, email)

        if password:
            messagebox.showinfo("Recovery Success Protocol", f"Security Key Recovered: Your password access token code is: {password}")
            self.show_login_page()
        else:
            messagebox.showerror("Error", "No Records Matching Identity Matrices Discovered")


# ============================================
# DRIVER CONTEXT BOOTSTRAP ENVIRONMENT RUNNER
# ============================================
if __name__ == "__main__":
    root = tk.Tk()
    app = BankingApp(root)
    root.mainloop()