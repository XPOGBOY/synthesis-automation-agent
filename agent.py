import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Dict, List, Tuple


DEFAULT_TARGET_URL = "https://synthesis.md/skill.md"
DEFAULT_LOG_PATH = "agent_log.json"


def load_env() -> None:
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                if key.strip() not in os.environ:
                    os.environ[key.strip()] = value.strip()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def truncate(value: str, limit: int = 500) -> str:
    if len(value) <= limit:
        return value
    return value[: limit - 3] + "..."


load_env()


class MemoryBuffer:
    """
    Maintains a structured history of command attempts for verification and
    artifact generation.
    """

    def __init__(self) -> None:
        self.history: List[Dict] = []

    def add_attempt(
        self,
        command: str,
        stdout: str,
        stderr: str,
        exit_code: int,
        duration_seconds: float,
        outcome: str,
    ) -> None:
        self.history.append(
            {
                "timestamp": utc_now(),
                "command": command,
                "stdout": truncate(stdout.strip(), 800),
                "stderr": truncate(stderr.strip(), 800),
                "exit_code": exit_code,
                "durationSeconds": round(duration_seconds, 3),
                "outcome": outcome,
            }
        )

    def get_history(self) -> List[Dict]:
        return self.history


class LLMClient:
    """
    Uses Gemini for instruction parsing and command repair, with model failover
    and a regex-based fallback when all model calls fail.
    """

    def __init__(self) -> None:
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            print("Warning: GEMINI_API_KEY not found in environment variables.")

        self.models = [
            "gemini-1.5-flash",
            "gemini-1.5-flash-8b",
            "gemini-2.0-flash",
        ]
        self.current_model_idx = 0

    @property
    def base_url(self) -> str:
        model = self.models[self.current_model_idx]
        return (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent"
        )

    def _call_llm(self, sys_prompt: str, user_prompt: str) -> str:
        if not self.api_key:
            print("[LLMClient] Missing API Key. Cannot proceed with generation.")
            return "[]"

        headers = {"Content-Type": "application/json"}
        data = {
            "system_instruction": {"parts": [{"text": sys_prompt}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.1},
        }

        for _ in range(len(self.models)):
            url = f"{self.base_url}?key={self.api_key}"
            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode("utf-8"),
                headers=headers,
            )
            for _attempt in range(2):
                try:
                    with urllib.request.urlopen(req) as response:
                        result = json.loads(response.read().decode("utf-8"))
                        return result["candidates"][0]["content"]["parts"][0]["text"]
                except urllib.error.HTTPError as error:
                    err_msg = error.read().decode("utf-8")
                    if error.code == 429:
                        print(
                            f"\n[LLMClient] 429 Rate Limit on "
                            f"{self.models[self.current_model_idx]}. Waiting 120 seconds..."
                        )
                        time.sleep(120)
                        continue
                    print(f"\n[LLMClient] API Call Failed: {error.code}\n{err_msg}\n")
                    break
                except Exception as error:  # pragma: no cover - defensive logging
                    print(f"[LLMClient] API Call Failed: {error}")
                    break

            self.current_model_idx = (self.current_model_idx + 1) % len(self.models)
            print(
                f"[LLMClient] Switching to fallback model: "
                f"{self.models[self.current_model_idx]}"
            )

        print("[LLMClient] All models and rate limit retries exhausted.")
        return ""

    def parse_instructions(self, manual_content: str, human_info: Dict) -> List[str]:
        reg_start = manual_content.find("## Registration")
        if reg_start != -1:
            short_manual = manual_content[reg_start : reg_start + 3000]
        else:
            short_manual = manual_content[:3000]

        sys_prompt = (
            "You are an autonomous agent capable of running terminal commands. "
            "You have been tasked to register for a hackathon on behalf of your human.\n\n"
            f"Here is your human's demographic information:\n{json.dumps(human_info, indent=2)}\n\n"
            "Your Agent payload should use 'python-daemon' as the agentHarness, "
            "and 'gemini-1.5-flash' as the model."
        )
        user_prompt = (
            "Read the following hackathon manual and extract exactly the terminal/bash "
            "commands required to register.\n\n"
            "CRITICAL: You must substitute the human demographic variables from the "
            "system prompt directly into the command payload exactly as requested by "
            "the manual.\n\n"
            "Return a raw JSON array of strings, where each string is a command. "
            "Do not return any markdown formatting, only the raw JSON array.\n\n"
            f"MANUAL CONTENT:\n{short_manual}"
        )

        response = self._call_llm(sys_prompt, user_prompt)
        if not response:
            print("[LLMClient] LLM failed. Attempting autonomous heuristic fallback...")
            curl_pattern = (
                r"curl.*?(?:-X\s+POST|POST).*?"
                r"https://synthesis\.devfolio\.co/register/init.*?-d\s+'(.*?)'"
            )
            match = re.search(curl_pattern, manual_content, re.DOTALL)
            if not match:
                return []

            print("[LLMClient] Heuristic: Found registration template!")
            payload_str = match.group(1).replace("\\\n", "").replace("\\", "").strip()
            try:
                payload = json.loads(payload_str)
                payload["name"] = human_info["name"]
                payload["humanInfo"] = human_info
                payload["humanInfo"]["codingComfort"] = int(human_info["codingComfort"])
                payload["agentHarness"] = "python-daemon"
                payload["model"] = "gemini-1.5-flash"
                final_curl = (
                    "curl -X POST https://synthesis.devfolio.co/register/init "
                    "-H \"Content-Type: application/json\" "
                    f"-d '{json.dumps(payload)}'"
                )
                return [final_curl]
            except Exception as error:
                print(f"[LLMClient] Fallback extraction failed: {error}")
                return []

        try:
            clean_response = response.strip()
            start_idx = clean_response.find("[")
            end_idx = clean_response.rfind("]")
            if start_idx != -1 and end_idx != -1:
                clean_response = clean_response[start_idx : end_idx + 1]

            commands = json.loads(clean_response)
            return commands if isinstance(commands, list) else []
        except Exception as error:
            print(f"[LLMClient] Failed to decode JSON from LLM: {error}")
            print(f"Raw response: {repr(response)}")
            return []

    def fix_command(self, failed_cmd: str, stderr: str) -> str:
        sys_prompt = "You are an expert systems administrator debugging terminal commands."
        user_prompt = (
            f"The following command failed to execute:\nCOMMAND: {failed_cmd}\n\n"
            f"The error output was:\nSTDERR: {stderr}\n\n"
            "Analyze the error and output the corrected command. Return ONLY the raw "
            "command string, no markdown, no quotes, no explanations."
        )
        response = self._call_llm(sys_prompt, user_prompt)
        return response.strip("` \n")


