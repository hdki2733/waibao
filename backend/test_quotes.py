import urllib.request
import json

def main():
    try:
        req1 = urllib.request.Request("http://localhost:8200/api/auth/login", data=b"username=666&password=123456", method="POST")
        req1.add_header("Content-Type", "application/x-www-form-urlencoded")
        
        with urllib.request.urlopen(req1) as f:
            resp1 = json.loads(f.read().decode('utf-8'))
            token = resp1.get("access_token")
            print("Token:", token)
            
        req2 = urllib.request.Request("http://localhost:8200/api/orders/1/quotes", method="GET")
        req2.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req2) as f:
            print("Status:", f.status)
            print("Response:", f.read().decode('utf-8'))
            
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    main()
