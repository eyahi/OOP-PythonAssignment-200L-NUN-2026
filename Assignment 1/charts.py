import matplotlib
matplotlib.use("TkAgg")          # must be set before importing pyplot
import matplotlib.pyplot as plt
from collections import defaultdict

# ── Colour palette (matches the dark UI) ─────────────
PALETTE  = ["#7c3aed","#10b981","#ef4444","#f59e0b",
            "#3b82f6","#ec4899","#06b6d4","#84cc16"]
BG_DARK  = "#1e1e2e"
PANEL    = "#2a2a3d"
WHITE    = "#f1f5f9"
GRID_CLR = "#3f3f60"


def _apply_dark(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=WHITE, labelsize=9)
    ax.title.set_color(WHITE)
    for spine in ax.spines.values():
        spine.set_color(GRID_CLR)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def show_expense_chart(data):
    """3-panel chart: pie breakdown, income vs expenses bar, monthly trend."""
    if not data:
        _no_data_popup("No transactions found.")
        return

    # ── Aggregate ─────────────────────────────────────
    cat_totals  = defaultdict(float)
    month_inc   = defaultdict(float)
    month_exp   = defaultdict(float)
    total_inc   = 0.0
    total_exp   = 0.0

    for row in data:
        # row = (id, amount, category, date, type)
        amount   = float(row[1]) if row[1] else 0.0
        category = row[2] if row[2] else "Uncategorized"
        date_str = str(row[3]) if row[3] else "Unknown"
        t_type   = str(row[4]).lower() if row[4] else ""

        # Month label — take first 7 chars "YYYY-MM"
        month = date_str[:7] if len(date_str) >= 7 else date_str

        if t_type == "expense":
            cat_totals[category] += amount
            month_exp[month]     += amount
            total_exp            += amount
        elif t_type == "income":
            month_inc[month]     += amount
            total_inc            += amount

    # ── Figure ────────────────────────────────────────
    fig = plt.figure(figsize=(15, 5), facecolor=BG_DARK)
    fig.suptitle("PocketPilot — Financial Overview",
                 color=WHITE, fontsize=14, fontweight="bold", y=1.01)

    axes = fig.subplots(1, 3)

    # ── 1. Pie: Expense Breakdown ──────────────────────
    ax1 = axes[0]
    _apply_dark(ax1)
    if cat_totals:
        wedges, texts, autotexts = ax1.pie(
            cat_totals.values(),
            labels=cat_totals.keys(),
            autopct="%1.1f%%",
            colors=PALETTE[:len(cat_totals)],
            textprops={"color": WHITE, "fontsize": 8},
            startangle=90,
            wedgeprops={"linewidth": 0.5, "edgecolor": BG_DARK}
        )
        for at in autotexts:
            at.set_fontsize(7)
        ax1.set_title("Expense Breakdown", fontsize=12, pad=12)
    else:
        ax1.text(0.5, 0.5, "No expenses yet", ha="center", va="center",
                 color=WHITE, fontsize=11, transform=ax1.transAxes)
        ax1.set_title("Expense Breakdown", fontsize=12, pad=12)

    # ── 2. Bar: Income vs Expenses ─────────────────────
    ax2 = axes[1]
    _apply_dark(ax2)
    bars = ax2.bar(
        ["Income", "Expenses"],
        [total_inc, total_exp],
        color=["#10b981", "#ef4444"],
        width=0.45,
        edgecolor=BG_DARK,
        linewidth=0.5
    )
    ax2.set_title("Income vs Expenses", fontsize=12, pad=12)
    ax2.yaxis.grid(True, color=GRID_CLR, linestyle="--", linewidth=0.5)
    ax2.set_axisbelow(True)
    for bar in bars:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2,
                 h + max(total_inc, total_exp, 1) * 0.02,
                 f"₦{h:,.0f}",
                 ha="center", color=WHITE, fontsize=9, fontweight="bold")

    # ── 3. Line: Monthly Trend ─────────────────────────
    ax3 = axes[2]
    _apply_dark(ax3)
    all_months = sorted(set(list(month_inc.keys()) + list(month_exp.keys())))

    if len(all_months) >= 1:
        inc_vals = [month_inc.get(m, 0) for m in all_months]
        exp_vals = [month_exp.get(m, 0) for m in all_months]

        ax3.plot(all_months, inc_vals, color="#10b981", marker="o",
                 linewidth=2, markersize=5, label="Income")
        ax3.plot(all_months, exp_vals, color="#ef4444", marker="o",
                 linewidth=2, markersize=5, label="Expenses")
        ax3.fill_between(all_months, inc_vals, alpha=0.1, color="#10b981")
        ax3.fill_between(all_months, exp_vals, alpha=0.1, color="#ef4444")
        ax3.yaxis.grid(True, color=GRID_CLR, linestyle="--", linewidth=0.5)
        ax3.set_axisbelow(True)
        ax3.legend(facecolor=PANEL, edgecolor=GRID_CLR,
                   labelcolor=WHITE, fontsize=9)
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=30, ha="right")
    else:
        ax3.text(0.5, 0.5, "Not enough data\nfor trend", ha="center",
                 va="center", color=WHITE, fontsize=11, transform=ax3.transAxes)

    ax3.set_title("Monthly Trend", fontsize=12, pad=12)

    plt.tight_layout()
    plt.show()


def show_budget_chart(budgets, spending):
    """Bar chart comparing budget limits vs actual spending per category."""
    if not budgets:
        _no_data_popup("No budgets set yet.\nUse the Budget Manager to add budgets.")
        return

    categories = [b[0] for b in budgets]
    limits      = [b[1] for b in budgets]
    spent       = [spending.get(cat, 0) for cat in categories]
    bar_colors  = ["#ef4444" if s > l else "#10b981"
                   for s, l in zip(spent, limits)]

    fig, ax = plt.subplots(figsize=(max(7, len(categories) * 1.4), 5),
                           facecolor=BG_DARK)
    _apply_dark(ax)

    x      = range(len(categories))
    width  = 0.35

    ax.bar([i - width/2 for i in x], limits, width,
           color="#7c3aed", label="Budget Limit",
           edgecolor=BG_DARK, linewidth=0.5)
    ax.bar([i + width/2 for i in x], spent, width,
           color=bar_colors, label="Spent",
           edgecolor=BG_DARK, linewidth=0.5)

    ax.set_xticks(list(x))
    ax.set_xticklabels(categories, color=WHITE, fontsize=10)
    ax.yaxis.grid(True, color=GRID_CLR, linestyle="--", linewidth=0.5)
    ax.set_axisbelow(True)
    ax.set_title("Budget vs Actual Spending", color=WHITE, fontsize=13, pad=14)
    ax.legend(facecolor=PANEL, edgecolor=GRID_CLR, labelcolor=WHITE, fontsize=9)

    # Label each bar
    for i, (lim, sp) in enumerate(zip(limits, spent)):
        ax.text(i - width/2, lim + max(limits) * 0.02,
                f"₦{lim:,.0f}", ha="center", color=WHITE, fontsize=8)
        ax.text(i + width/2, sp + max(limits) * 0.02,
                f"₦{sp:,.0f}", ha="center", color=WHITE, fontsize=8)

    plt.tight_layout()
    plt.show()


def _no_data_popup(msg):
    import tkinter as tk
    from tkinter import messagebox
    r = tk.Tk()
    r.withdraw()
    messagebox.showinfo("No Data", msg)
    r.destroy()
