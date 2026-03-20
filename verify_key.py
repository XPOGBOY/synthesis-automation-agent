import urllib.request
import json

def verify_key():
    key = "6468fd81-df27-7690-a464-04e46468fd81"
    base_url = "https://synthesis.devfolio.co"
    
    # Try /participants/me or similar
    endpoints = [
        "/participants/me",
        "/teams/me"
    ]
    
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    
    for ep in endpoints:
        print(f"\nTesting {ep}...")
        try:
            req = urllib.request.Request(f"{base_url}{ep}", headers=headers)
            with urllib.request.urlopen(req) as res:
                content = res.read().decode()
                print(f"SUCCESS {ep}: {content}")
                return json.loads(content)
        except urllib.error.HTTPError as e:
            print(f"FAILED {ep}: {e.code} - {e.read().decode('utf-8')}")
        except Exception as e:
            print(f"ERROR {ep}: {e}")

if __name__ == "__main__":
    verify_key()
