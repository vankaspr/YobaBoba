
from datetime import date, timedelta


def last_day_of_month():
    """Get last day of current month"""
    today = date.today()
    next_month = date(today.year, today.month % 12 + 1, 1)
    return (next_month - timedelta(days=1)).day