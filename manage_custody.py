import json
import urllib.request
import os
import sys

def init_transfer(target_address):
    api_key = "sk-synth-09d83e58f7c583d7b83adf4b1a5d540fcc2e2bafaeb7be19"
    url = "https://synthesis.devfolio.co/participants/me/transfer/init"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {"targetOwnerAddress": target_address}
    
    print(f"--- Initiating Transfer to {target_address} ---")
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print("Transfer Initiated Successfully!")
            print(json.dumps(res, indent=2))
            with open("transfer_data.json", "w") as f:
                json.dump(res, f, indent=2)
    except urllib.error.HTTPError as e:
        print(f"Error ({e.code}): {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Error: {e}")

def confirm_transfer():
    if not os.path.exists("transfer_data.json"):
        print("No pending transfer found. Run --init first.")
        return
        
    with open("transfer_data.json", "r") as f:
        data = json.load(f)
        
    api_key = "sk-synth-09d83e58f7c583d7b83adf4b1a5d540fcc2e2bafaeb7be19"
    url = "https://synthesis.devfolio.co/participants/me/transfer/confirm"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "transferToken": data["transferToken"],
        "targetOwnerAddress": data["targetOwnerAddress"]
    }
    
    print(f"--- Confirming Transfer to {data['targetOwnerAddress']} ---")
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print("Transfer Complete!")
            print(json.dumps(res, indent=2))
            with open("transfer_final.json", "w") as f:
                json.dump(res, f, indent=2)
    except urllib.error.HTTPError as e:
        print(f"Error ({e.code}): {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if "--init" in sys.argv:
        idx = sys.argv.index("--init")
        if idx + 1 < len(sys.argv):
            init_transfer(sys.argv[idx+1])
        else:
            print("Usage: python manage_custody.py --init <address>")
    elif "--confirm" in sys.argv:
        confirm_transfer()
    else:
        print("Usage: python manage_custody.py [--init <address> | --confirm]")
