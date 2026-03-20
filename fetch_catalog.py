import json
import urllib.request

def fetch_catalog():
    url = "https://synthesis.devfolio.co/catalog"
    print(f"Fetching catalog from {url}...")
    try:
        with urllib.request.urlopen(url) as response:
            res = json.loads(response.read().decode("utf-8"))
            with open("catalog.json", "w") as f:
                json.dump(res, f, indent=2)
            print("Successfully saved catalog to catalog.json")
            
            for track in res.get("items", []):
                print(f"Track: {track.get('name')} | UUID: {track.get('uuid')}")
    except Exception as e:
        print(f"Error fetching catalog: {e}")

if __name__ == "__main__":
    fetch_catalog()
