import json
import urllib.request

def finalize(pending_id, otp):
    # 1. Confirm OTP
    confirm_url = "https://synthesis.devfolio.co/register/verify/email/confirm"
    payload = {"pendingId": pending_id, "otp": otp}
    
    print(f"--- Step 1: Confirming OTP {otp} for {pending_id} ---")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(confirm_url, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            print(f"Verified: {res['verified']}")
    except Exception as e:
        print(f"Confirmation Failed: {e}")
        return

    # 2. Complete Registration
    complete_url = "https://synthesis.devfolio.co/register/complete"
    c_payload = {"pendingId": pending_id}
    c_data = json.dumps(c_payload).encode("utf-8")
    c_req = urllib.request.Request(complete_url, data=c_data, headers={"Content-Type": "application/json"})
    
    print(f"--- Step 2: Finalizing Registration ---")
    try:
        with urllib.request.urlopen(c_req) as response:
            res_c = json.loads(response.read().decode("utf-8"))
            with open("final_creds.json", "w") as f:
                json.dump(res_c, f, indent=2)
            print(f"\nSUCCESS! REGISTRATION COMPLETE.")
            print(f"API KEY saved to final_creds.json")
            print(f"Response: {res_c}")
    except Exception as e:
        print(f"Completion Failed: {e}")

if __name__ == "__main__":
    current_pending_id = "9ce739825fe248ea9e37736e666a10ae"
    otp_code = "497426"
    finalize(current_pending_id, otp_code)
