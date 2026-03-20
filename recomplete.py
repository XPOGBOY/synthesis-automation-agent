import json
import urllib.request

def get_real_key():
    pending_id = "87984d79f5e645baa14bbc81dab1c897"
    url = "https://synthesis.devfolio.co/register/complete"
    payload = {"pendingId": pending_id}
    
    print(f"Checking registration completion for {pending_id}...")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print(f"SUCCESS! {json.dumps(res, indent=2)}")
    except urllib.error.HTTPError as e:
        print(f"Error ({e.code}): {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    get_real_key()
