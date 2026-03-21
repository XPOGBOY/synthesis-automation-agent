# Submission Pack

## One-Line Pitch

Antigravity-Agent is an autonomous Python agent that reads the official Synthesis instructions, completes the real registration and submission workflow end to end, and proves every critical step with logs, guardrails, and ERC-8004 receipts.

## Why This Matters

Most "autonomous agents" stop at planning, mock tool calls, or toy demos. Real users need agents that can handle messy operational workflows, recover from failures, and leave behind enough evidence to be trusted. This project turns a brittle human process into a verifiable autonomous loop.

## Problem Statement

Hackathon builders lose time and reliability to manual onboarding, fragmented instructions, expired flows, and fragile submission steps. The current process assumes a careful human operator at every stage. Antigravity-Agent solves that by autonomously ingesting the official instructions, planning the workflow, executing live actions, diagnosing failures, retrying safely, transferring to self-custody, and publishing the final result with receipts.

## Best-Fit Tracks

- `Let the Agent Cook — No Humans Required`
- `Agents With Receipts — ERC-8004`
- `Student Founder's Bet` if the proof file is completed before judging

## What Judges Should Notice

- The agent completes a full `discover -> plan -> execute -> verify -> submit` loop.
- The project interacts with real external systems instead of mocks.
- Failed steps are logged, diagnosed, and repaired instead of hidden.
- The submission includes machine-readable manifest and execution log artifacts.
- The agent identity and self-custody transfer are backed by real onchain transactions.

## Demo Script

1. Start at the Synthesis instruction source: `https://synthesis.md/skill.md`
2. Show how the agent fetches and parses the official skill file.
3. Walk through the live registration flow and the resulting identity artifacts.
4. Show the project submission workflow in `submission.py`.
5. Show the self-custody transfer workflow in `manage_custody.py`.
6. Open `agent_log.json` and highlight the failed publish diagnosis and corrected wallet transfer.
7. Open `agent.json` and point to the ERC-8004 identity, operator wallet, tools, and guardrails.
8. Close with the published project UUID and onchain transaction hashes from the README.

Full recording script:

- `DEMO_VIDEO_SCRIPT.md`

## Short Demo Voiceover

This project answers a simple question: can an autonomous agent complete a real hackathon lifecycle, not just talk about it? Antigravity-Agent reads the official Synthesis instructions, plans the required actions, executes against live APIs, repairs failures, transfers itself to self-custody, and publishes the final submission. The important part is not just that it works, but that every meaningful action is auditable through structured logs, guardrails, and onchain receipts.

## Tweet Draft

Built `Antigravity-Agent` for @synthesis_md: an autonomous Python agent that reads the official skill file, executes the real registration + submission flow, repairs failures, transfers to self-custody, and publishes with ERC-8004 receipts. Repo + artifacts: https://github.com/XPOGBOY/synthesis-automation-agent

## Cover Image Asset

Use this repo asset for your submission cover image:

- `assets/cover-image.svg`

## Demo Video Asset

Use this repo asset for your submission video once pushed:

- `assets/demo-video.mp4`
