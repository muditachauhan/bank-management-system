# backend.py
from auth import get_user, update_user, get_all_users
from datetime import datetime

def get_balance(email):
    user = get_user(email)
    if not user:
        raise ValueError("User not found")
    return float(user.get("balance", 0.0))

def _record_transaction(user, txn_type, amount):
    from datetime import datetime
    entry = {
        "type": txn_type,
        "amount": float(amount),
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    txns = user.get("transactions", [])
    txns.append(entry)
    user["transactions"] = txns

def deposit(email, amount):
    if amount <= 0:
        return False, "Deposit amount must be positive."
    user = get_user(email)
    if not user:
        return False, "User not found."
    bal = float(user.get("balance", 0.0))
    bal += float(amount)
    user["balance"] = bal
    _record_transaction(user, "Deposit", amount)
    update_user(email, user)
    return True, f"Deposited ₹{amount:.2f}. New balance: ₹{bal:.2f}"

def withdraw(email, amount):
    if amount <= 0:
        return False, "Withdraw amount must be positive."
    user = get_user(email)
    if not user:
        return False, "User not found."
    bal = float(user.get("balance", 0.0))
    if float(amount) > bal:
        return False, "Insufficient funds."
    bal -= float(amount)
    user["balance"] = bal
    _record_transaction(user, "Withdraw", amount)
    update_user(email, user)
    return True, f"Withdrew ₹{amount:.2f}. New balance: ₹{bal:.2f}"

def get_transactions(email):
    user = get_user(email)
    if not user:
        return []
    return user.get("transactions", [])
