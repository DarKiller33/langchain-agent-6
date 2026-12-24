# Autonomous Multi-Step Reasoning Agent (LangChain & LangGraph)

![Python](https://shields.io)
![LangChain](https://shields.io)
![LangGraph](https://shields.io)
![Gemini](https://shields.io)

An autonomous AI reasoning agent built with **LangChain**, **LangGraph**, and **Google Gemini (`gemini-3.5-flash-lite`)**. Unlike a standard chatbot that only predicts text, this agent analyzes user queries, decides whether external tools are required, executes multi-step tool chains, logs every intermediate reasoning step, and gracefully recovers from tool errors.

---

## Table of Contents
- [Overview & Key Capabilities](#overview--key-capabilities)
- [How It Works (Architecture)](#how-it-works-architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Step-by-Step Installation & Setup](#step-by-step-installation--setup)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Create and Activate a Virtual Environment](#2-create-and-activate-a-virtual-environment)
  - [3. Install Dependencies](#3-install-dependencies)
  - [4. Configure Environment Variables](#4-configure-environment-variables)
- [Running the Agent](#running-the-agent)
- [Verification & Test Scenarios](#verification--test-scenarios)
- [Example Runs & Logged Tool-Use Steps](#example-runs--logged-tool-use-steps)

---

## Overview & Key Capabilities

Large Language Models (LLMs) struggle with exact multi-digit arithmetic and lack real-time access to live external facts. This project bridges those limitations through structured agentic tool-use:

- **Autonomous Tool Routing:** Intelligently distinguishes between conceptual/general-knowledge questions (answered directly without wasting tool calls) and queries requiring external data or exact math.
- **Two Custom Real-World Tools:**
  1. `precise_calculator`: A safe Abstract Syntax Tree (`ast`) mathematical evaluator capable of exact arithmetic, powers, and order-of-operations calculations without arbitrary `eval()` security risks.
  2. `web_search`: A resilient information retrieval tool that queries live web search (`ddgs`) with an automatic fallback to the `wikipedia` API if search rate limits occur.
- **Multi-Step Cross-Tool Reasoning:** Capable of chaining multiple tool calls in sequence—such as searching live statistics for two entities and passing the extracted numbers into the calculator to compute exact differences.
- **Transparent Execution Traces:** Streams and logs every `Agent Decision` (tool selection + arguments), `Tool Observation` (raw output returned by the tool), and `Final Answer` in real time.
- **Graceful Error Handling:** Catches `ZeroDivisionError`, malformed mathematical syntax, empty queries, and network failures inside the tool layer, returning descriptive feedback so the agent can explain the issue rather than crashing.

---

## How It Works (Architecture)

The agent operates on a **ReAct (Reason + Act)** loop orchestrated via LangGraph (`create_agent`):

```text
┌───────────────────┐
│    User Query     │
└─────────┬─────────┘
          │
          ▼
┌───────────────────────────────────────────┐
│   LLM Reasoning Node (Gemini 3.5 Flash)   │
│  • Evaluates if internal knowledge suffices│
│  • Or selects tool(s) & formats arguments │
└─────────┬───────────────────────┬─────────┘
          │ (No Tool Needed)      │ (Tool Call Requested)
          │                       ▼
          │        ┌─────────────────────────────┐
          │        │       Tool Execution        │
          │        │  • web_search (DDGS / Wiki) │
          │        │  • precise_calculator (AST) │
          │        └──────────────┬──────────────┘
          │                       │
          │                       ▼
          │        ┌─────────────────────────────┐
          │        │   Tool Observation Logged   │
          │        │  (Feeds back into LLM loop) │
          │        └──────────────┬──────────────┘
          │                       │
          ▼◄──────────────────────┘
┌───────────────────┐
│   Final Answer    │
└───────────────────┘
```

---

## Project Structure

```text
langchain-agent-ai5/
├── agent.py            # Main LangChain/LangGraph agent, execution trace logger, and CLI test runner
├── tools.py            # Standalone tool definitions (precise_calculator & web_search) + unit tests
├── requirements.txt    # Python package dependencies
├── .env                # Local environment secrets (ignored by Git)
├── .gitignore          # Excludes .env, venv/, and __pycache__/ from version control
└── README.md           # Project documentation and verified execution logs
```

---

## Prerequisites

Before running this project on your machine, ensure you have:
- **Python 3.10 or higher** installed
- **Git** installed
- A free **Google Gemini API Key** from [Google AI Studio](https://google.com)

---

## Step-by-Step Installation & Setup

### 1. Clone the Repository
Open your terminal (Linux/WSL, macOS, or Windows PowerShell) and clone the project:

```bash
git clone https://github.com<YOUR_GITHUB_USERNAME>/langchain-agent-ai5.git
cd langchain-agent-ai5
```

### 2. Create and Activate a Virtual Environment

**On Linux / WSL Ubuntu / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```
*(Note for Ubuntu/Debian users: If `venv` is not installed, run `sudo apt update && sudo apt install -y python3-venv` first.)*

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
With `(venv)` active in your terminal, install all required libraries:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory of the project and add your Google Gemini API key:

```env
GOOGLE_API_KEY=your_actual_gemini_api_key_here
```
> **Security Note:** `.env` is listed in `.gitignore` so your API key is never committed to GitHub.

---

## Running the Agent

### Step A: Test Individual Tools (Optional)
You can verify that `precise_calculator` and `web_search` function properly on their own before launching the agent:

```bash
python tools.py
```

### Step B: Run the Interactive Agent & Automated Verification Suite
Start the agent CLI:

```bash
python agent.py
```

Once the prompt appears:
- Type **`test`** and press `Enter` to automatically run all 4 verification scenarios (direct response, single-tool math, multi-step search + calculation, and division-by-zero error recovery).
- Type **any custom question** to interact with the agent live.
- Type **`exit`** to quit.

---

## Verification & Test Scenarios

| Test Case | Prompt Type | Expected Agent Behavior |
| :--- | :--- | :--- |
| **Case 1: Direct Knowledge** | *"Explain what a PID controller is in robotics in two sentences."* | Answers directly from LLM knowledge **without** invoking any tools. |
| **Case 2: Single Tool** | *"What is 483927 multiplied by 918273, divided by 14?"* | Calls `precise_calculator` once to compute exact large-number arithmetic. |
| **Case 3: Multi-Step Chain** | *"Search for the current population of Tokyo and Mumbai, then calculate the exact difference."* | Calls `web_search` to gather statistics, then passes extracted figures to `precise_calculator`. |
| **Case 4: Error Recovery** | *"Calculate 9540 divided by 0 using the calculator tool and explain what happened."* | Tool catches `ZeroDivisionError` gracefully; agent explains the undefined result without crashing. |

---

## Example Runs & Logged Tool-Use Steps

Below is the actual terminal execution trace generated by running `python agent.py` with the `test` suite, demonstrating tool routing, intermediate observations, multi-step reasoning, and graceful error handling:

```text
<img width="1713" height="892" alt="Screenshot 2026-12-25 023440" src="https://github.com/user-attachments/assets/e0aa02d6-d3fa-4f01-b49a-22a7551fe66c" />
<img width="1653" height="862" alt="Screenshot 2026-12-25 023512" src="https://github.com/user-attachments/assets/5c39534a-f9b4-4d26-af56-faeff39b1e13" />
<img width="1657" height="862" alt="Screenshot 2026-12-25 023528" src="https://github.com/user-attachments/assets/d7f08c57-4b6b-48de-ba88-04f554a27337" />

```
