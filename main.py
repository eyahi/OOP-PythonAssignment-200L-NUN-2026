import os
import json
import random
import string
import hashlib
from cryptography.fernet import Fernet

import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext


class Encryptor:
    def __init__(self, key_file="secret.key"):
        self.key_file = key_file
        self.key = self._load_or_create_key()
        self.fernet = Fernet(self.key)

    def _load_or_create_key(self):
        """Load existing key from file, or create a new one."""
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
            return key

    def encrypt(self, text):
        """Encrypt a plain text string."""
        return self.fernet.encrypt(text.encode()).decode()

    def decrypt(self, encrypted_text):
        """Decrypt an encrypted string back to plain text."""
        return self.fernet.decrypt(encrypted_text.encode()).decode()


class Password:
    def __init__(self, website, username, encrypted_password):
        self.website = website
        self.username = username
        self.encrypted_password = encrypted_password

    def to_dict(self):
        """Convert the Password object to a dictionary for saving."""
        return {
            "website": self.website,
            "username": self.username,
            "password": self.encrypted_password,
        }

    @staticmethod
    def from_dict(data):
        """Create a Password object from a dictionary."""
        return Password(data["website"], data["username"], data["password"])

    def display(self, encryptor):
        """Print the password entry details."""
        decrypted = encryptor.decrypt(self.encrypted_password)
        print(f"\n  Website  : {self.website}")
        print(f"  Username : {self.username}")
        print(f"  Password : {decrypted}")


class Vault:
    def __init__(self, encryptor, data_file="vault.json"):
        self.encryptor = encryptor
        self.data_file = data_file
        self.passwords = []
        self._load()

    def _load(self):
        """Load passwords from file if it exists."""
        if os.path.exists(self.data_file):
            with open(self.data_file, "r") as f:
                data = json.load(f)
                self.passwords = [Password.from_dict(entry) for entry in data]

    def save(self):
        """Save all passwords to file."""
        with open(self.data_file, "w") as f:
            json.dump([p.to_dict() for p in self.passwords], f, indent=4)

    def add(self, website, username, plain_password):
        """Encrypt and add a new password entry."""
        encrypted = self.encryptor.encrypt(plain_password)
        entry = Password(website, username, encrypted)
        self.passwords.append(entry)
        self.save()
        print("\n Password saved successfully!")

    def search(self, keyword):
        """Search for entries by website name."""
        results = [p for p in self.passwords if keyword.lower() in p.website.lower()]
        if results:
            print(f"\n Found {len(results)} result(s):")
            for p in results:
                p.display(self.encryptor)
        else:
            print("\n No entries found.")

    def delete(self, website):
        """Delete an entry by website name."""
        original_count = len(self.passwords)
        self.passwords = [
            p for p in self.passwords if p.website.lower() != website.lower()
        ]
        if len(self.passwords) < original_count:
            self.save()
            print(f"\n Entry for '{website}' deleted.")
        else:
            print(f"\n No entry found for '{website}'.")

    def list_all(self):
        """Display all saved password entries."""
        if not self.passwords:
            print("\n Your vault is empty.")
        else:
            print(f"\n📋 You have {len(self.passwords)} saved password(s):")
            for p in self.passwords:
                p.display(self.encryptor)


