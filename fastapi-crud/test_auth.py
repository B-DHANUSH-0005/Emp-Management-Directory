from passlib.context import CryptContext
import os

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    password_bytes = password.encode('utf-8')[:72]
    return pwd_context.hash(password_bytes)

def verify_password(plain_password, hashed_password):
    password_bytes = plain_password.encode('utf-8')[:72]
    return pwd_context.verify(password_bytes, hashed_password)

test_pass = "Password123!"
h = get_password_hash(test_pass)
print(f"Hash: {h}")
v = verify_password(test_pass, h)
print(f"Verified: {v}")

# Test with long password
long_pass = "a" * 100
h_long = get_password_hash(long_pass)
v_long = verify_password(long_pass, h_long)
print(f"Long Pass Verified: {v_long} (Length: {len(long_pass)})")

# Test truncation identity
h_short = get_password_hash("a" * 72)
v_match = verify_password("a" * 100, h_short)
print(f"100 char pass matches 72 char hash: {v_match}")
