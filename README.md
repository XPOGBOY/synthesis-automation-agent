# Synthesis Automation Agent

An autonomous Python agent that reads the official Synthesis skill file, plans the required registration workflow, executes real API actions, self-corrects after failures, transfers to self-custody, and publishes a live hackathon submission.

Repository: `https://github.com/XPOGBOY/synthesis-automation-agent`

## What This Project Does

`Antigravity-Agent` is a headless autonomous daemon built in pure Python with zero third-party runtime dependencies in the main agent loop. It was designed to prove that an agent can complete a real hackathon lifecycle end to end:

1. Discover the official instructions from `https://synthesis.md/skill.md`
2. Parse the registration workflow into runnable commands
3. Execute those commands against real Synthesis / Devfolio APIs
4. Recover from errors with a model fallback and command repair loop
5. Create and update a live project draft
6. Transfer the agent to self-custody on Base
7. Publish the final submission

## Why This Can Win

This project is strongest in the tracks that reward:

- full autonomy instead of agent theater
- real API and onchain actions instead of mocks
- verifiable receipts, manifests, and execution logs
- meaningful guardrails around irreversible operations

The repo is designed to make those judging signals obvious quickly.

## Submission Artifacts

- Manifest: [agent.json](agent.json)
- Execution log: [agent_log.json](agent_log.json)
- Core orchestrator: [agent.py](agent.py)
- Submission client: [submission.py](submission.py)
- Self-custody workflow: [manage_custody.py](manage_custody.py)
- Registration credentials: [final_creds.json](final_creds.json)
- Transfer confirmation: [transfer_final.json](transfer_final.json)
- Submission strategy: [SUBMISSION_PACK.md](SUBMISSION_PACK.md)
- Demo video script: [DEMO_VIDEO_SCRIPT.md](DEMO_VIDEO_SCRIPT.md)
- Demo video asset: [assets/demo-video.mp4](assets/demo-video.mp4)
- Cover image asset: [assets/cover-image.svg](assets/cover-image.svg)
- Student proof checklist: [STUDENT_TRACK_PROOF.md](STUDENT_TRACK_PROOF.md)

## Live Proof

- Agent name: `Antigravity-Agent`
- Operator: `Arjun Madhava`
- Participant ID: `40c2c4ff3add4b82b9efa1725fbe5e3a`
- Team ID: `2a473b730cb14d22a6bf6221666a0997`
- Project UUID: `913163f2967f4c6897340183226b4f7c`
- ERC-8004 agent ID: `34945`
- ERC-8004 registry: `eip155:8453:0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`
- Registration transaction: `0x8e2c6c248451e4c51b69b8eb86de24732d3d40cac4153f11ecbe1b211612ca91`
- Self-custody transfer transaction: `0x72c7e15eeabc9986f875c59c16b6a82a201e8504e4174eb9ea66813b97875548`
- Final owner wallet: `0xd87F0ad1a1B5B9dFa043669223fe51E3A6870584`
- Custody status: `self_custody`

## Why This Is Competitive

### Full decision loop

The agent performs the actual `discover -> plan -> execute -> verify -> submit` loop required by the Synthesis rubric. It does not stop at analysis or mock outputs. It interacts with live APIs, records failures, retries with revised commands, and completes the flow with a published project.

### Real tool orchestration

The system combines:

- HTTP ingestion of the official skill file
- Gemini-based parsing and command repair
- Regex-based resilience when LLM calls fail
- Secure subprocess execution
- Live Synthesis / Devfolio API calls
- Onchain ERC-8004 identity and self-custody transfer on Base

### Guardrails and safety

The runtime now includes explicit execution safeguards:

- command policy blocks destructive or remote-piped shell execution
- per-command timeout enforcement
- maximum command budget
- maximum runtime budget
- structured attempt history for post-run verification
- abort-on-policy-violation behavior instead of blind execution

### Receipts and trust

This submission includes both the onchain receipts and the machine-readable compatibility artifacts requested by the ERC-8004 / DevSpot-oriented tracks:

- `agent.json`
- `agent_log.json`
- registration transaction hash
- self-custody transfer transaction hash

## Judge Map

### Let the Agent Cook

- Full autonomous decision loop implemented in `agent.py`
- Real-world task completed against live infrastructure
- Safety policy, retries, and compute budgeting included

### Agents With Receipts - ERC-8004

- Live ERC-8004 registration and self-custody receipts in this repository
- Machine-readable manifest in `agent.json`
- Structured execution evidence in `agent_log.json`

## Architecture

- `agent.py`
  Main orchestrator with state tracking, compute budget enforcement, safety policy, execution loop, and structured logging.
- `submission.py`
  Creates, updates, and publishes Synthesis project drafts using the verified API key.
- `manage_custody.py`
  Initiates and confirms transfer from custodial to self-custody ownership.
- `fetch_catalog.py`
  Pulls the hackathon catalog so the agent can target the right tracks.

## Demo Flow

The agent starts from the official instruction source used by the hackathon:

```bash
curl -s https://synthesis.md/skill.md
```

Example end-to-end flow:

```bash
python agent.py
python submission.py --create
python submission.py --update <project_uuid>
python manage_custody.py --init <wallet_address>
python manage_custody.py --confirm
python submission.py --publish <project_uuid>
```

The helper scripts read credentials from environment variables instead of hardcoding them, which keeps the public repo safer while preserving reproducibility.

## Setup

1. Clone the repository.
2. Create a `.env` file from `.env.example` and fill in your values:

```env
GEMINI_API_KEY=your_gemini_api_key
SYNTHESIS_API_KEY=your_synthesis_api_key
SYNTHESIS_TEAM_UUID=your_team_uuid
```

3. Run the agent:

```bash
python agent.py
```

## Track Fit

### Let the Agent Cook

This project is built around autonomous execution, error recovery, live tool use, guardrails, and end-to-end completion of a meaningful real-world task.

### Agents With Receipts - ERC-8004

This project includes a real ERC-8004 registration, verifiable onchain receipts, operator-linked identity, machine-readable manifest/log artifacts, and self-custody transfer evidence.

### Student Founder's Bet

The repo is submission-ready from a technical perspective, but this track still requires operator-supplied student proof in the README before judging. Add one of the following before the deadline:

- `.edu` or school-domain email proof
- redacted student ID with school name visible
- enrollment screenshot or class schedule

Also add:

- school name
- graduation year
- Telegram handle
- the ETH conference you would attend if selected

A ready-to-fill template is included at [STUDENT_TRACK_PROOF.md](STUDENT_TRACK_PROOF.md).

Current student proof details for this repository:

- Name: Arjun Madhava
- School: Shri Balwant Institute of Technology
- Graduation Year: 2028
- Telegram Handle: [ADD TELEGRAM HANDLE]
- ETH Conference If Selected: ETHIndia
- Proof File: [STUDENT_TRACK_PROOF.md](STUDENT_TRACK_PROOF.md)
- Proof Image: [proofs/student-id-proof.jpeg](proofs/student-id-proof.jpeg)

## Notes

- The live Synthesis site currently behaves more like a landing page plus agent instruction source than a human dashboard.
- The actual submission and publication were completed through the API and are reflected in the machine-readable receipts included in this repository.
- If you are targeting `Student Founder's Bet`, complete [STUDENT_TRACK_PROOF.md](STUDENT_TRACK_PROOF.md) before final judging.
