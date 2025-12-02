# AutoGPT-Style_Workflow_Automation-Agent
# 🤖 AutoGPT-Style Workflow Automation Agent

## 🌟 Project Overview

This project implements a sophisticated, tool-augmented AI agent capable of **autonomous planning, task decomposition, and execution** of complex workflows. Utilizing a modern Python ecosystem, the agent leverages long-term vector memory and asynchronous processing to handle robust, real-world automation tasks.

The agent operates in an autonomous loop: **Think** (LLM), **Act** (Tool Call), **Observe** (Tool Result), and **Reflect** (Update Memory).

---

## 🛠️ Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Agent Core** | Python, LangChain, OpenAI | Autonomous planning, reasoning (ReAct framework), and tool selection. |
| **Long-Term Memory** | ChromaDB, OpenAI Embeddings | Persistent storage for successful task logs and learned context, enabling **self-improving task chains**. |
| **API & Tools** | FastAPI, Pydantic | Provides modular, high-performance tool endpoints with data validation (Guardrails). |
| **Asynchronous Tasks** | Celery, Redis | Manages and executes long-running operations (like web scraping) in the background. |

---

## 🚀 Key Features

* **Autonomous Planning:** Employs a ReAct-based LLM structure to break down high-level objectives into granular, executable steps.
* **Vector Memory (ChromaDB):** Uses a persistent vector store to retrieve relevant past experiences, ensuring effective context recall and optimization.
* **Modular Tooling:** Agents interact with modular tools encapsulated as FastAPI endpoints, enabling easy, scalable integration of new capabilities.
* **Asynchronous Workflows:** Integration with Celery allows the agent to initiate time-consuming tasks (e.g., scraping, data processing) without blocking the main agent execution thread.
* **Safety & Reproducibility:** Integrated input validation, execution guardrails, and detailed logging ensure safe and reliable runs.

---

## ⚙️ Setup and Installation

### 1. Prerequisites

You must have the following installed on your system:

* **Python 3.10+**
* **Redis Server:** Required for Celery to function as a message broker and result backend.
    * *Installation Tip (macOS/Linux):* `brew install redis` or `sudo apt-get install redis-server`

### 2. Get the Code

```bash
git clone <YOUR_REPO_URL> auto-agent-project
cd auto-agent-project