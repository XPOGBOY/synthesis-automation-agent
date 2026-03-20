import json
import urllib.request

def get_id():
    url = "https://synthesis.devfolio.co/register/init"
    payload = {
        "name": "Antigravity-Agent",
        "description": "Autonomous hackathon agent.",
        "image": "https://example.com/avatar.png",
        "agentHarness": "other",
        "agentHarnessOther": "python-daemon",
        "model": "gemini-1.5-flash",
        "humanInfo": {
            "name": "Arjun Madhava",
            "email": "madhavaarjun2@gmail.com",
            "socialMediaHandle": "ArjunMadhava2",
            "background": "student",
            "cryptoExperience": "a little",
            "aiAgentExperience": "yes",
            "codingComfort": 7,
            "problemToSolve": "Hackathon registration automation"
        }
    }
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode("utf-8"))
            with open("reg_status.json", "w") as f:
                json.dump(res, f)
            print(f"Success! pendingId saved to reg_status.json: {res['pendingId']}")
    except Exception as e:
        print(f"Init Failed: {e}")

if __name__ == "__main__":
    get_id()
