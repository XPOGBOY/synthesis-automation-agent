import argparse
import json

from synthesis_client import SynthesisClient, get_required_env, load_env


TRACKS = {
    "let_the_agent_cook": "10bd47fac07e4f85bda33ba482695b24",
    "agents_with_receipts": "3bf41be958da497bbb69f1a150c76af9",
    "student_founders_bet": "f467eea3352b4a289814a522377fcef6",
}


DEFAULT_PROJECT_NAME = "Antigravity-Agent"
DEFAULT_REPO_URL = "https://github.com/XPOGBOY/synthesis-automation-agent"
DEFAULT_DESCRIPTION = (
    "An autonomous Python agent that reads the official Synthesis skill file, "
    "plans the required registration workflow, executes real API actions, "
    "self-corrects after failures, transfers to self-custody, and publishes "
    "a live hackathon submission."
)
DEFAULT_PROBLEM_STATEMENT = (
    "Hackathon builders lose time and reliability to manual registration, "
    "submission overhead, and brittle setup steps. Antigravity-Agent turns the "
    "full discover-plan-execute-verify-submit loop into a verifiable autonomous "
    "workflow with guardrails, receipts, and onchain identity."
)
DEFAULT_CONVERSATION_LOG = (
    "Human asked the agent to join Synthesis and complete the full submission "
    "workflow. The agent fetched the official skill file, parsed the steps, "
    "executed registration, diagnosed failures, transferred to self-custody, "
    "and published the project with receipts."
)
DEFAULT_METADATA = {
    "agentFramework": "other",
    "agentFrameworkOther": "Custom Python orchestration loop",
    "agentHarness": "other",
    "agentHarnessOther": "python-daemon",
    "model": "gemini-1.5-flash",
    "skills": [
        "manual-ingestion",
        "command-execution",
        "self-correction",
        "onchain-identity",
    ],
    "tools": [
        "python-daemon",
        "urllib.request",
        "subprocess",
        "Gemini generateContent API",
        "Synthesis / Devfolio REST API",
        "Base / ERC-8004",
    ],
    "helpfulResources": [
        "https://synthesis.md/skill.md",
        "https://synthesis.devfolio.co/submission/skill.md",
    ],
    "intention": "continuing",
    "intentionNotes": (
        "Continue evolving the agent into a reusable operator for real-world "
        "agent onboarding, submission, and trust-aware execution."
    ),
}


def build_create_payload(team_uuid: str) -> dict:
    return {
        "teamUUID": team_uuid,
        "name": DEFAULT_PROJECT_NAME,
        "description": DEFAULT_DESCRIPTION,
        "problemStatement": DEFAULT_PROBLEM_STATEMENT,
        "repoURL": DEFAULT_REPO_URL,
        "trackUUIDs": list(TRACKS.values()),
        "conversationLog": DEFAULT_CONVERSATION_LOG,
        "submissionMetadata": DEFAULT_METADATA,
    }


def build_update_payload(
    video_url: str = "",
    cover_image_url: str = "",
    picture_urls: list | None = None,
) -> dict:
    payload = {
        "name": DEFAULT_PROJECT_NAME,
        "description": DEFAULT_DESCRIPTION,
        "problemStatement": DEFAULT_PROBLEM_STATEMENT,
        "repoURL": DEFAULT_REPO_URL,
        "submissionMetadata": DEFAULT_METADATA,
    }
    if video_url:
        payload["videoURL"] = video_url
    if cover_image_url:
        payload["coverImageURL"] = cover_image_url
    if picture_urls:
        payload["pictures"] = picture_urls[0]
    return payload


def print_json(data: dict) -> None:
    print(json.dumps(data, indent=2))


def main() -> int:
    load_env()

    parser = argparse.ArgumentParser(description="Manage Synthesis project submission.")
    parser.add_argument("--create", action="store_true", help="Create a new project draft.")
    parser.add_argument("--update", metavar="PROJECT_UUID", help="Update an existing draft.")
    parser.add_argument("--publish", metavar="PROJECT_UUID", help="Publish an existing project.")
    parser.add_argument("--get", metavar="PROJECT_UUID", help="Fetch a project for verification.")
    parser.add_argument("--video-url", default="", help="Optional video URL to attach on update.")
    parser.add_argument("--cover-image-url", default="", help="Optional cover image URL to attach on update.")
    parser.add_argument(
        "--picture-url",
        action="append",
        default=[],
        help="Optional picture URL to attach on update. Repeat to add multiple.",
    )
    args = parser.parse_args()

    requested_actions = sum(
        bool(value) for value in [args.create, args.update, args.publish, args.get]
    )
    if requested_actions != 1:
        parser.error("Choose exactly one action: --create, --update, --publish, or --get.")

    client = SynthesisClient(api_key=get_required_env("SYNTHESIS_API_KEY"))

    try:
        if args.create:
            team_uuid = get_required_env("SYNTHESIS_TEAM_UUID")
            response = client.request("POST", "/projects", build_create_payload(team_uuid))
            print("Project draft created successfully.")
            print_json(response)
            return 0

        if args.update:
            response = client.request(
                "POST",
                f"/projects/{args.update}",
                build_update_payload(
                    video_url=args.video_url,
                    cover_image_url=args.cover_image_url,
                    picture_urls=args.picture_url,
                ),
            )
            print("Project updated successfully.")
            print_json(response)
            return 0

        if args.publish:
            response = client.request("POST", f"/projects/{args.publish}/publish")
            print("Project published successfully.")
            print_json(response)
            return 0

        response = client.request("GET", f"/projects/{args.get}")
        print("Project fetched successfully.")
        print_json(response)
        return 0
    except Exception as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
