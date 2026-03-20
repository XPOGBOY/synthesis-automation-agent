import json
import urllib.request

def check_status():
    api_key = "sk-synth-09d83e58f7c583d7b83adf4b1a5d540fcc2e2bafaeb7be19"
    participant_id = "40c2c4ff3add4b82b9efa1725fbe5e3a"
    url = f"https://synthesis.devfolio.co/participants/{participant_id}"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print(json.dumps(res, indent=2))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_status()
