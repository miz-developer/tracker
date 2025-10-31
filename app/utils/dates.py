# app/utils/dates.py
from datetime import datetime, date

def now_iso():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def today_iso():
    return date.today().strftime("%Y-%m-%d")