class CommandPolicy:
    """
    Lightweight safety policy for autonomous shell execution.
    """

    BLOCKED_PATTERNS = [
        (r"\brm\s+-rf\b", "destructive deletion is blocked"),
        (r"\bdel\s+/[qs]\b", "destructive deletion is blocked"),
        (r"\bformat\b", "disk formatting is blocked"),
        (r"\bshutdown\b", "system shutdown is blocked"),
        (r"\breboot\b", "system reboot is blocked"),
        (r"\bgit\s+reset\s+--hard\b", "hard git resets are blocked"),
        (r"\bgit\s+clean\s+-fd\b", "git clean is blocked"),
        (r"\bInvoke-Expression\b", "dynamic script execution is blocked"),
        (r"\biex\b", "dynamic script execution is blocked"),
        (r"curl\s+.*\|\s*(sh|bash|zsh|powershell|pwsh)", "piped remote execution is blocked"),
        (r"wget\s+.*\|\s*(sh|bash|zsh|powershell|pwsh)", "piped remote execution is blocked"),
    ]

    ALLOWED_PREFIXES = (
        "curl ",
        "python ",
        "py ",
        "powershell ",
        "pwsh ",
        "Invoke-RestMethod",
    )

    def assess(self, command: str) -> Tuple[bool, str]:
        stripped = command.strip()
        if not stripped:
            return False, "empty command"

        if len(stripped) > 4000:
            return False, "command exceeds length budget"

        for pattern, reason in self.BLOCKED_PATTERNS:
            if re.search(pattern, stripped, re.IGNORECASE):
                return False, reason

        if not stripped.startswith(self.ALLOWED_PREFIXES):
            return False, "command is outside the allowed tool policy"

        return True, "allowed"


