import json
import urllib.request

def init_registration():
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
    
    headers = {"Content-Type": "application/json"}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(init_url, data=data, headers=headers)
    
    with urllib.request.urlopen(req) as response:
        res = json.loads(response.read().decode("utf-8"))
        pending_id = res["pendingId"]
        
    # Send OTP
    v_url = "https://synthesis.devfolio.co/register/verify/email/send"
    v_req = urllib.request.Request(v_url, data=json.dumps({"pendingId": pending_id}).encode("utf-8"), headers=headers)
    with urllib.request.urlopen(v_req) as response:
        pass
        
    # Save to file
    with open("current_reg.json", "w") as f:
        json.dump({"pendingId": pending_id, "email": "arjunmadhava78@gmail.com"}, f, indent=2)
    
    print(f"PENDING_ID={pending_id}")

if __name__ == "__main__":
    init_registration()
