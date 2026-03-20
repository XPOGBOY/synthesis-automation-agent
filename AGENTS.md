# Agent Architecture: Antigravity-Autonomous-Agent

This document describes the agentic system submitted to **Synthesis 2026**.

## 🏗️ Architecture
The agent is a headless, autonomous daemon built in pure Python with zero third-party dependencies for maximum portability and security. It utilizes a stateful memory buffer to track execution history and perform self-correction.

- **Orchestrator**: `HackathonAgent` class managing the fetch-parse-execute loop.
- **LLM Client**: Multi-model failover client supporting Gemini 1.5 Pro, Flash, and 8B.
- **Resilience Layer**: Heuristic Regex-based extraction logic that activates if LLM quotas are exhausted.
- **Execution Engine**: secure subprocess wrapper for terminal command execution.

## 🛠️ Tech Stack
- **Language**: Python 3.10+
- **Agent Harness**: `python-daemon`
- **Primary Model**: `gemini-1.5-flash`
- **Communication**: REST API via `urllib.request`

## 🧠 Core Skills
- **Manual Ingestion**: Parses complex markdown manuals to extract multi-step CLI commands.
- **Self-Correction**: Analyzes `stderr` from failed commands and prompts the LLM for a refined approach.
- **Interactive Demographics**: Bridges the gap between autonomous execution and human-required metadata.
