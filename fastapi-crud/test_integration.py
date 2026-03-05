import requests
import json
import os
from database import SessionLocal
from models import User

BASE_URL = "http://127.0.0.1:8000"
test_email = "tester@debug.com"
test_password = "Password123!"

def test_reg_login():
    # 1. Register
    print(f"Registering {test_email}...")
    try:
        r = requests.post(
            f"{BASE_URL}/auth/register",
            json={"email": test_email, "password": test_password},
            timeout=5
        )
        print(f"Register Status: {r.status_code}")
        print(f"Register Body: {r.text}")
    except Exception as e:
        print(f"Register Error: {e}")

    # 2. Check DB
    print("\nChecking database...")
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.email == test_email).first()
        if u:
            print(f"User found: {u.email}")
            print(f"Hash exists: {u.hashed_password is not None}")
            if u.hashed_password:
                print(f"Hash start: {u.hashed_password[:10]}")
        else:
            print("User NOT found in DB")
    finally:
        db.close()

    # 3. Login
    print("\nAttempting login...")
    try:
        r = requests.post(
            f"{BASE_URL}/auth/login",
            json={"username": test_email, "password": test_password},
            timeout=5
        )
        print(f"Login Status: {r.status_code}")
        print(f"Login Body: {r.text}")
    except Exception as e:
        print(f"Login Error: {e}")

if __name__ == "__main__":
    test_reg_login()
