import urllib.request
import json

def test_auth():
    key = "6468fd81-df27-7690-a464-04e46468fd81"
    team_id = "67dc00f9899f8be78df27769"
    base_url = "https://synthesis.devfolio.co"
    
    headers_to_test = [
        {"Authorization": f"Bearer {key}"},
        {"Authorization": f"Bearer sk-synth-{key}"},
        {"Authorization": f"Token {key}"},
        {"Authorization": key},
        {"x-api-key": key}
    ]
    
    for headers in headers_to_test:
        print(f"\nTesting headers: {headers}")
        req = urllib.request.Request(f"{base_url}/teams/{team_id}", headers=headers)
        try:
            with urllib.request.urlopen(req) as res:
                print(f"SUCCESS! Code: {res.code}")
                # print(res.read().decode())
                return
        except urllib.error.HTTPError as e:
            print(f"FAILED: {e.code} - {e.read().decode('utf-8')}")
        except Exception as e:
            print(f"ERROR: {e}")

if __name__ == "__main__":
    test_auth()
