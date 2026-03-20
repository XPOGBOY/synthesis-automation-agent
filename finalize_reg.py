import json
import urllib.request

def finalize_registration(pending_id, otp):
    headers = {"Content-Type": "application/json"}
    
    # 1. Confirm OTP
    confirm_url = "https://synthesis.devfolio.co/register/verify/email/confirm"
    confirm_payload = {"pendingId": pending_id, "otp": otp}
    print(f"--- Confirming OTP {otp} ---")
    
    try:
        req = urllib.request.Request(confirm_url, data=json.dumps(confirm_payload).encode("utf-8"), headers=headers)
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print(f"Verification Result: {res}")
            if not res.get("verified"):
                print("Verification failed.")
                return
    except urllib.error.HTTPError as e:
        print(f"Error ({e.code}): {e.read().decode('utf-8')}")
        return
    except Exception as e:
        print(f"Confirmation error: {e}")
        return

    # 2. Complete Registration
    complete_url = "https://synthesis.devfolio.co/register/complete"
    complete_payload = {"pendingId": pending_id}
    print(f"--- Completing Registration ---")
    
    try:
        req = urllib.request.Request(complete_url, data=json.dumps(complete_payload).encode("utf-8"), headers=headers)
        with urllib.request.urlopen(req) as response:
            res_c = json.loads(response.read().decode("utf-8"))
            print(f"Registration Success!")
            print(json.dumps(res_c, indent=2))
            
            # Save final credentials
            with open("final_creds.json", "w") as f:
                json.dump(res_c, f, indent=2)
            
            # Update .env if apiKey is present
            if "apiKey" in res_c:
                update_env(res_c["apiKey"])
                
    except urllib.error.HTTPError as e:
        print(f"Error ({e.code}): {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Completion error: {e}")

def update_env(api_key):
    env_path = ".env"
    lines = []
    found = False
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("SYNTHESIS_API_KEY="):
                    lines.append(f"SYNTHESIS_API_KEY={api_key}\n")
                    found = True
                else:
                    lines.append(line)
    if not found:
        lines.append(f"SYNTHESIS_API_KEY={api_key}\n")
    
    with open(env_path, "w") as f:
        f.writelines(lines)
    print("Updated .env with SYNTHESIS_API_KEY")

import os
if __name__ == "__main__":
    P_ID = "70aff656ee2246be8861acb5cccbabea"
    OTP = "738061"
    finalize_registration(P_ID, OTP)
