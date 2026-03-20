import urllib.request
import json

def brute_headers():
    raw_key = "6468fd81-df27-7690-a464-04e46468fd81"
    clean_key = raw_key.replace("-", "")
    team_id = "67dc00f9899f8be78df27769"
    base_url = "https://synthesis.devfolio.co"
    
    keys_to_test = [
        raw_key,
        clean_key,
        f"sk-synth-{raw_key}",
        f"sk-synth-{clean_key}",
        f"sk-synth_{raw_key}",
        f"sk-synth_{clean_key}"
    ]
    
    for k in keys_to_test:
        headers = {"Authorization": f"Bearer {k}", "Content-Type": "application/json"}
        print(f"\nTesting key: {k}")
        req = urllib.request.Request(f"{base_url}/teams/{team_id}", headers=headers)
        try:
            with urllib.request.urlopen(req) as res:
                print(f"SUCCESS! Key worked: {k}")
                return
        except urllib.error.HTTPError as e:
            print(f"FAILED: {e.code} - {e.read().decode('utf-8')}")
        except Exception as e:
            print(f"ERROR: {e}")

if __name__ == "__main__":
    brute_headers()
