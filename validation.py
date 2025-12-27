# validation.py
import re

def validate_email(email):
    return re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email) is not None

def validate_phone(phone):
    # Indian format: starts 6–9, total 10 digits
    return re.match(r'^[6-9]\d{9}$', phone) is not None

def validate_password(password):
    # at least 6 chars, contains digit and alpha
    return len(password) >= 6 and any(c.isdigit() for c in password) and any(c.isalpha() for c in password)
