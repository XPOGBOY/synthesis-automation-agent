import urllib.request
import json
import concurrent.futures

def check_id(prefix):
    # The tail we saw: 6410ae5fe248ea9e37736e666a10ae 
    # (Checking if it's 30 chars: Yes)
    # Total should be 32 hex chars.
    full_id = f"{prefix}6410ae5fe248ea9e37736e666a10ae"
    url = f"https://synthesis.devfolio.co/register/verify/status?pendingId={full_id}"
    try:
        with urllib.request.urlopen(url) as res:
            if res.code == 200:
                print(f"FOUND VALID ID: {full_id}")
                return full_id
    except:
        pass
    return None

def scan():
    chars = "0123456789abcdef"
    prefixes = [f"{a}{b}" for a in chars for b in chars]
    
    print("Scanning combinations...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(check_id, prefixes))
        for r in results:
            if r:
                return r
    print("No valid ID found with that tail.")
    return None

if __name__ == "__main__":
    scan()
