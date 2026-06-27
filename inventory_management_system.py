"""
Inventory Management System
Author: Iliyas B Olayiwola (246240045) and 
        Abdullah D Umar (246240046)

This project is a simple inventory management system for a small shop.
It allows the user to add products, view products, search products,
update stock, sell items, restock items, calculate total inventory value,
show low-stock products, save records to a file, and load records again.
"""

import json
import os
from datetime import datetime


# -------------------------------------------------------------
# Product Class
# -------------------------------------------------------------
class Product:
    """This class represents one product in the inventory."""

    def __init__(self, product_id, name, category, quantity, price, reorder_level):
        # Store product ID. Example: P001
        self.product_id = product_id

        # Store product name. Example: Rice
        self.name = name

        # Store product category. Example: Food
        self.category = category

        # Store quantity available in stock
        self.quantity = int(quantity)

        # Store price per unit
        self.price = float(price)

        # Store the minimum stock level before product is considered low
        self.reorder_level = int(reorder_level)

    def total_value(self):
        """Return the total value of this product in stock."""
        return self.quantity * self.price

    def is_low_stock(self):
        """Return True if product quantity is at or below reorder level."""
        return self.quantity <= self.reorder_level

    def to_dictionary(self):
        """Convert product object into dictionary for saving to JSON file."""
        return {
            "product_id": self.product_id,
            "name": self.name,
            "category": self.category,
            "quantity": self.quantity,
            "price": self.price,
            "reorder_level": self.reorder_level,
        }

    @staticmethod
    def from_dictionary(data):
        """Convert dictionary loaded from file back into a Product object."""
        return Product(
            data["product_id"],
            data["name"],
            data["category"],
            data["quantity"],
            data["price"],
            data["reorder_level"],
        )

    def display_row(self):
        """Return formatted product details for table display."""
        return (
            f"{self.product_id:<8}"
            f"{self.name:<18}"
            f"{self.category:<15}"
            f"{self.quantity:<10}"
            f"N{self.price:<12.2f}"
            f"N{self.total_value():<12.2f}"
            f"{self.reorder_level:<10}"
        )


