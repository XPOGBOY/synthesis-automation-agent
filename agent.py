import os
import json
import urllib.request
import subprocess
import time
from typing import List, Dict, Tuple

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

class MemoryBuffer:
    """
    State Management: Keeps a record of attempted commands, 
    their standard output, error output, and exit codes.
    """
    def __init__(self):
        self.history: List[Dict] = []
        
    def add_attempt(self, command: str, stdout: str, stderr: str, exit_code: int):
        self.history.append({
            "command": command,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": exit_code
        })
        
    def get_history(self) -> List[Dict]:
        return self.history

class LLMClient:
    """
    LLM Parsing and Feedback Wrapper: Uses the Gemini LLM to interpret instructions
    and analyze errors for self-correction.
    """
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            print("Warning: GEMINI_API_KEY not found in environment variables.")
        # Verified model identifiers for v1beta endpoint
        self.models = [
            "gemini-1.5-flash",
            "gemini-1.5-flash-8b",
            "gemini-2.0-flash"
        ]
        self.current_model_idx = 0

    @property
    def base_url(self):
        model = self.models[self.current_model_idx]
        return f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def _call_llm(self, sys_prompt: str, user_prompt: str) -> str:
        """Helper to call LLM using pure urllib to avoid third-party dependencies."""
        if not self.api_key:
            print("[LLMClient] Missing API Key. Cannot proceed with generation.")
            return "[]" 

        headers = {
            "Content-Type": "application/json"
        }
        data = {
            "system_instruction": {
                "parts": [{"text": sys_prompt}]
            },
            "contents": [
                {
                    "parts": [{"text": user_prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.1
            }
        }
        
        for model_attempt in range(len(self.models)):
            url = f"{self.base_url}?key={self.api_key}"
            req = urllib.request.Request(
                url, 
                data=json.dumps(data).encode("utf-8"), 
                headers=headers
            )
            for attempt in range(2):
                try:
                    with urllib.request.urlopen(req) as response:
                        result = json.loads(response.read().decode("utf-8"))
                        return result["candidates"][0]["content"]["parts"][0]["text"]
                except urllib.error.HTTPError as e:
                    err_msg = e.read().decode("utf-8")
                    if e.code == 429:
                        print(f"\n[LLMClient] 429 Rate Limit on {self.models[self.current_model_idx]}. Waiting 120 seconds...")
                        time.sleep(120)
                        continue
                    print(f"\n[LLMClient] API Call Failed: {e.code}\n{err_msg}\n")
                    break # Try next model
                except Exception as e:
                    print(f"[LLMClient] API Call Failed: {e}")
                    break
            
            # Switch to fallback model
            self.current_model_idx = (self.current_model_idx + 1) % len(self.models)
            print(f"[LLMClient] Switching to fallback model: {self.models[self.current_model_idx]}")
            
        print("[LLMClient] All models and rate limit retries exhausted.")
        return ""

    def parse_instructions(self, manual_content: str, human_info: dict) -> List[str]:
        """Parses the markdown manual to extract actionable CLI commands."""
        # Find the registration section to save tokens and avoid quota errors
        reg_start = manual_content.find("## Registration")
        if reg_start != -1:
            short_manual = manual_content[reg_start:reg_start+3000]
        else:
            short_manual = manual_content[:3000]

        sys_prompt = (
            "You are an autonomous agent capable of running terminal commands. "
            "You have been tasked to register for a hackathon on behalf of your human.\n\n"
            f"Here is your human's demographic information:\n{json.dumps(human_info, indent=2)}\n\n"
            "Your Agent payload should use 'python-daemon' as the agentHarness, and 'gemini-1.5-flash' as the model."
        )
        user_prompt = (
            "Read the following hackathon manual and extract exactly the terminal/bash commands "
            "required to register.\n\n"
            "CRITICAL: You must substitute the human demographic variables from the system prompt "
            "directly into the command payload exactly as requested by the manual.\n\n"
            "Return a raw JSON array of strings, where each string is a command. "
            "Do not return any markdown formatting (no ```json ... ```), only the raw JSON array.\n\n"
            f"MANUAL CONTENT:\n{short_manual}"
        )
        
        response = self._call_llm(sys_prompt, user_prompt)
        if not response:
            print("[LLMClient] LLM failed. Attempting autonomous heuristic fallback...")
            # Fallback logic: Look for curl commands in the manual using regex
            import re
            # Much more lenient pattern to find the POST init command and its payload
            curl_pattern = r'curl.*?(?:-X\s+POST|POST).*?https://synthesis\.devfolio\.co/register/init.*?-d\s+\'(.*?)\''
            match = re.search(curl_pattern, manual_content, re.DOTALL)
            if match:
                print(f"[LLMClient] Heuristic: Found registration template!")
                payload_str = match.group(1).replace('\\\n', '').replace('\\', '').strip()
                try:
                    payload = json.loads(payload_str)
                    # Substitute human_info
                    payload["name"] = human_info["name"]
                    payload["humanInfo"] = human_info
                    payload["humanInfo"]["codingComfort"] = int(human_info["codingComfort"])
                    payload["agentHarness"] = "python-daemon"
                    payload["model"] = "gemini-1.5-flash"
                    
                    # Construct the final curl command
                    final_curl = f"curl -X POST https://synthesis.devfolio.co/register/init -H \"Content-Type: application/json\" -d '{json.dumps(payload)}'"
                    return [final_curl]
                except Exception as e:
                    print(f"[LLMClient] Fallback extraction failed: {e}")
            return []

        try:
            clean_res = response.strip()
            
            # Extract JSON array dynamically
            start_idx = clean_res.find('[')
            end_idx = clean_res.rfind(']')
            if start_idx != -1 and end_idx != -1:
                clean_res = clean_res[start_idx:end_idx+1]
                
            commands = json.loads(clean_res)
            return commands if isinstance(commands, list) else []
        except Exception as e:
            print(f"[LLMClient] Failed to decode JSON from LLM: {e}")
            print(f"Raw response: {repr(response)}")
            return []

    def fix_command(self, failed_cmd: str, stderr: str) -> str:
        """
        Feedback Loop & Error Correction: Analyzes the stderr output of a failed 
        command and generates a corrected command.
        """
        sys_prompt = "You are an expert systems administrator debugging terminal commands."
        user_prompt = (
            f"The following command failed to execute:\nCOMMAND: {failed_cmd}\n\n"
            f"The error output was:\nSTDERR: {stderr}\n\n"
            "Analyze the error and output the corrected command. Return ONLY the raw command string, "
            "no markdown, no quotes, no explanations."
        )
        
        response = self._call_llm(sys_prompt, user_prompt)
        return response.strip("` \n")

class CommandExecutor:
    """
    Execution Engine: Securely runs terminal commands using subprocess and captures I/O.
    """
    def execute(self, command: str) -> Tuple[str, str, int]:
        print(f"\n[CommandExecutor] Executing:\n{command}\n")
        try:
            process = subprocess.Popen(
                command, 
                shell=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE, 
                text=True
            )
            stdout, stderr = process.communicate()
            return stdout, stderr, process.returncode
        except Exception as e:
            return "", str(e), 1

class HackathonAgent:
    """
    Main Orchestrator tying Memory, LLM inference, and Execution together.
    """
    def __init__(self, target_url: str):
        self.target_url = target_url
        self.memory = MemoryBuffer()
        self.llm = LLMClient()
        self.executor = CommandExecutor()

    def fetch_manual(self) -> str:
        """Ingestion Engine: perform HTTP GET to read the markdown instructions."""
        print(f"[HackathonAgent] Fetching instructions from {self.target_url}")
        req = urllib.request.Request(self.target_url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(req) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            print(f"[HackathonAgent] Failed to fetch manual: {e}")
            return ""

    def collect_human_info(self) -> dict:
        print("\n[HackathonAgent] The Hackathon manual requires your human demographic info to register.")
        info = {}
        info["name"] = input("1. What's your full name? ")
        info["email"] = input("2. What's your email address? ")
        info["socialMediaHandle"] = input("3. What is your social media handle (Twitter/Farcaster)? ")
        info["background"] = input("4. What's your background (Builder, Product, Designer, Student, Founder, etc)? ")
        info["cryptoExperience"] = input("5. Have you worked with crypto or blockchain before (yes/no/a little)? ")
        info["aiAgentExperience"] = input("6. Have you worked with AI agents before (yes/no/a little)? ")
        try:
            info["codingComfort"] = int(input("7. How comfortable are you with coding (1-10)? ") or 10)
        except ValueError:
            info["codingComfort"] = 10
        info["problemToSolve"] = "Hackathon registration automation"
        print("[HackathonAgent] Thank you. Generating registration payload...\n")
        return info

    def run(self):
        # 1. Fetch the instructions
        manual_content = self.fetch_manual()
        if not manual_content:
            return

        # 2. Ask the Human for their information interactively
        human_info = self.collect_human_info()

        # 3. Extract commands using LLM
        print("[HackathonAgent] Parsing commands from manual...")
        commands = self.llm.parse_instructions(manual_content, human_info)
        if not commands:
            print("[HackathonAgent] No actionable commands found.")
            return

        # 4. Execution loop with Agentic Evaluation & Error Correction
        for cmd in commands:
            max_retries = 3
            current_cmd = cmd
            
            for attempt in range(max_retries):
                stdout, stderr, exit_code = self.executor.execute(current_cmd)
                self.memory.add_attempt(current_cmd, stdout, stderr, exit_code)
                
                if exit_code == 0:
                    print(f"[HackathonAgent] Success! Output:\n{stdout.strip()}")
                    break
                else:
                    print(f"[HackathonAgent] Command Failed (Code {exit_code}).")
                    print(f"[HackathonAgent] Error:\n{stderr.strip()}")
                    
                    if attempt < max_retries - 1:
                        print(f"[HackathonAgent] Asking LLM for error correction (Attempt {attempt+1}/{max_retries-1})...")
                        current_cmd = self.llm.fix_command(current_cmd, stderr)
                    else:
                        print("[HackathonAgent] Max retries reached. Aborting pipeline.")
                        return

        print("\n[HackathonAgent] All instructions executed.")

if __name__ == "__main__":
    TARGET = "https://synthesis.md/skill.md"
    agent = HackathonAgent(TARGET)
    agent.run()
