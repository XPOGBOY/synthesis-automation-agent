import json
import urllib.request

def verify_project():
    api_key = "sk-synth-09d83e58f7c583d7b83adf4b1a5d540fcc2e2bafaeb7be19"
    team_id = "2a473b730cb14d22a6bf6221666a0997"
    url = f"https://synthesis.devfolio.co/teams/{team_id}"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as response:
        res = json.loads(response.read().decode("utf-8"))
        projects = res.get("projects", [])
        members = res.get("members", [])
        print("--- MEMBERS ---")
        for m in members:
            print(f"MEMBER_UUID={m.get('uuid')}")
            print(f"MEMBER_NAME={m.get('id')} ({m.get('custodyType')})")
        
        print("--- PROJECTS ---")

if __name__ == "__main__":
    verify_project()
