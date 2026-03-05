import requests
import sys

def test_endpoint(url):
    print(f"Testing {url}...")
    try:
        r = requests.get(url, timeout=5)
        print(f"Status: {r.status_code}")
        print(f"Headers: {dict(r.headers)}")
        if r.status_code == 200:
            print(f"Content-type: {r.headers.get('content-type')}")
        else:
            print(f"Body: {r.text[:200]}")
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 20)

base_url = "http://127.0.0.1:8000"
test_endpoint(f"{base_url}/")
test_endpoint(f"{base_url}/login.html")
test_endpoint(f"{base_url}/directory")
test_endpoint(f"{base_url}/api/employees")
test_endpoint(f"{base_url}/auth/login")