# -------------------------------------------------------------
# Inventory System Class
# -------------------------------------------------------------
class InventorySystem:
    """This class controls all inventory operations."""

    def __init__(self, file_name="inventory_data.json"):
        # This list will store all Product objects
        self.products = []

        # This file stores inventory records permanently
        self.file_name = file_name

        # This list stores simple activity messages
        self.activity_log = []

    def add_log(self, message):
        """Add an action message with date and time."""
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activity_log.append(f"[{time_now}] {message}")

    def generate_product_id(self):
        """Generate product ID automatically."""
        if not self.products:
            return "P001"

        # Get the number part of the last product ID
        last_id = self.products[-1].product_id
        number = int(last_id[1:]) + 1
        return f"P{number:03d}"

    def find_product_by_id(self, product_id):
        """Find product using product ID."""
        for product in self.products:
            if product.product_id.lower() == product_id.lower():
                return product
        return None

    def find_product_by_name(self, name):
        """Find product using product name."""
        for product in self.products:
            if product.name.lower() == name.lower():
                return product
        return None

    def add_product(self):
        """Allow user to add a new product."""
        print("\n--- Add New Product ---")

        product_id = self.generate_product_id()
        print(f"Generated Product ID: {product_id}")

        name = input("Enter product name: ").strip()
        category = input("Enter product category: ").strip()

        # Check if product name is empty
        if name == "" or category == "":
            print("Product name and category cannot be empty.")
            return

        # Prevent duplicate product names
        if self.find_product_by_name(name):
            print("A product with this name already exists.")
            return

        quantity = self.get_integer_input("Enter quantity: ")
        price = self.get_float_input("Enter price per unit: ")
        reorder_level = self.get_integer_input("Enter reorder level: ")

        product = Product(product_id, name, category, quantity, price, reorder_level)
        self.products.append(product)
        self.add_log(f"Added product {name} with ID {product_id}")
        print("Product added successfully.")

    def view_products(self):
        """Display all products in the inventory."""
        print("\n--- Inventory Products ---")

        if not self.products:
            print("No products found in inventory.")
            return

        self.print_table_header()
        for product in self.products:
            print(product.display_row())

    def print_table_header(self):
        """Print table heading for product display."""
        print("-" * 90)
        print(
            f"{'ID':<8}"
            f"{'Name':<18}"
            f"{'Category':<15}"
            f"{'Qty':<10}"
            f"{'Price':<13}"
            f"{'Value':<13}"
            f"{'Reorder':<10}"
        )
        print("-" * 90)

    def search_product(self):
        """Search for a product by ID or name."""
        print("\n--- Search Product ---")
        print("1. Search by Product ID")
        print("2. Search by Product Name")

        choice = input("Choose search method: ").strip()

        if choice == "1":
            product_id = input("Enter product ID: ").strip()
            product = self.find_product_by_id(product_id)
        elif choice == "2":
            name = input("Enter product name: ").strip()
            product = self.find_product_by_name(name)
        else:
            print("Invalid search option.")
            return

        if product:
            print("\nProduct Found:")
            self.print_table_header()
            print(product.display_row())
        else:
            print("Product not found.")

    def update_product_price(self):
        """Update the price of a product."""
        print("\n--- Update Product Price ---")
        product_id = input("Enter product ID: ").strip()
        product = self.find_product_by_id(product_id)

        if not product:
            print("Product not found.")
            return

        print(f"Current price of {product.name}: N{product.price:.2f}")
        new_price = self.get_float_input("Enter new price: ")
        product.price = new_price
        self.add_log(f"Updated price of {product.name} to N{new_price:.2f}")
        print("Product price updated successfully.")

    def restock_product(self):
        """Increase the stock quantity of a product."""
        print("\n--- Restock Product ---")
        product_id = input("Enter product ID: ").strip()
        product = self.find_product_by_id(product_id)

        if not product:
            print("Product not found.")
            return

        print(f"Current quantity of {product.name}: {product.quantity}")
        amount = self.get_integer_input("Enter quantity to add: ")

        if amount <= 0:
            print("Restock quantity must be greater than zero.")
            return

        product.quantity += amount
        self.add_log(f"Restocked {product.name} by {amount} units")
        print("Product restocked successfully.")

    def sell_product(self):
        """Reduce product quantity when a sale is made."""
        print("\n--- Sell Product ---")
        product_id = input("Enter product ID: ").strip()
        product = self.find_product_by_id(product_id)

        if not product:
            print("Product not found.")
            return

        print(f"Available quantity of {product.name}: {product.quantity}")
        amount = self.get_integer_input("Enter quantity sold: ")

        if amount <= 0:
            print("Sold quantity must be greater than zero.")
            return

        if amount > product.quantity:
            print("Insufficient stock. Sale cannot be completed.")
            return

        product.quantity -= amount
        total_sale = amount * product.price
        self.add_log(f"Sold {amount} units of {product.name} for N{total_sale:.2f}")
        print(f"Sale completed. Total sale amount: N{total_sale:.2f}")

    def delete_product(self):
        """Remove product from inventory."""
        print("\n--- Delete Product ---")
        product_id = input("Enter product ID: ").strip()
        product = self.find_product_by_id(product_id)

        if not product:
            print("Product not found.")
            return

        confirm = input(f"Are you sure you want to delete {product.name}? (yes/no): ").lower()

        if confirm == "yes":
            self.products.remove(product)
            self.add_log(f"Deleted product {product.name}")
            print("Product deleted successfully.")
        else:
            print("Delete operation cancelled.")

    def show_low_stock_products(self):
        """Display products that need restocking."""
        print("\n--- Low Stock Products ---")

        low_stock_items = [product for product in self.products if product.is_low_stock()]

        if not low_stock_items:
            print("No low-stock products found.")
            return

        self.print_table_header()
        for product in low_stock_items:
            print(product.display_row())

    def calculate_total_inventory_value(self):
        """Calculate total value of all products in inventory."""
        total = 0

        for product in self.products:
            total += product.total_value()

        print("\n--- Total Inventory Value ---")
        print(f"Total inventory value: N{total:.2f}")
        return total

    def category_report(self):
        """Show total quantity and value by category."""
        print("\n--- Category Report ---")

        if not self.products:
            print("No products available for report.")
            return

        report = {}

        for product in self.products:
            if product.category not in report:
                report[product.category] = {"quantity": 0, "value": 0}

            report[product.category]["quantity"] += product.quantity
            report[product.category]["value"] += product.total_value()

        print("-" * 55)
        print(f"{'Category':<20}{'Total Qty':<15}{'Total Value':<20}")
        print("-" * 55)

        for category, data in report.items():
            print(f"{category:<20}{data['quantity']:<15}N{data['value']:<20.2f}")

    def save_inventory(self):
        """Save all products to a JSON file."""
        data = []

        for product in self.products:
            data.append(product.to_dictionary())

        with open(self.file_name, "w") as file:
            json.dump(data, file, indent=4)

        self.add_log("Saved inventory records to file")
        print("Inventory saved successfully.")

    def load_inventory(self):
        """Load products from a JSON file."""
        if not os.path.exists(self.file_name):
            print("No saved inventory file found.")
            return

        with open(self.file_name, "r") as file:
            data = json.load(file)

        self.products = []
        for item in data:
            self.products.append(Product.from_dictionary(item))

        self.add_log("Loaded inventory records from file")
        print("Inventory loaded successfully.")

    def show_activity_log(self):
        """Display all activity messages."""
        print("\n--- Activity Log ---")

        if not self.activity_log:
            print("No activity has been recorded yet.")
            return

        for log in self.activity_log:
            print(log)

    def add_sample_products(self):
        """Add sample products for quick demonstration."""
        self.products = [
            Product("P001", "Rice", "Food", 50, 65000, 10),
            Product("P002", "Sugar", "Food", 35, 58000, 8),
            Product("P003", "Milk", "Beverage", 20, 12000, 5),
            Product("P004", "Soap", "Toiletries", 12, 3500, 10),
            Product("P005", "Biscuit", "Snacks", 80, 1500, 20),
        ]
        self.add_log("Added sample products for demonstration")
        print("Sample products added successfully.")

    def get_integer_input(self, message):
        """Keep asking user until a valid integer is entered."""
        while True:
            try:
                value = int(input(message))
                return value
            except ValueError:
                print("Invalid input. Please enter a whole number.")

    def get_float_input(self, message):
        """Keep asking user until a valid decimal number is entered."""
        while True:
            try:
                value = float(input(message))
                return value
            except ValueError:
                print("Invalid input. Please enter a number.")

    def display_menu(self):
        """Display the main menu options."""
        print("\n" + "=" * 45)
        print("       INVENTORY MANAGEMENT SYSTEM")
        print("=" * 45)
        print("1. Add Product")
        print("2. View All Products")
        print("3. Search Product")
        print("4. Update Product Price")
        print("5. Restock Product")
        print("6. Sell Product")
        print("7. Delete Product")
        print("8. Show Low Stock Products")
        print("9. Calculate Total Inventory Value")
        print("10. Category Report")
        print("11. Save Inventory")
        print("12. Load Inventory")
        print("13. Show Activity Log")
        print("14. Add Sample Products")
        print("15. Exit")
        print("=" * 45)

    def run(self):
        """Run the inventory system until user chooses to exit."""
        while True:
            self.display_menu()
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.add_product()
            elif choice == "2":
                self.view_products()
            elif choice == "3":
                self.search_product()
            elif choice == "4":
                self.update_product_price()
            elif choice == "5":
                self.restock_product()
            elif choice == "6":
                self.sell_product()
            elif choice == "7":
                self.delete_product()
            elif choice == "8":
                self.show_low_stock_products()
            elif choice == "9":
                self.calculate_total_inventory_value()
            elif choice == "10":
                self.category_report()
            elif choice == "11":
                self.save_inventory()
            elif choice == "12":
                self.load_inventory()
            elif choice == "13":
                self.show_activity_log()
            elif choice == "14":
                self.add_sample_products()
            elif choice == "15":
                print("Thank you for using the Inventory Management System.")
                break
            else:
                print("Invalid choice. Please select a number from 1 to 15.")


def main():
    """Main function that starts the program."""
    system = InventorySystem()
    system.run()


# This ensures the program starts only when this file is executed directly.
if __name__ == "__main__":
    main()