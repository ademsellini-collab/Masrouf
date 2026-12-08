"""Calcul du budget : reste, budget par jour, prévision de fin de mois."""
import calendar
from datetime import date


def budget_stats(budget, expenses, today=None):
    today = today or date.today()
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    days_left = days_in_month - today.day + 1  # aujourd'hui inclus
    spent = sum(e["amount"] for e in expenses)
    remaining = budget - spent
    per_day = remaining / days_left if days_left > 0 else 0
    avg_per_day = spent / today.day if today.day > 0 else 0
    projected = avg_per_day * days_in_month
    return {
        "spent": spent,
        "remaining": remaining,
        "per_day": per_day,
        "days_left": days_left,
        "avg_per_day": avg_per_day,
        "projected": projected,
        "will_overrun": projected > budget,
    }