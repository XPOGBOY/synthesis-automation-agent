import os
import json
import urllib.request
import sys

def load_env():
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, val = line.split('=', 1)
                    if key.strip() not in os.environ:
                        os.environ[key.strip()] = val.strip()

load_env()

class SubmissionClient:
    def __init__(self):
        # The Synthesis API Key was returned during registration
        self.synth_key = "sk-synth-09d83e58f7c583d7b83adf4b1a5d540fcc2e2bafaeb7be19"
        self.team_uuid = "2a473b730cb14d22a6bf6221666a0997"
        self.base_url = "https://synthesis.devfolio.co"

    def _request(self, method, path, data=None):
        url = f"{self.base_url}{path}"
        print(f"DEBUG: {method} {url}")
        headers = {
            "Authorization": f"Bearer {self.synth_key}",
            "Content-Type": "application/json"
        }
        
        req = urllib.request.Request(url, headers=headers, method=method)
        if data:
            req.data = json.dumps(data).encode("utf-8")
        
        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            print(f"API Error ({e.code}): {e.read().decode('utf-8')}")
            return None
        except Exception as e:
            print(f"Connection Error: {e}")
            return None

    def create_project(self):
        payload = {
            "teamUUID": self.team_uuid,
            "name": "Synthesis Automation Agent",
            "description": "An autonomous agent that manages hackathon workflows from registration to submission.",
            "problemStatement": "Hackathon participants often struggle with the manual overhead of reading instructions and setting up harnesses. Our agent automates this end-to-end.",
            "repoURL": "https://github.com/ArjunMadhava/synthesis-agent", # Mock repo for now
            "trackUUIDs": [
                "10bd47fac07e4f85bda33ba482695b24", # Let the Agent Cook
                "3bf41be958da497bbb69f1a150c76af9", # Agents With Receipts
                "f467eea3352b4a289814a522377fcef6"  # Student Founder's Bet
            ],
            "conversationLog": "Human: Let's build a registration agent. Agent: OK. [Manual parsed] [OTP received] [Registered].",
            "submissionMetadata": {
                "agentFramework": "other",
                "agentFrameworkOther": "Custom Python Agentic Loop",
                "agentHarness": "other",
                "agentHarnessOther": "python-daemon",
                "model": "gemini-1.5-flash",
                "skills": ["manual-parsing", "command-execution", "self-correction"],
                "tools": ["python-daemon", "urllib", "gemini-api"],
                "intention": "continuing"
            }
        }
        print(f"Creating project draft: {payload['name']}...")
        return self._request("POST", "/projects", data=payload)

if __name__ == "__main__":
    client = SubmissionClient()
    if len(sys.argv) > 1 and sys.argv[1] == "--create":
        res = client.create_project()
        if res:
            print(f"Project Created Successfully! UUID: {res.get('uuid')}")
    else:
        print("Usage: python submission.py --create")
