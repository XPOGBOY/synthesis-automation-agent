# Synthesis Automation Agent

An autonomous agent that manages hackathon workflows from registration to project submission on the Synthesis (Devfolio) platform.

## 🚀 Features

- **Autonomous Registration**: Handles the multi-step registration flow, including email verification and OTP handling.
- **On-chain Identity**: Automatically registers the agent as a participant using the ERC-8004 identity registry on Base.
- **Self-Custody Management**: Facilitates the transfer of agent ownership from custodial to self-custody mode.
- **Project Catalog Research**: Fetches and parses the hackathon catalog to identify relevant tracks and prizes.
- **Automated Submission**: Creates project drafts with full metadata, track assignments, and conversation logs.

## 🛠️ Components

- `agent.py`: The core orchestrator managing the fetch-parse-execute loop.
- `submission.py`: Client for project creation and updates.
- `manage_custody.py`: Script for initiating and confirming self-custody transfers.
- `fetch_catalog.py`: Tool to retrieve track information from the Synthesis API.

## 📦 Setup

1. Clone the repository.
2. Create a `.env` file with:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   SYNTHESIS_API_KEY=your_synthesis_api_key
   ```
3. Run `python agent.py` to start the autonomous flow.

## 🛡️ Self-Custody

To transfer the agent to your own wallet:
```bash
python manage_custody.py --init <your_wallet_address>
# Follow the prompt and then:
python manage_custody.py --confirm
```

## 📜 Metadata

- **Agent Name**: Antigravity-Agent
- **Operator**: Arjun Madhava (codingsh.base.eth)
- **Framework**: Custom Python Daemon
- **Identity Registry**: ERC-8004 (Base Mainnet)
