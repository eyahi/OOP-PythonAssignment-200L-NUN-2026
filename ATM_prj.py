# ============================================================
#         ATM BANKING SYSTEM - Python OOP Project
# ============================================================

import datetime   # Used to timestamp every transaction receipt


# ==============================================================
# CLASS 1: BankAccount
# ==============================================================
class BankAccount:

    def __init__(self, first_name, last_name, phone_number, password):

        # Store the owner's personal details
        self.first_name   = first_name
        self.last_name    = last_name
        self.phone_number = phone_number

        # Store password (in a real bank, this would be encrypted!)
        self.__password = password   # Double underscore = private (harder to access from outside)

        # Auto-generate a unique Account ID
        # Format: First letter of first name + First letter of last name
        #         + "010101" + last 3 digits of phone number
        # Example: Samuel Okoro, phone=08012345123 → SO010101123
        self.account_id = (
            first_name[0].upper()   +   # 1st letter of first name
            last_name[0].upper()    +   # 1st letter of last name
            "01" * 3                +   # "01" repeated 3 times → "010101"
            phone_number[-3:]           # last 3 digits of phone number
        )

        # Starting balance is zero
        self.balance = 0.0

        # Transaction history: a list of strings (each string = one transaction record)
        self.transaction_history = []

    def check_password(self, password):
        return self.__password == password

    def change_password(self, old_password, new_password):
        if self.check_password(old_password):
            self.__password = new_password
            print("\nPassword changed successfully!")
            return True
        else:
            print("\nIncorrect current password. Password not changed.")
            return False

    def get_balance(self):
        return self.balance

    def show_balance(self):
        print(f"\nCurrent Balance: ₦{self.balance:,.2f}")


    def deposit(self, amount):
        # Rule: cannot deposit zero or negative money
        if amount <= 0:
            print("\nDeposit amount must be greater than zero.")
            return False

        # Add the amount to balance
        self.balance += amount

        # Record this transaction in history
        record = f"DEPOSIT    | +₦{amount:,.2f} | Balance: ₦{self.balance:,.2f}"
        self.transaction_history.append(record)

        print(f"\n₦{amount:,.2f} deposited successfully!")

        # Print a receipt after the deposit
        self._print_receipt("Deposit", amount)
        return True


    def withdraw(self, amount):
        # Rule: cannot withdraw zero or negative
        if amount <= 0:
            print("\nWithdrawal amount must be greater than zero.")
            return False

        # Rule: cannot withdraw more than what you have
        if amount > self.balance:
            print(f"\nInsufficient funds. Your balance is ₦{self.balance:,.2f}")
            return False

        # Deduct the amount
        self.balance -= amount

        # Record in history
        record = f"WITHDRAWAL | -₦{amount:,.2f} | Balance: ₦{self.balance:,.2f}"
        self.transaction_history.append(record)

        print(f"\n₦{amount:,.2f} withdrawn successfully!")

        # Print receipt
        self._print_receipt("Withdrawal", amount)
        return True

    def transfer(self, amount, target_account):
        # Rule: cannot transfer zero or negative
        if amount <= 0:
            print("\nTransfer amount must be greater than zero.")
            return False

        # Rule: cannot transfer more than balance
        if amount > self.balance:
            print(f"\nInsufficient funds. Your balance is ₦{self.balance:,.2f}")
            return False

        # Deduct from sender
        self.balance -= amount

        # Add to receiver
        target_account.balance += amount

        # Record in SENDER's history
        sender_record = (
            f"TRANSFER OUT | -₦{amount:,.2f} → {target_account.account_id} "
            f"| Balance: ₦{self.balance:,.2f}"
        )
        self.transaction_history.append(sender_record)

        # Record in RECEIVER's history
        receiver_record = (
            f"TRANSFER IN  | +₦{amount:,.2f} ← {self.account_id} "
            f"| Balance: ₦{target_account.balance:,.2f}"
        )
        target_account.transaction_history.append(receiver_record)

        print(f"\n₦{amount:,.2f} transferred to {target_account.first_name} {target_account.last_name} successfully!")

        # Print receipt
        self._print_receipt("Transfer", amount, target_account.account_id)
        return True

    
    def view_transaction_history(self):
        print("\n" + "="*60)
        print("         TRANSACTION HISTORY")
        print("="*60)
        print(f"  Account: {self.account_id}  |  {self.first_name} {self.last_name}")
        print("-"*60)

        if not self.transaction_history:
            print("  No transactions yet.")
        else:
            for i, record in enumerate(self.transaction_history, start=1):
                print(f"  {i:>2}. {record}")

        print("="*60)

    def _print_receipt(self, transaction_type, amount, target_id=None):
        now = datetime.datetime.now()   # Get current date and time

        print("\n" + "="*50)
        print("BANK RECEIPT")
        print("="*50)
        print(f"  Date        : {now.strftime('%Y-%m-%d')}")
        print(f"  Time        : {now.strftime('%H:%M:%S')}")
        print(f"  Account ID  : {self.account_id}")
        print(f"  Name        : {self.first_name} {self.last_name}")
        print(f"  Transaction : {transaction_type}")
        print(f"  Amount      : ₦{amount:,.2f}")

        # Only show the target account ID for transfers
        if target_id:
            print(f"  Sent To     : {target_id}")

        print(f"  Balance     : ₦{self.balance:,.2f}")
        print("="*50)
        print("  Thank you for banking with us!")
        print("="*50)


