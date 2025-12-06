import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import cm

# --- KONFIGURASI TAMPILAN ---
BG_COLOR = '#ffffff'
TEXT_COLOR = '#334155'

def get_expense_colors(n):
    return cm.get_cmap('tab10')(range(n))

def get_income_colors(n):
    return cm.get_cmap('Set2')(range(n))

def create_legend_labels(grouped_data):
    total = grouped_data.sum()
    labels = []
    for category, amount in grouped_data.items():
        pct = (amount / total) * 100
        labels.append(f"{category} ({pct:.1f}%)")
    return labels

def generate_income_expense_charts(transactions):
    """
    Layout: Berdampingan (Kiri-Kanan)
    Cocok untuk diletakkan di bawah tabel (Full Width)
    """
    # figsize=(12, 5) -> Lebar 12, Tinggi 5 (Wide Landscape)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5)) 
    fig.patch.set_facecolor(BG_COLOR)
    
    # Atur jarak agar lega
    plt.subplots_adjust(wspace=0.3, bottom=0.2) 

    def set_empty(ax, title):
        ax.set_facecolor(BG_COLOR)
        ax.text(0.5, 0.5, "No Data", ha='center', va='center', color=TEXT_COLOR)
        ax.set_title(title, color=TEXT_COLOR, fontweight='bold', pad=10)
        ax.axis('off')

    if not transactions:
        set_empty(ax1, "Expense Breakdown")
        set_empty(ax2, "Income Sources")
        return fig

    df = pd.DataFrame(transactions, columns=["id", "date", "category", "amount", "description"])

    # --- CHART 1: EXPENSE (KIRI) ---
    expenses = df[df["amount"] < 0]
    if not expenses.empty:
        grouped_exp = expenses.groupby("category")["amount"].sum().abs().sort_values(ascending=False)
        colors_exp = get_expense_colors(len(grouped_exp))
        legend_labels = create_legend_labels(grouped_exp)

        wedges, _ = ax1.pie(
            grouped_exp, 
            labels=None, 
            autopct=None, 
            startangle=90,
            colors=colors_exp,
            wedgeprops={'width': 0.4, 'edgecolor': BG_COLOR},
        )
        ax1.set_title("Expense Breakdown", color=TEXT_COLOR, fontsize=12, fontweight='bold')
        
        # Legenda di bawah
        ax1.legend(wedges, legend_labels, title="Categories", loc="center", bbox_to_anchor=(0.5, -0.15), frameon=False, ncol=3, fontsize=8)
    else:
        set_empty(ax1, "Expense Breakdown")

    # --- CHART 2: INCOME (KANAN) ---
    income = df[df["amount"] > 0]
    if not income.empty:
        grouped_inc = income.groupby("category")["amount"].sum().sort_values(ascending=False)
        colors_inc = get_income_colors(len(grouped_inc))
        legend_labels = create_legend_labels(grouped_inc)
        
        wedges, _ = ax2.pie(
            grouped_inc, 
            labels=None,
            autopct=None,
            startangle=90,
            colors=colors_inc,
            wedgeprops={'width': 0.4, 'edgecolor': BG_COLOR},
        )
        ax2.set_title("Income Sources", color=TEXT_COLOR, fontsize=12, fontweight='bold')
        
        # Legenda di bawah
        ax2.legend(wedges, legend_labels, title="Sources", loc="center", bbox_to_anchor=(0.5, -0.15), frameon=False, ncol=3, fontsize=8)
    else:
        set_empty(ax2, "Income Sources")

    return fig