import json
import urllib.request
import os

def verify_api_key():
    api_key = "sk-synth-09d83e58f7c583d7b83adf4b1a5d540fcc2e2bafaeb7be19"
    team_id = "2a473b730cb14d22a6bf6221666a0997"
    url = f"https://synthesis.devfolio.co/teams/{team_id}"
    
    print(f"--- Verifying API Key ---")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print(f"Verification Success! Team Info:")
            print(json.dumps(res, indent=2))
    except urllib.error.HTTPError as e:
        print(f"Error ({e.code}): {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Verification error: {e}")

if __name__ == "__main__":
    verify_api_key()
