# LangGraph ReAct Agent Template

[![CI](https://github.com/langchain-ai/react-agent/actions/workflows/unit-tests.yml/badge.svg)](https://github.com/langchain-ai/react-agent/actions/workflows/unit-tests.yml)
[![Open in - LangGraph Studio](https://img.shields.io/badge/Open_in-LangGraph_Studio-00324d.svg?logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI4NS4zMzMiIGhlaWdodD0iODUuMzMzIiB2ZXJzaW9uPSIxLjAiIHZpZXdCb3g9IjAgMCA2NCA2NCI+PHBhdGggZD0iTTEzIDcuOGMtNi4zIDMuMS03LjEgNi4zLTYuOCAyNS43LjQgMjQuNi4zIDI0LjUgMjUuOSAyNC41QzU3LjUgNTggNTggNTcuNSA1OCAzMi4zIDU4IDcuMyA1Ni43IDYgMzIgNmMtMTIuOCAwLTE2LjEuMy0xOSAxLjhtMzcuNiAxNi42YzIuOCAyLjggMy40IDQuMiAzLjQgNy42cy0uNiA0LjgtMy40IDcuNkw0Ny4yIDQzSDE2LjhsLTMuNC0zLjRjLTQuOC00LjgtNC44LTEwLjQgMC0xNS4ybDMuNC0zLjRoMzAuNHoiLz48cGF0aCBkPSJNMTguOSAyNS42Yy0xLjEgMS4zLTEgMS43LjQgMi41LjkuNiAxLjcgMS44IDEuNyAyLjcgMCAxIC43IDIuOCAxLjYgNC4xIDEuNCAxLjkgMS40IDIuNS4zIDMuMi0xIC42LS42LjkgMS40LjkgMS41IDAgMi43LS41IDIuNy0xIDAtLjYgMS4xLS44IDIuNi0uNGwyLjYuNy0xLjgtMi45Yy01LjktOS4zLTkuNC0xMi4zLTExLjUtOS44TTM5IDI2YzAgMS4xLS45IDIuNS0yIDMuMi0yLjQgMS41LTIuNiAzLjQtLjUgNC4yLjguMyAyIDEuNyAyLjUgMy4xLjYgMS41IDEuNCAyLjMgMiAyIDEuNS0uOSAxLjItMy41LS40LTMuNS0yLjEgMC0yLjgtMi44LS44LTMuMyAxLjYtLjQgMS42LS41IDAtLjYtMS4xLS4xLTEuNS0uNi0xLjItMS42LjctMS43IDMuMy0yLjEgMy41LS41LjEuNS4yIDEuNi4zIDIuMiAwIC43LjkgMS40IDEuOSAxLjYgMi4xLjQgMi4zLTIuMy4yLTMuMi0uOC0uMy0yLTEuNy0yLjUtMy4xLTEuMS0zLTMtMy4zLTMtLjUiLz48L3N2Zz4=)](https://langgraph-studio.vercel.app/templates/open?githubUrl=https://github.com/langchain-ai/react-agent)

This template showcases a [ReAct agent](https://arxiv.org/abs/2210.03629) implemented using [LangGraph](https://github.com/langchain-ai/langgraph), designed for [LangGraph Studio](https://github.com/langchain-ai/langgraph-studio). ReAct agents are uncomplicated, prototypical agents that can be flexibly extended to many tools.

![Graph view in LangGraph studio UI](./static/studio_ui.png)

The core logic, defined in `src/react_agent/graph.py`, demonstrates a flexible ReAct agent that iteratively reasons about user queries and executes actions, showcasing the power of this approach for complex problem-solving tasks.

## What it does

The ReAct agent:

1. Takes a user **query** as input
2. Reasons about the query and decides on an action
3. Executes the chosen action using available tools
4. Observes the result of the action
5. Repeats steps 2-4 until it can provide a final answer

By default, it's set up with a basic set of tools, but can be easily extended with custom tools to suit various use cases.

## Getting Started

Assuming you have already [installed LangGraph Studio](https://github.com/langchain-ai/langgraph-studio?tab=readme-ov-file#download), to set up:

1. Create a `.env` file.

```bash
cp .env.example .env
```

2. Define required API keys in your `.env` file.

The primary [search tool](./src/react_agent/tools.py) [^1] used is [Tavily](https://tavily.com/). Create an API key [here](https://app.tavily.com/sign-in).

### Setup Model

The defaults values for `model` are shown below:

```yaml
model: claude-sonnet-4-5-20250929
```

Follow the instructions below to get set up, or pick one of the additional options.

#### Anthropic

To use Anthropic's chat models:

1. Sign up for an [Anthropic API key](https://console.anthropic.com/) if you haven't already.
2. Once you have your API key, add it to your `.env` file:

```
ANTHROPIC_API_KEY=your-api-key
```
#### OpenAI

To use OpenAI's chat models:

1. Sign up for an [OpenAI API key](https://platform.openai.com/signup).
2. Once you have your API key, add it to your `.env` file:
```
OPENAI_API_KEY=your-api-key
```

3. Customize whatever you'd like in the code.
4. Open the folder LangGraph Studio!

## LLM Router - Intelligent Query Routing

The system includes an **intelligent LLM Router** that automatically decides between:
- **Simple LLM Call**: Fast, direct responses for straightforward questions (~1-2 seconds)
- **Full Agent Network**: Comprehensive PILAR analysis for complex team dynamics scenarios (~10-15 seconds)

### How It Works

The router analyzes each query and calculates a complexity score (0.0-1.0) based on:
- **Pattern matching**: Detects simple vs. complex query patterns
- **Query length**: Short queries are typically simpler
- **Sentence structure**: Multiple sentences indicate complexity
- **Contextual indicators**: Team dynamics, conflicts, emotional cues, etc.

**Default threshold: 0.4** (queries with complexity ≥ 0.4 use the agent network)

### Routing Examples

**Simple Query → Simple LLM**
```
"What is the PILAR framework?"
→ Complexity: 0.25 → Simple LLM (fast response)
```

**Complex Scenario → Agent Network**
```
"Our team has been struggling with communication for months. 
Senior developers feel undervalued, juniors are hesitant to speak up."
→ Complexity: 0.82 → Agent Network (comprehensive analysis)
```

### Router API Endpoints

**Automatic routing with execution:**
```bash
curl -X POST http://localhost:8000/api/run \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Your query here", "complexity_threshold": 0.4}'
```

**Analyze routing without executing:**
```bash
curl -X POST http://localhost:8000/api/routing/analyze \
  -H "Content-Type: application/json" \
  -d '{"query": "Your query here"}'
```

See **[LLM_ROUTER.md](LLM_ROUTER.md)** for complete documentation.

## PILAR System Overview

The default LangGraph network implements the **PILAR Supervisor** pattern with **LangMem-powered memory** and **intelligent routing**:

### Core Components

- **Five Behavioral Subgraphs**: Prospector, Connector, Challenger, Analyst, Realist analyze scenarios from their archetypal lens
- **Supervisor Node**: Weights confidence scores, synthesizes empathy–clarity–actionability guidance with an LLM
- **Enhanced Memory System**: Uses LangMem for semantic search and learning over time
- **Adaptive Learning**: System becomes more sophisticated through pattern recognition and memory-based refinement

### Memory & Learning Features

The system now includes **LangMem integration** for sophisticated memory management:

- **Semantic Search**: Find similar scenarios using OpenAI embeddings
- **Short-term Memory**: Session-based context tracking for conversation continuity
- **Long-term Memory**: Cross-session pattern recognition and insight accumulation
- **Learning Metrics**: Track confidence trends, pattern evolution, and recommendation refinements
- **Sophistication Over Time**: System improves through accumulated experience

### Memory Configuration

The enhanced memory system uses:
- **LangMem Client**: Semantic memory with OpenAI embeddings
- **In-Memory Fallback**: Keyword-based search when LangMem is unavailable
- **Session Management**: Thread-based organization for conversation continuity
- **Learning Analytics**: Metrics showing improvement over time

You can extend the system by editing the individual subgraph heuristics in `src/react_agent/subgraphs/` or by swapping the supervisor prompt in `src/react_agent/graph.py`.

## How to customize

1. **Add or refine subgraphs**: Extend the agent's capabilities by adding new archetypes or enriching existing ones inside [subgraphs/](./src/react_agent/subgraphs/).
2. **Select a different model**: Override the `--model` flag or `Context` with your preferred provider/model identifier (for example `openai/gpt-4o-mini`).
3. **Customize the supervisor prompt**: Tune the synthesis prompt in [graph.py](./src/react_agent/graph.py) or supply a new template via `--system-prompt`.

## Weaviate Ingestion

The repository includes a deterministic ingestion script for the PILAR RAG dataset. Configure your environment and run:

```bash
export WEAVIATE_URL="https://your-deployment.weaviate.network"
export WEAVIATE_API_KEY="********"      # optional for public instances
export OPENAI_API_KEY="sk-..."          # only needed when WEAVIATE_VECTORIZER=none
python upsert.py --batch-path path/to/weaviate_batch_pilar_rag_flattened.json
```

By default the script reads `weaviate_batch_pilar_rag_flattened.json`, creates (or reuses) the `CompilarCollection` class, generates embeddings when `WEAVIATE_VECTORIZER=none`, and prints BM25/nearText/hybrid sanity checks. Use `--skip-verification` if your environment blocks GraphQL queries.

## Running the agent locally

1. Export the appropriate API keys for your selected model provider (for example `OPENAI_API_KEY`) and optional tooling such as `TAVILY_API_KEY`.
2. (Optional) Set `LANGSMITH_API_KEY` and `LANGSMITH_PROJECT` to stream traces to LangSmith; without them, runs stay local.
3. Execute the CLI with your prompt:

```bash
python main.py --model openai/gpt-4o-mini "Summarize the latest release notes."
```

## Web Frontend

The repository ships with a Next.js console under `frontend/` for interacting with the agent over HTTP.

1. Ensure the Python API is running:
   ```bash
   uvicorn react_agent.server:app --reload
   ```
2. Install frontend dependencies (Node.js 18.17+):
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
3. Visit `http://localhost:3000` and submit prompts to stream supervisor syntheses, LangSmith metrics, and pillar weight adjustments. Configure the backend origin via `NEXT_PUBLIC_AGENT_API_BASE_URL` if the FastAPI server runs on a different host or port.

## Memory API Endpoints

The FastAPI server provides several endpoints for memory management:

### Analysis
- `POST /api/analyze` - Analyze team dynamics with memory-enhanced context
  - Automatically searches for similar scenarios
  - Builds on previous conversations in the same session
  - Returns insights with learning metrics

### Memory Management
- `GET /api/memory/summary` - Get comprehensive memory summary with learning metrics
- `GET /api/memory/patterns/{pillar}` - Get patterns for a specific PILAR pillar
- `GET /api/memory/session/{session_id}` - Get memories for a specific session
- `DELETE /api/memory/session/{session_id}` - Clear memories for a session
- `POST /api/memory/search` - Search memories using semantic search
- `GET /api/memory/learning-progression` - Get learning progression metrics

### Example: Check Learning Progression
```bash
curl http://localhost:8000/api/memory/learning-progression
```

This returns metrics showing:
- Confidence improvement over time
- Pattern evolution for each PILAR pillar
- Complexity handling improvements
- Total analyses performed

## Development

While iterating on your graph, you can edit past state and rerun your app from past states to debug specific nodes. Local changes will be automatically applied via hot reload. Try adding an interrupt before the agent calls tools, updating the default system message in `src/react_agent/context.py` to take on a persona, or adding additional nodes and edges!

Follow up requests will be appended to the same thread. You can create an entirely new thread, clearing previous history, using the `+` button in the top right.

You can find the latest (under construction) docs on [LangGraph](https://github.com/langchain-ai/langgraph) here, including examples and other references. Using those guides can help you pick the right patterns to adapt here for your use case.

LangGraph Studio also integrates with [LangSmith](https://smith.langchain.com/) for more in-depth tracing and collaboration with teammates.

[^1]: https://python.langchain.com/docs/concepts/#tools
