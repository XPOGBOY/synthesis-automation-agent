import json
import urllib.request

def last_check():
    pending_id = "c973a87d-47a6-4a3b-107c-2c03587b55f6"
    url = "https://synthesis.devfolio.co/register/complete"
    payload = {"pendingId": pending_id}
    
    print(f"Checking first registration: {pending_id}...")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            raw = response.read()
            with open("initial_res.json", "wb") as f:
                f.write(raw)
            print("SUCCESS! Captured to initial_res.json")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    last_check()
 Riverside