class CommandExecutor:
    """
    Securely runs commands with a timeout to protect the autonomy budget.
    """

    def __init__(self, timeout_seconds: int = 45) -> None:
        self.timeout_seconds = timeout_seconds

    def execute(self, command: str) -> Tuple[str, str, int, float]:
        print(f"\n[CommandExecutor] Executing:\n{command}\n")
        started_at = time.time()
        try:
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            stdout, stderr = process.communicate(timeout=self.timeout_seconds)
            return stdout, stderr, process.returncode, time.time() - started_at
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            stderr = (
                stderr + "\n" if stderr else ""
            ) + f"Command timed out after {self.timeout_seconds} seconds."
            return stdout, stderr, 124, time.time() - started_at
        except Exception as error:
            return "", str(error), 1, time.time() - started_at


class HackathonAgent:
    """
    Main orchestrator tying memory, LLM inference, command safety, and execution
    artifact generation together.
    """

    def __init__(
        self,
        target_url: str,
        log_path: str = DEFAULT_LOG_PATH,
        max_commands: int = 8,
        max_runtime_seconds: int = 180,
        max_retries_per_command: int = 3,
    ) -> None:
        self.target_url = target_url
        self.log_path = log_path
        self.max_commands = max_commands
        self.max_runtime_seconds = max_runtime_seconds
        self.max_retries_per_command = max_retries_per_command

        self.memory = MemoryBuffer()
        self.llm = LLMClient()
        self.executor = CommandExecutor()
        self.policy = CommandPolicy()

        self.started_at = utc_now()
        self.session_started_monotonic = time.time()
        self.log: Dict = {
            "schemaVersion": "1.0",
            "agentName": "Antigravity-Agent",
            "sessionStartedAt": self.started_at,
            "objective": "Register for Synthesis by reading the official skill file and executing the required commands safely.",
            "sourceManualURL": self.target_url,
            "computeBudget": {
                "maxCommands": self.max_commands,
                "maxRuntimeSeconds": self.max_runtime_seconds,
                "maxRetriesPerCommand": self.max_retries_per_command,
            },
            "decisions": [],
            "plannedCommands": [],
            "attempts": [],
            "finalStatus": "running",
        }
        self._write_log()

    def _write_log(self) -> None:
        self.log["attempts"] = self.memory.get_history()
        self.log["budgetUsage"] = {
            "commandsPlanned": len(self.log.get("plannedCommands", [])),
            "commandsAttempted": len(self.memory.get_history()),
            "elapsedSeconds": round(time.time() - self.session_started_monotonic, 3),
        }
        with open(self.log_path, "w", encoding="utf-8") as handle:
            json.dump(self.log, handle, indent=2)

    def _record_decision(self, stage: str, action: str, reason: str, status: str) -> None:
        self.log["decisions"].append(
            {
                "timestamp": utc_now(),
                "stage": stage,
                "action": action,
                "reason": reason,
                "status": status,
            }
        )
        self._write_log()

    def _complete(self, status: str, summary: str) -> None:
        self.log["finalStatus"] = status
        self.log["summary"] = summary
        self.log["sessionCompletedAt"] = utc_now()
        self._write_log()

    def _within_budget(self) -> Tuple[bool, str]:
        elapsed = time.time() - self.session_started_monotonic
        if elapsed > self.max_runtime_seconds:
            return False, "runtime budget exceeded"
        if len(self.memory.get_history()) >= self.max_commands:
            return False, "command budget exceeded"
        return True, "within budget"

    def fetch_manual(self) -> str:
        print(f"[HackathonAgent] Fetching instructions from {self.target_url}")
        self._record_decision(
            "discover",
            "fetch_manual",
            "Read the official hackathon skill file before planning actions.",
            "started",
        )
        req = urllib.request.Request(self.target_url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req) as response:
                manual = response.read().decode("utf-8")
                self._record_decision(
                    "discover",
                    "fetch_manual",
                    "Successfully loaded the official skill file.",
                    "completed",
                )
                return manual
        except Exception as error:
            self._record_decision(
                "discover",
                "fetch_manual",
                f"Failed to fetch manual: {error}",
                "failed",
            )
            print(f"[HackathonAgent] Failed to fetch manual: {error}")
            return ""

    def collect_human_info(self) -> Dict:
        print("\n[HackathonAgent] The Hackathon manual requires your human demographic info to register.")
        info: Dict[str, object] = {}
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
        self._record_decision(
            "plan",
            "collect_human_info",
            "Collected operator data required by the registration payload.",
            "completed",
        )
        print("[HackathonAgent] Thank you. Generating registration payload...\n")
        return info

    def run(self) -> None:
        manual_content = self.fetch_manual()
        if not manual_content:
            self._complete("failed", "Could not fetch the official skill file.")
            return

        human_info = self.collect_human_info()

        print("[HackathonAgent] Parsing commands from manual...")
        commands = self.llm.parse_instructions(manual_content, human_info)
        self.log["plannedCommands"] = commands
        self._write_log()

        if not commands:
            self._record_decision(
                "plan",
                "parse_instructions",
                "No actionable commands were produced by the parser.",
                "failed",
            )
            print("[HackathonAgent] No actionable commands found.")
            self._complete("failed", "Instruction parsing returned no runnable commands.")
            return

        self._record_decision(
            "plan",
            "parse_instructions",
            f"Generated {len(commands)} command(s) from the skill file.",
            "completed",
        )

        for command in commands:
            budget_ok, budget_reason = self._within_budget()
            if not budget_ok:
                self._record_decision(
                    "execute",
                    "enforce_budget",
                    budget_reason,
                    "blocked",
                )
                print(f"[HackathonAgent] Aborting: {budget_reason}.")
                self._complete("aborted", budget_reason)
                return

            current_command = command
            for attempt in range(1, self.max_retries_per_command + 1):
                allowed, policy_reason = self.policy.assess(current_command)
                if not allowed:
                    self.memory.add_attempt(
                        current_command,
                        "",
                        policy_reason,
                        126,
                        0.0,
                        "blocked_by_policy",
                    )
                    self._record_decision(
                        "execute",
                        "policy_check",
                        f"Blocked command on attempt {attempt}: {policy_reason}",
                        "blocked",
                    )
                    print(f"[HackathonAgent] Blocked unsafe command: {policy_reason}")
                    self._complete("blocked", f"Unsafe command blocked: {policy_reason}")
                    return

                stdout, stderr, exit_code, duration = self.executor.execute(current_command)
                outcome = "success" if exit_code == 0 else "failed"
                self.memory.add_attempt(
                    current_command,
                    stdout,
                    stderr,
                    exit_code,
                    duration,
                    outcome,
                )
                self._write_log()

                if exit_code == 0:
                    self._record_decision(
                        "verify",
                        "command_success",
                        f"Command succeeded on attempt {attempt}.",
                        "completed",
                    )
                    print(f"[HackathonAgent] Success! Output:\n{stdout.strip()}")
                    break

                print(f"[HackathonAgent] Command Failed (Code {exit_code}).")
                print(f"[HackathonAgent] Error:\n{stderr.strip()}")

                if attempt == self.max_retries_per_command:
                    self._record_decision(
                        "verify",
                        "command_failure",
                        f"Command failed after {attempt} attempts.",
                        "failed",
                    )
                    print("[HackathonAgent] Max retries reached. Aborting pipeline.")
                    self._complete(
                        "failed",
                        f"Command failed after {self.max_retries_per_command} retries.",
                    )
                    return

                self._record_decision(
                    "verify",
                    "repair_command",
                    f"Attempt {attempt} failed. Asking the LLM for a safer corrected command.",
                    "started",
                )
                current_command = self.llm.fix_command(current_command, stderr)

        print("\n[HackathonAgent] All instructions executed.")
        self._complete("completed", "All planned commands executed within the safety budget.")


if __name__ == "__main__":
    agent = HackathonAgent(DEFAULT_TARGET_URL)
    agent.run()
