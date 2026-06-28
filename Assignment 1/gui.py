import tkinter as tk
from tkinter import ttk, messagebox
from models import Transaction, Budget
from database import Database
from charts import show_expense_chart, show_budget_chart

# ── Colours ──────────────────────────────────────────
BG       = "#1e1e2e"
PANEL    = "#2a2a3d"
ACCENT   = "#7c3aed"
ACCENT2  = "#10b981"
DANGER   = "#ef4444"
WARNING  = "#f59e0b"
TEXT     = "#f1f5f9"
SUBTEXT  = "#94a3b8"
ENTRY_BG = "#313149"
BORDER   = "#3f3f60"

CATEGORIES = ["Food", "Transport", "Bills", "Savings",
              "Shopping", "Health", "Other"]


class FinanceApp:
    def __init__(self, root):
        self.db   = Database()
        self.root = root
        self.root.title("PocketPilot")
        self.root.geometry("800x660")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self._build_header()
        self._build_summary()
        self._build_notebook()   # Transactions tab + Budget tab
        self.refresh_table()
        self.refresh_budget_table()

    # ── Header ───────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self.root, bg=ACCENT, height=55)
        hdr.pack(fill="x")
        tk.Label(hdr, text="💼 PocketPilot",
                 font=("Helvetica", 18, "bold"),
                 bg=ACCENT, fg=TEXT).pack(side="left", padx=20, pady=10)
        tk.Label(hdr, text="Personal Finance Tracker",
                 font=("Helvetica", 10),
                 bg=ACCENT, fg="#c4b5fd").pack(side="left", pady=14)

    # ── Summary Cards ─────────────────────────────────
    def _build_summary(self):
        frame = tk.Frame(self.root, bg=BG)
        frame.pack(fill="x", padx=20, pady=10)

        self.income_var  = tk.StringVar(value="Income: ₦0.00")
        self.expense_var = tk.StringVar(value="Expenses: ₦0.00")
        self.balance_var = tk.StringVar(value="Balance: ₦0.00")

        for var, color in [
            (self.income_var,  ACCENT2),
            (self.expense_var, DANGER),
            (self.balance_var, ACCENT),
        ]:
            card = tk.Frame(frame, bg=PANEL, padx=16, pady=10)
            card.pack(side="left", expand=True, fill="x", padx=6)
            tk.Label(card, textvariable=var,
                     font=("Helvetica", 11, "bold"),
                     bg=PANEL, fg=color).pack()

    # ── Notebook (Tabs) ───────────────────────────────
    def _build_notebook(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook",
                        background=BG, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=PANEL, foreground=SUBTEXT,
                        padding=[14, 6], font=("Helvetica", 10))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", TEXT)])

        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=20, pady=4)

        # Tab 1 — Transactions
        tab1 = tk.Frame(nb, bg=BG)
        nb.add(tab1, text="  📋 Transactions  ")
        self._build_form(tab1)
        self._build_table(tab1)
        self._build_txn_buttons(tab1)

        # Tab 2 — Budget Manager
        tab2 = tk.Frame(nb, bg=BG)
        nb.add(tab2, text="  💰 Budget Manager  ")
        self._build_budget_tab(tab2)

    # ══════════════════════════════════════════════════
    #  TAB 1 — TRANSACTIONS
    # ══════════════════════════════════════════════════

    def _build_form(self, parent):
        form = tk.Frame(parent, bg=PANEL, padx=16, pady=12)
        form.pack(fill="x", pady=(8, 4))

        # Amount
        self.amount_entry = self._field(form, "Amount (₦)", 0)

        # Category
        tk.Label(form, text="Category", font=("Helvetica", 9),
                 bg=PANEL, fg=SUBTEXT).grid(row=0, column=2, padx=(0, 14), sticky="w")
        self.category_var = tk.StringVar(value="Food")
        cat_cb = ttk.Combobox(form, textvariable=self.category_var,
                              values=CATEGORIES, width=12, state="readonly")
        cat_cb.grid(row=1, column=2, padx=(0, 14), ipady=5)
        self._style_combo()

        # Date
        self.date_entry = self._field(form, "Date (YYYY-MM-DD)", 4)

        # Type
        tk.Label(form, text="Type", font=("Helvetica", 9),
                 bg=PANEL, fg=SUBTEXT).grid(row=0, column=6, padx=(14, 4), sticky="w")
        self.type_var = tk.StringVar(value="expense")
        type_cb = ttk.Combobox(form, textvariable=self.type_var,
                               values=["income", "expense"], width=9, state="readonly")
        type_cb.grid(row=1, column=6, padx=(14, 4))

        # Add button
        tk.Button(form, text="＋ Add",
                  font=("Helvetica", 10, "bold"),
                  bg=ACCENT, fg=TEXT, relief="flat", cursor="hand2",
                  padx=14, pady=6,
                  command=self.add_transaction).grid(row=1, column=8, padx=(14, 0))

    def _field(self, parent, label, col):
        tk.Label(parent, text=label, font=("Helvetica", 9),
                 bg=PANEL, fg=SUBTEXT).grid(row=0, column=col,
                                            padx=(0, 14), sticky="w")
        e = tk.Entry(parent, bg=ENTRY_BG, fg=TEXT,
                     insertbackground=TEXT, relief="flat",
                     font=("Helvetica", 10), width=14)
        e.grid(row=1, column=col, padx=(0, 14), ipady=5)
        return e

    def _style_combo(self):
        s = ttk.Style()
        s.configure("TCombobox",
                    fieldbackground=ENTRY_BG,
                    background=ENTRY_BG,
                    foreground=TEXT,
                    bordercolor=BORDER,
                    arrowcolor=TEXT,
                    selectbackground=ACCENT,
                    selectforeground=TEXT)

    def _build_table(self, parent):
        frame = tk.Frame(parent, bg=BG)
        frame.pack(fill="both", expand=True, pady=6)

        cols   = ("ID", "Amount", "Category", "Date", "Type")
        style  = ttk.Style()
        style.configure("Treeview",
                        background=PANEL, foreground=TEXT,
                        fieldbackground=PANEL, rowheight=28,
                        font=("Helvetica", 10))
        style.configure("Treeview.Heading",
                        background=ACCENT, foreground=TEXT,
                        font=("Helvetica", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", ACCENT)])

        self.tree = ttk.Treeview(frame, columns=cols,
                                 show="headings", height=9)
        for col, w in zip(cols, [45, 110, 140, 115, 90]):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        sb = ttk.Scrollbar(frame, orient="vertical",
                           command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _build_txn_buttons(self, parent):
        bar = tk.Frame(parent, bg=BG)
        bar.pack(fill="x", pady=8)

        tk.Button(bar, text="📊 Show Charts",
                  font=("Helvetica", 10, "bold"),
                  bg=ACCENT2, fg=TEXT, relief="flat", cursor="hand2",
                  padx=16, pady=7,
                  command=self.show_chart).pack(side="left", padx=(0, 10))

        tk.Button(bar, text="🗑 Delete Selected",
                  font=("Helvetica", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=16, pady=7,
                  command=self.delete_transaction).pack(side="left")

    # ══════════════════════════════════════════════════
    #  TAB 2 — BUDGET MANAGER
    # ══════════════════════════════════════════════════

    def _build_budget_tab(self, parent):
        # ── Input row ─────────────────────────────────
        form = tk.Frame(parent, bg=PANEL, padx=16, pady=12)
        form.pack(fill="x", pady=(8, 4))

        tk.Label(form, text="Category", font=("Helvetica", 9),
                 bg=PANEL, fg=SUBTEXT).grid(row=0, column=0, sticky="w", padx=(0,14))
        self.budget_cat_var = tk.StringVar(value="Food")
        cat_cb = ttk.Combobox(form, textvariable=self.budget_cat_var,
                              values=CATEGORIES, width=13, state="readonly")
        cat_cb.grid(row=1, column=0, padx=(0, 14), ipady=5)

        tk.Label(form, text="Monthly Limit (₦)", font=("Helvetica", 9),
                 bg=PANEL, fg=SUBTEXT).grid(row=0, column=2, sticky="w", padx=(0,14))
        self.budget_limit_entry = tk.Entry(form, bg=ENTRY_BG, fg=TEXT,
                                           insertbackground=TEXT, relief="flat",
                                           font=("Helvetica", 10), width=14)
        self.budget_limit_entry.grid(row=1, column=2, padx=(0, 14), ipady=5)

        tk.Button(form, text="💾 Set Budget",
                  font=("Helvetica", 10, "bold"),
                  bg=ACCENT, fg=TEXT, relief="flat", cursor="hand2",
                  padx=14, pady=6,
                  command=self.set_budget).grid(row=1, column=4, padx=(14, 0))

        # ── Budget table ──────────────────────────────
        tbl_frame = tk.Frame(parent, bg=BG)
        tbl_frame.pack(fill="both", expand=True, pady=6)

        b_cols = ("Category", "Budget Limit (₦)", "Spent (₦)", "Remaining (₦)", "Status")
        style  = ttk.Style()
        style.configure("Budget.Treeview",
                        background=PANEL, foreground=TEXT,
                        fieldbackground=PANEL, rowheight=30,
                        font=("Helvetica", 10))
        style.configure("Budget.Treeview.Heading",
                        background=ACCENT, foreground=TEXT,
                        font=("Helvetica", 10, "bold"), relief="flat")
        style.map("Budget.Treeview", background=[("selected", ACCENT)])

        self.budget_tree = ttk.Treeview(tbl_frame, columns=b_cols,
                                        show="headings", height=8,
                                        style="Budget.Treeview")
        for col, w in zip(b_cols, [130, 140, 110, 130, 100]):
            self.budget_tree.heading(col, text=col)
            self.budget_tree.column(col, width=w, anchor="center")

        bsb = ttk.Scrollbar(tbl_frame, orient="vertical",
                            command=self.budget_tree.yview)
        self.budget_tree.configure(yscrollcommand=bsb.set)
        self.budget_tree.pack(side="left", fill="both", expand=True)
        bsb.pack(side="right", fill="y")

        # ── Budget buttons ────────────────────────────
        btn_bar = tk.Frame(parent, bg=BG)
        btn_bar.pack(fill="x", pady=8)

        tk.Button(btn_bar, text="📊 Budget Chart",
                  font=("Helvetica", 10, "bold"),
                  bg=WARNING, fg="#1e1e2e", relief="flat", cursor="hand2",
                  padx=16, pady=7,
                  command=self.show_budget_chart).pack(side="left", padx=(0, 10))

        tk.Button(btn_bar, text="🗑 Remove Budget",
                  font=("Helvetica", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=16, pady=7,
                  command=self.delete_budget).pack(side="left")

    # ══════════════════════════════════════════════════
    #  LOGIC
    # ══════════════════════════════════════════════════

    def add_transaction(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                raise ValueError
            t = Transaction(
                amount,
                self.category_var.get(),
                self.date_entry.get().strip(),
                self.type_var.get()
            )
            self.db.insert(t)
            self.amount_entry.delete(0, tk.END)
            self.date_entry.delete(0, tk.END)
            self.refresh_table()
            self.refresh_budget_table()   # spending may have changed
            self._check_budget_warnings(t.category)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive amount.")

    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a transaction to delete.")
            return
        row_id = self.tree.item(selected[0])["values"][0]
        self.db.delete(row_id)
        self.refresh_table()
        self.refresh_budget_table()

    def show_chart(self):
        data = self.db.fetch_all()
        if not data:
            messagebox.showinfo("No Data", "Add some transactions first.")
            return
        show_expense_chart(data)

    def set_budget(self):
        try:
            limit = float(self.budget_limit_entry.get())
            if limit <= 0:
                raise ValueError
            category = self.budget_cat_var.get()
            self.db.set_budget(category, limit)
            self.budget_limit_entry.delete(0, tk.END)
            self.refresh_budget_table()
            messagebox.showinfo("Budget Set",
                                f"Budget for {category} set to ₦{limit:,.2f}")
        except ValueError:
            messagebox.showerror("Error", "Enter a valid positive limit amount.")

    def delete_budget(self):
        selected = self.budget_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a budget row to remove.")
            return
        category = self.budget_tree.item(selected[0])["values"][0]
        self.db.delete_budget(category)
        self.refresh_budget_table()

    def show_budget_chart(self):
        budgets  = self.db.fetch_budgets()
        spending = self.db.get_spending_by_category()
        show_budget_chart(budgets, spending)

    # ── Refresh helpers ───────────────────────────────

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        data = self.db.fetch_all()
        income = expense = 0.0

        for row in data:
            tag = "income" if row[4] == "income" else "expense"
            # Format amount nicely
            display = list(row)
            display[1] = f"₦{row[1]:,.2f}"
            self.tree.insert("", "end", values=display, tags=(tag,))
            if row[4] == "income":
                income  += row[1]
            else:
                expense += row[1]

        self.tree.tag_configure("income",  foreground=ACCENT2)
        self.tree.tag_configure("expense", foreground=DANGER)

        balance = income - expense
        self.income_var.set(f"Income: ₦{income:,.2f}")
        self.expense_var.set(f"Expenses: ₦{expense:,.2f}")
        bal_color = ACCENT2 if balance >= 0 else DANGER
        self.balance_var.set(f"Balance: ₦{balance:,.2f}")
        # Update balance card colour dynamically
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Frame):
                        for label in child.winfo_children():
                            if isinstance(label, tk.Label) and \
                               "Balance" in str(label.cget("textvariable")):
                                label.configure(fg=bal_color)

    def refresh_budget_table(self):
        for row in self.budget_tree.get_children():
            self.budget_tree.delete(row)

        budgets  = self.db.fetch_budgets()
        spending = self.db.get_spending_by_category()

        self.budget_tree.tag_configure("ok",      foreground=ACCENT2)
        self.budget_tree.tag_configure("warning", foreground=WARNING)
        self.budget_tree.tag_configure("over",    foreground=DANGER)

        for cat, limit in budgets:
            spent     = spending.get(cat, 0.0)
            remaining = limit - spent
            pct       = (spent / limit * 100) if limit > 0 else 0

            if pct >= 100:
                status = "⛔ Over Budget"
                tag    = "over"
            elif pct >= 80:
                status = f"⚠️ {pct:.0f}% used"
                tag    = "warning"
            else:
                status = f"✅ {pct:.0f}% used"
                tag    = "ok"

            self.budget_tree.insert("", "end",
                values=(cat,
                        f"₦{limit:,.2f}",
                        f"₦{spent:,.2f}",
                        f"₦{remaining:,.2f}",
                        status),
                tags=(tag,))

    def _check_budget_warnings(self, category):
        """Show a popup warning if a budget is at or over 80%."""
        budgets  = dict(self.db.fetch_budgets())
        spending = self.db.get_spending_by_category()

        if category in budgets:
            limit = budgets[category]
            spent = spending.get(category, 0)
            pct   = (spent / limit * 100) if limit > 0 else 0
            if pct >= 100:
                messagebox.showwarning(
                    "⛔ Budget Exceeded!",
                    f"You have exceeded your {category} budget!\n"
                    f"Limit: ₦{limit:,.2f} | Spent: ₦{spent:,.2f}")
            elif pct >= 80:
                messagebox.showwarning(
                    "⚠️ Budget Warning",
                    f"You've used {pct:.0f}% of your {category} budget.\n"
                    f"Limit: ₦{limit:,.2f} | Spent: ₦{spent:,.2f}")
