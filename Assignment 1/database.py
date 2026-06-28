import sqlite3

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("finance.db")
        self.cursor = self.conn.cursor()
        self.create_table()
        self.create_budget_table()

    # ── Transactions ─────────────────────────────────
    def create_table(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id       INTEGER PRIMARY KEY,
            amount   REAL,
            category TEXT,
            date     TEXT,
            type     TEXT
        )
        """)
        self.conn.commit()

    def insert(self, transaction):
        self.cursor.execute("""
        INSERT INTO transactions (amount, category, date, type)
        VALUES (?, ?, ?, ?)
        """, (transaction.amount, transaction.category, transaction.date, transaction.type))
        self.conn.commit()

    def fetch_all(self):
        self.cursor.execute("SELECT * FROM transactions ORDER BY id DESC")
        return self.cursor.fetchall()

    def delete(self, transaction_id):
        self.cursor.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
        self.conn.commit()

    # ── Budgets ──────────────────────────────────────
    def create_budget_table(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id       INTEGER PRIMARY KEY,
            category TEXT UNIQUE,
            limit_amount REAL
        )
        """)
        self.conn.commit()

    def set_budget(self, category, limit_amount):
        """Insert or update a budget for a category."""
        self.cursor.execute("""
        INSERT INTO budgets (category, limit_amount)
        VALUES (?, ?)
        ON CONFLICT(category) DO UPDATE SET limit_amount=excluded.limit_amount
        """, (category, limit_amount))
        self.conn.commit()

    def fetch_budgets(self):
        self.cursor.execute("SELECT category, limit_amount FROM budgets")
        return self.cursor.fetchall()

    def delete_budget(self, category):
        self.cursor.execute("DELETE FROM budgets WHERE category=?", (category,))
        self.conn.commit()

    def get_spending_by_category(self):
        """Returns total expenses grouped by category."""
        self.cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE type='expense'
        GROUP BY category
        """)
        return dict(self.cursor.fetchall())
