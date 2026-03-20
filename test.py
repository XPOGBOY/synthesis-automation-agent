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
print("Key:", os.environ.get("ANTHROPIC_API_KEY", "MISSING")[:10] + "...")

target_url = "https://synthesis.md/skill.md"
req = urllib.request.Request(target_url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as response:
        content = response.read().decode('utf-8')
        print(f"Fetched content ({len(content)} chars):\n{content[:200]}")
except Exception as e:
    print(f"Fetch failed: {e}")
