# Repository Guidelines

## Project Structure & Module Organization
- Core logic sits in `src/react_agent/`: `graph.py` wires the LangGraph nodes, `context.py` exposes runtime knobs, `state.py` defines shared state, and `tools.py` with `subgraphs/` stores reusable tools.
- Tests live in `tests/unit_tests/` and `tests/integration_tests/`; shared fixtures and recorded responses belong in `tests/cassettes/`.
- Repo root keeps automation (`Makefile`), assets (`static/`), CI configs (`workflows/`), and the minimal `main.py`; avoid editing generated `react_agent.egg-info/`.

## Build, Test, and Development Commands
- `uv sync --group dev` installs runtime plus tooling from `uv.lock`; if `uv` is missing, `pip install -e .[dev]` is acceptable.
- `make test` runs the pytest unit suite; narrow scope with `make test TEST_FILE=tests/unit_tests/test_configuration.py`.
- `make integration_tests` executes async graph checks, so configure API keys or refresh cassettes beforehand.
- `make lint` runs `ruff` lint/format checks and `mypy --strict`; `make format` applies `ruff format` for quick fixes.

## Coding Style & Naming Conventions
- Target Python 3.11+, four-space indents, and comprehensive typing; `mypy --strict` will surface coverage gaps.
- Respect `ruff` rules (E, F, I, D, UP) and Google-style docstrings with imperative openers to match the existing modules.
- Keep naming Pythonic (`snake_case` functions, `PascalCase` classes) and stash prompt text in `prompts.py` instead of inline nodes.

## Testing Guidelines
- Use `pytest` for both suites, isolate side effects with fakes or VCR files in `tests/cassettes/`, and mark async cases with `pytest.mark.anyio`.
- Re-run `make test` and `make integration_tests` after graph or tool changes, and call out new cassette recordings in the PR.

## Commit & Pull Request Guidelines
- No prior history is available, so adopt Conventional Commit prefixes (`feat:`, `fix:`, `chore:`) and keep each change focused.
- Describe behavior changes, list local checks (`make lint`, `make test`), and attach supporting traces or screenshots only when they help review.

## Security & Configuration Tips
- Store API keys (OpenAI, Tavily, Anthropic, etc.) in `.env`; never commit secrets or sensitive cassette payloads.
- Adjust defaults through `Context` rather than embedding credentials so LangGraph Studio overrides continue to work.
