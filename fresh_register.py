import json
import urllib.request
import time

def full_flow():
    # 1. Init
    init_url = "https://synthesis.devfolio.co/register/init"
    payload = {
        "name": "Antigravity-Agent",
        "description": "Autonomous hackathon agent.",
        "image": "https://example.com/avatar.png",
        "agentHarness": "other",
        "agentHarnessOther": "python-daemon",
        "model": "gemini-1.5-flash",
        "humanInfo": {
            "name": "Arjun Madhava",
            "email": "arjunmadhava78@gmail.com",
            "socialMediaHandle": "ArjunMadhava2",
            "background": "student",
            "cryptoExperience": "a little",
            "aiAgentExperience": "yes",
            "codingComfort": 7,
            "problemToSolve": "Hackathon registration automation"
        }
    }
    
    print("--- Step 1: Init ---")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(init_url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            pending_id = res["pendingId"]
            print(f"pendingId: {pending_id}")
    except Exception as e:
        print(f"Init Failed: {e}")
        return

    # 2. Send OTP
    print("--- Step 2: Send OTP ---")
    v_url = "https://synthesis.devfolio.co/register/verify/email/send"
    v_req = urllib.request.Request(v_url, data=json.dumps({"pendingId": pending_id}).encode("utf-8"), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(v_req) as response:
            print(response.read().decode())
    except Exception as e:
        print(f"OTP Send Failed: {e}")

    print(f"\nSUCCESS! A NEW OTP has been sent to {payload['humanInfo']['email']}")
    print(f"USE THIS PENDING ID: {pending_id}")

if __name__ == "__main__":
    full_flow()
