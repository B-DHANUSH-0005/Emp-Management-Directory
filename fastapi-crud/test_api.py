import urllib.request
import json
import os

BASE_URL = "http://127.0.0.1:8000"
test_email = "tester_urllib@debug.com"
test_password = "Password123!"

def call_api(path, data):
    url = f"{BASE_URL}{path}"
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req) as response:
            return response.getcode(), response.read().decode('utf-8')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8')
    except Exception as e:
        return 0, str(e)

def test():
    # 1. Register
    print(f"Registering {test_email}...")
    code, body = call_api("/auth/register", {"username": test_email, "password": test_password})
    print(f"Status: {code}, Body: {body}")

    # 2. Login
    print(f"\nLogging in {test_email}...")
    code, body = call_api("/auth/login", {"username": test_email, "password": test_password})
    print(f"Status: {code}, Body: {body}")

if __name__ == "__main__":
    test()
