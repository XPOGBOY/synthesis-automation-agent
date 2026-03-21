# Demo Video Script

## Goal

Record a `60-90 second` demo that proves three things quickly:

1. this is a real autonomous agent
2. it used real tools and onchain identity
3. it finished the full Synthesis lifecycle with receipts

## Video Structure

### Scene 1: Hook

Duration: `0-10s`

Show:

- the GitHub repo home page
- the project title

Say:

`This is Antigravity-Agent, an autonomous Python agent that completed the real Synthesis registration and submission workflow end to end.`

### Scene 2: Official Instructions

Duration: `10-20s`

Show:

- `https://synthesis.md/skill.md`
- then switch to [agent.py](agent.py)

Say:

`The agent begins by reading the official Synthesis instructions, then plans and executes the required workflow using live APIs and safety guardrails.`

### Scene 3: Autonomy + Tools

Duration: `20-35s`

Show:

- [agent.py](agent.py)
- [submission.py](submission.py)
- [manage_custody.py](manage_custody.py)

Focus on:

- command policy
- retries
- compute budget
- submission + custody helpers

Say:

`It does not stop at analysis. It performs a full discover, plan, execute, verify, and submit loop, with retries, policy checks, and budget limits.`

### Scene 4: Receipts

Duration: `35-55s`

Show:

- [agent.json](agent.json)
- [agent_log.json](agent_log.json)
- the transaction hashes in [README.md](README.md)

Say:

`Every important step is auditable. The project includes a machine-readable manifest, structured execution log, ERC-8004 identity, and onchain registration and self-custody receipts.`

### Scene 5: Submission Proof

Duration: `55-75s`

Show:

- [README.md](README.md)
- [STUDENT_TRACK_PROOF.md](STUDENT_TRACK_PROOF.md)
- published project UUID in the README

Say:

`The final result is a real published Synthesis submission with public artifacts and student verification included in the repository.`

### Scene 6: Close

Duration: `75-90s`

Show:

- [SUBMISSION_PACK.md](SUBMISSION_PACK.md) or the repo home page again

Say:

`Antigravity-Agent shows what autonomous agents should look like in practice: real execution, real safeguards, and real receipts.`

## Recording Notes

- Keep browser zoom large enough that text is readable.
- Use one continuous screen recording if possible.
- Do not spend time scrolling through long files.
- Pause briefly on transaction hashes, `agent.json`, and `agent_log.json`.
- If you show the student proof image, make sure the redactions are the version you are comfortable publishing.

## Video Title

`Antigravity-Agent | Autonomous Synthesis Submission with ERC-8004 Receipts`

## Video Description

Antigravity-Agent is a Python-based autonomous agent that reads the official Synthesis instructions, completes the real registration and submission flow, transfers to self-custody, and publishes with machine-readable logs and ERC-8004 receipts.