class User:
    def __init__(self, user_file="user.json"):
        self.user_file = user_file
        self.is_logged_in = False

    def _hash_password(self, password):
        """Hash a password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()

    def setup(self):
        """Set up a new master password for first-time users."""
        print("Welcome! Let's set up your master password.")
        master = input("Create a master password: ").strip()
        confirm = input("Confirm master password: ").strip()

        if master != confirm:
            print("Passwords do not match. Try again.")
            return False

        hashed = self._hash_password(master)
        with open(self.user_file, "w") as f:
            json.dump({"master_password": hashed}, f)
        print("Master password created!")
        return True

    def login(self):
        """Ask for the master password and verify it."""
        if not os.path.exists(self.user_file):
            success = self.setup()
            if not success:
                return False

        with open(self.user_file, "r") as f:
            data = json.load(f)

        attempts = 3
        while attempts > 0:
            master = input("\n🔐 Enter your master password: ").strip()
            if self._hash_password(master) == data["master_password"]:
                self.is_logged_in = True
                print("Login successful!")
                return True
            else:
                attempts -= 1
                print(f"Wrong password. {attempts} attempt(s) left.")

        print("Too many failed attempts. Exiting.")
           return False


class PasswordManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Manager")
        self.root.geometry("600x500")

        self.user = User()
        if not self.user.login():
            root.destroy()
            return

        self.encryptor = Encryptor()
        self.vault = Vault(self.encryptor)

        title = tk.Label(root, text="Password Manager", font=("Arial", 18, "bold"))
        title.pack(pady=10)

        tk.Button(root, text="Add Password", width=20, command=self.add_password).pack(
            pady=5
        )

        tk.Button(
            root, text="Search Password", width=20, command=self.search_password
        ).pack(pady=5)

        tk.Button(
            root, text="List All Passwords", width=20, command=self.list_passwords
        ).pack(pady=5)

        tk.Button(
            root, text="Delete Password", width=20, command=self.delete_password
        ).pack(pady=5)

        tk.Button(
            root, text="Generate Password", width=20, command=self.generate_new_password
        ).pack(pady=5)

        tk.Button(root, text="Exit", width=20, command=root.destroy).pack(pady=5)

        self.output = scrolledtext.ScrolledText(root, width=70, height=15)
        self.output.pack(pady=10)

    def add_password(self):
        website = simpledialog.askstring("Website", "Enter website:")

        if not website:
            return

        username = simpledialog.askstring("Username", "Enter username/email:")

        if not username:
            return

        password = simpledialog.askstring("Password", "Enter password:")

        if not password:
            return

        self.vault.add(website, username, password)

        messagebox.showinfo("Success", "Password saved successfully!")

    def search_password(self):
        keyword = simpledialog.askstring("Search", "Enter website name:")

        if not keyword:
            return

        self.output.delete("1.0", tk.END)

        results = [
            p for p in self.vault.passwords if keyword.lower() in p.website.lower()
        ]

        if results:
            for p in results:
                self.output.insert(tk.END, f"Website: {p.website}\n")
                self.output.insert(tk.END, f"Username: {p.username}\n")
                self.output.insert(
                    tk.END,
                    f"Password: {self.encryptor.decrypt(p.encrypted_password)}\n",
                )
                self.output.insert(tk.END, "-" * 40 + "\n")
        else:
            self.output.insert(tk.END, "No entries found.\n")

    def list_passwords(self):
        self.output.delete("1.0", tk.END)

        if not self.vault.passwords:
            self.output.insert(tk.END, "Vault is empty.\n")
            return

        for p in self.vault.passwords:
            self.output.insert(tk.END, f"Website: {p.website}\n")
            self.output.insert(tk.END, f"Username: {p.username}\n")
            self.output.insert(
                tk.END, f"Password: {self.encryptor.decrypt(p.encrypted_password)}\n"
            )
            self.output.insert(tk.END, "-" * 40 + "\n")

    def delete_password(self):
        website = simpledialog.askstring("Delete", "Enter website name:")

        if not website:
            return

        self.vault.delete(website)

        messagebox.showinfo("Deleted", f"{website} removed if it existed.")

    def generate_new_password(self):
        length = simpledialog.askinteger(
            "Password Length", "Enter password length:", initialvalue=16
        )

        if not length:
            length = 16

        password = generate_password(length)

        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, f"Generated Password:\n\n{password}")


def generate_password(length=16):
    characters = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(characters) for _ in range(length))


root = tk.Tk()
app = PasswordManagerGUI(root)
root.mainloop()