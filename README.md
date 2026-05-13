# Architecting Production-Ready AI Agents with Dapr

This repository contains the reference implementation for building durable, stateful AI agents using **Dapr Agents** and **Diagrid Catalyst**. Unlike standard LLM wrappers, this architecture ensures agents can survive process crashes, maintain long-term memory, and execute tools reliably.

## 🏗️ Architecture Overview
The agent is built using a **Durable Workflow** pattern. Every step the agent takes is persisted externally, allowing for:
* **Resumption Semantics:** If the service restarts, the agent picks up exactly where it left off.
* **Stateful Memory:** Conversation history is stored in a Dapr State Store rather than volatile local memory.
* **Event-Driven Coordination:** Uses Pub/Sub to handle asynchronous tasks.

## 🚀 Getting Started

### Prerequisites
* [Python 3.10+](https://www.python.org/downloads/)
* [Diagrid CLI](https://docs.diagrid.io/getting-started/install-cli)
* An LLM API Key (OpenAI, Anthropic, etc.)

### Setup
1. **Clone the repo and install dependencies:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r src/durable-shipment-agent/requirements.txt