# ==============================================================
# CLASS 2: ATM
# ==============================================================
class ATM:

    def __init__(self):
        self.accounts = {}   # Dictionary to store all created accounts


    # METHOD: create_account
    def create_account(self):
        print("\n" + "="*50)
        print("        CREATE A NEW BANK ACCOUNT")
        print("="*50)

        # --- Get First Name ---
        while True:
            first_name = input("  Enter First Name : ").strip()
            if first_name.isalpha() and len(first_name) >= 2:
                break
            print("Please enter a valid first name (letters only, at least 2 characters).")

        # --- Get Last Name ---
        while True:
            last_name = input("  Enter Last Name  : ").strip()
            if last_name.isalpha() and len(last_name) >= 2:
                break
            print("Please enter a valid last name (letters only, at least 2 characters).")

        # --- Get Phone Number ---
        while True:
            phone_number = input("  Enter Phone Number (11 digits): ").strip()
            if phone_number.isdigit() and len(phone_number) == 11:
                break
            print("Phone number must be exactly 11 digits (numbers only).")

        # --- Get Password ---
        while True:
            password = input("  Create a Password (min 4 chars): ").strip()
            if len(password) >= 4:
                # Ask user to confirm the password
                confirm = input("  Confirm Password              : ").strip()
                if password == confirm:
                    break
                else:
                    print("Passwords do not match. Try again.")
            else:
                print("Password must be at least 4 characters.")

        # --- Create BankAccount object ---
        new_account = BankAccount(first_name, last_name, phone_number, password)

        # --- Save to ATM's accounts dictionary ---
        self.accounts[new_account.account_id] = new_account

        # --- Show the generated Account ID ---
        print("\n" + "="*50)
        print("Account Created Successfully!")
        print(f"  Your Account ID : {new_account.account_id}")
        print("  Please save your Account ID — you need it to log in.")
        print("="*50)


    # METHOD: login
    def login(self):
        print("\n" + "="*50)
        print("              ATM LOGIN")
        print("="*50)

        account = None   # Will hold the found account

        # --- Step 1: Account ID — up to 5 tries ---
        max_id_trials = 5

        for id_attempt in range(1, max_id_trials + 1):
            entered_id = input("  Enter Account ID: ").strip()

            if entered_id in self.accounts:
                account = self.accounts[entered_id]   # Found the account!
                break
            else:
                remaining = max_id_trials - id_attempt
                if remaining > 0:
                    print(f"Account ID not found. {remaining} attempt(s) left.")
                else:
                    print("Too many wrong Account ID attempts. Access denied.")
                    return None   # Exit login with no account

        # --- Step 2: Password — up to 3 tries ---
        max_pw_trials = 3

        for pw_attempt in range(1, max_pw_trials + 1):
            entered_password = input("  Enter Password  : ").strip()

            if account.check_password(entered_password):
                print(f"\nWelcome, {account.first_name} {account.last_name}!")
                return account   # Successful login: return the account object
            else:
                remaining = max_pw_trials - pw_attempt
                if remaining > 0:
                    print(f"Wrong password. {remaining} attempt(s) left.")
                else:
                    print("Too many wrong password attempts. Access denied.")
                    return None   # Exit login with no account

        return None   # Fallback (shouldn't normally reach here)

    def show_menu(self):
        print("\n" + "="*50)
        print("ATM MAIN MENU")
        print("="*50)
        print("  1.  Deposit Money")
        print("  2.  Withdraw Money")
        print("  3.  Transfer Money")
        print("  4.  Check Balance")
        print("  5.  Transaction History")
        print("  6.  Change Password")
        print("  7.  Logout")
        print("="*50)

    def run_session(self, account):
        while True:
            self.show_menu()

            # Get menu choice — use try/except to handle non-number input
            try:
                choice = int(input("  Choose an option (1-7): ").strip())
            except ValueError:
                print("Please enter a number between 1 and 7.")
                continue

            # ── Option 1: Deposit ──────────────────────────────
            if choice == 1:
                try:
                    amount = float(input("\n  Enter amount to deposit: ₦").strip())
                    account.deposit(amount)
                except ValueError:
                    print("Please enter a valid number.")

            # ── Option 2: Withdraw ─────────────────────────────
            elif choice == 2:
                try:
                    amount = float(input("\n  Enter amount to withdraw: ₦").strip())
                    account.withdraw(amount)
                except ValueError:
                    print("Please enter a valid number.")

            # ── Option 3: Transfer ─────────────────────────────
            elif choice == 3:
                target_id = input("\n  Enter recipient's Account ID: ").strip()

                # Check if the target account exists
                if target_id not in self.accounts:
                    print("Account ID not found in our system.")
                elif target_id == account.account_id:
                    print("You cannot transfer money to yourself.")
                else:
                    target_account = self.accounts[target_id]
                    print(f"  Recipient: {target_account.first_name} {target_account.last_name}")

                    try:
                        amount = float(input("  Enter amount to transfer: ₦").strip())
                        account.transfer(amount, target_account)
                    except ValueError:
                        print("Please enter a valid number.")

            # ── Option 4: Check Balance ────────────────────────
            elif choice == 4:
                account.show_balance()

            # ── Option 5: Transaction History ──────────────────
            elif choice == 5:
                account.view_transaction_history()

            # ── Option 6: Change Password ──────────────────────
            elif choice == 6:
                old_pw  = input("\n  Enter current password : ").strip()
                new_pw  = input("  Enter new password     : ").strip()
                if len(new_pw) < 4:
                    print("New password must be at least 4 characters.")
                else:
                    confirm_pw = input("  Confirm new password   : ").strip()
                    if new_pw != confirm_pw:
                        print("Passwords do not match.")
                    else:
                        account.change_password(old_pw, new_pw)

            # ── Option 7: Logout ───────────────────────────────
            elif choice == 7:
                print(f"\nGoodbye, {account.first_name}! Session ended.")
                break   # Exit the while loop → goes back to main menu

            else:
                print("Invalid option. Please choose a number from 1 to 7.")
                
    # Welcome Screen
    def run(self):
        print("\n" + "="*60)
        print("WELCOME TO PYTHON ATM BANKING SYSTEM")
        print("="*60)

        # Outer loop: keeps the ATM machine alive continuously
        while True:
            print("\n  What would you like to do?")
            print("  1.  Create New Account")
            print("  2.  Login to Existing Account")
            print("  3.  Exit ATM")
            print("-"*40)

            try:
                main_choice = int(input("  Choose (1/2/3): ").strip())
            except ValueError:
                print("Please enter 1, 2, or 3.")
                continue

            # ── Create Account ─────────────────────────────────
            if main_choice == 1:
                self.create_account()

            # ── Login ──────────────────────────────────────────
            elif main_choice == 2:
                account = self.login()
                if account:
                    self.run_session(account)   # Start the ATM session

            # ── Exit ATM ───────────────────────────────────────
            elif main_choice == 3:
                print("\nThank you for using Nafiu ATM Banking System.")
                print("  Have a great day! Goodbye!\n")
                break   # Exit the outer while loop → program ends

            else:
                print("Please choose 1, 2, or 3.")

if __name__ == "__main__":
    atm = ATM()   # Create the ATM machine
    atm.run()     # Start the ATM