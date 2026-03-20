import urllib.request
import json

def check_409():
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
        with urllib.request.urlopen(req) as res:
            print(res.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        print(f"409 Response Body: {body}")
        try:
            res_json = json.loads(body)
            if 'apiKey' in res_json:
                print(f"FOUND API KEY: {res_json['apiKey']}")
        except:
            pass

if __name__ == "__main__":
    check_409()
