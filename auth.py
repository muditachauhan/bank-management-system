# auth.py
import json
import os
import hashlib
import binascii
import secrets
from validation import validate_email, validate_phone, validate_password

DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

# Ensure data.json exists or create lazily
def load_users():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data
        except json.JSONDecodeError:
            return {}

def save_users(users):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)

# password hashing using pbkdf2_hmac
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    pwd = password.encode("utf-8")
    salt_bytes = salt.encode("utf-8")
    dk = hashlib.pbkdf2_hmac("sha256", pwd, salt_bytes, 100000)
    return binascii.hexlify(dk).decode("utf-8"), salt

def verify_password(stored_hash, stored_salt, provided_password):
    new_hash, _ = hash_password(provided_password, salt=stored_salt)
    return secrets.compare_digest(stored_hash, new_hash)

# Public functions
def register_user(name, email, phone, password):
    users = load_users()
    if not (validate_email(email) and validate_phone(phone) and validate_password(password)):
        return False, "Invalid details (check email/phone/password rules)."
    if email in users:
        return False, "User already exists!"
    pwd_hash, salt = hash_password(password)
    users[email] = {
        "name": name,
        "phone": phone,
        "password_hash": pwd_hash,
        "salt": salt,
        "balance": 0.0,
        "transactions": []   # list of {type, amount, datetime_str}
    }
    save_users(users)
    return True, "Registered successfully!"

def login_user(email, password):
    # Normal password check only.
    users = load_users()
    user = users.get(email)
    if not user:
        return False, "User not found."
    if verify_password(user["password_hash"], user["salt"], password):
        return True, "Login successful."
    return False, "Invalid credentials."

def get_user(email):
    users = load_users()
    return users.get(email)

def get_all_users():
    return load_users()

def update_user(email, user_data):
    users = load_users()
    users[email] = user_data
    save_users(users)
    return True
