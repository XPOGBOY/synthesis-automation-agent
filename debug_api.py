import os, json, urllib.request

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
api_key = os.environ.get("ANTHROPIC_API_KEY")

headers = {
    "Content-Type": "application/json",
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01"
}
data = {
    "model": "claude-2.1",
    "system": "You are a test agent.",
    "messages": [{"role": "user", "content": "Say hello."}],
    "max_tokens": 50,
    "temperature": 0.1
}

req = urllib.request.Request(
    "https://api.anthropic.com/v1/messages", 
    data=json.dumps(data).encode("utf-8"), 
    headers=headers
)
try:
    with urllib.request.urlopen(req) as response:
        with open("out.log", "w", encoding="utf-8") as f:
            f.write("Success: " + response.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    with open("out.log", "w", encoding="utf-8") as f:
        f.write(f"HTTPError {e.code}:\n{e.read().decode('utf-8')}")
except Exception as e:
    with open("out.log", "w", encoding="utf-8") as f:
        f.write("Exception: " + repr(e))
