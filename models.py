# Base class
class FinancialRecord:
    def __init__(self, amount, category, date):
        self.amount = amount
        self.category = category
        self.date = date

    def get_summary(self):
        return f"{self.date} | {self.category} | ₦{self.amount:.2f}"


# Inherits from FinancialRecord
class Transaction(FinancialRecord):
    def __init__(self, amount, category, date, t_type):
        super().__init__(amount, category, date)
        self.type = t_type

    def get_summary(self):
        return f"[{self.type.upper()}] {super().get_summary()}"


# Budget class for budget tool
class Budget:
    def __init__(self, category, limit):
        self.category = category
        self.limit = limit

    def get_summary(self):
        return f"Budget: {self.category} → ₦{self.limit:.2f}"
