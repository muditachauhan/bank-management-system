# otp.py
import random
import time

def generate_otp(expire_seconds=300):
    otp = f"{random.randint(100000, 999999)}"
    expiry = int(time.time()) + expire_seconds
    return otp, expiry

def is_otp_valid(stored_otp, stored_expiry, provided_otp):
    import time
    if stored_otp is None:
        return False, "No OTP issued."
    if int(time.time()) > stored_expiry:
        return False, "OTP expired."
    if provided_otp == stored_otp:
        return True, "OTP valid."
    return False, "Invalid OTP."
