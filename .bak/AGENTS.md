# Repository Guidelines

## Project Structure & Module Organization
Core orchestration lives in `src/react_agent/graph.py`, with shared context helpers in `src/react_agent/context.py`. Scenario-specific graphs sit under `src/react_agent/subgraphs/`, while reusable prompt assets and captures are in `static/`. The CLI entry point is `main.py`; exploratory UIs rest in `frontend/` and the Streamlit demo in `streamlit_app.py`. Tests mirror runtime scope under `tests/unit_tests/`, `tests/integration_tests/`, and VCR fixtures in `tests/cassettes/`. Keep runtime artifacts out of source control to ensure reproducibility.

## Build, Test, and Development Commands
- `python main.py --model openai/gpt-4o-mini "Summarize release notes"`: ad-hoc agent smoke test.
- `make test`: run the fast unit test suite.
- `make test_watch`: loop the unit suite for rapid feedback.
- `make integration_tests`: exercise async graph orchestration boundaries.
- `make lint` / `make format`: execute Ruff linting, formatting, and strict MyPy checks; both must be clean before sharing code.

## Coding Style & Naming Conventions
Target Python 3.11 with four-space indentation, full type annotations, and Google-style docstrings describing behavior and side effects. Use `snake_case` for modules and functions, `PascalCase` for classes, and `SCREAMING_SNAKE_CASE` for constants. Let Ruff and `pyproject.toml` manage imports and whitespace; avoid manual formatting unless tooling fails.

## Testing Guidelines
Pytest powers all suites. Decorate async tests with `pytest.mark.anyio` and collocate new unit tests beside their feature (e.g., `tests/unit_tests/context_test.py`). When recorded identifiers change, refresh VCR fixtures in `tests/cassettes/`. Run `make test` before commits and add `make integration_tests` whenever touching graph orchestration, IO layers, or subgraph contracts.

## Commit & Pull Request Guidelines
Write imperative, lower-case commit subjects under 72 characters (e.g., `add supervisor weight validation`). Keep commits bisectable and document notable behavior changes in-body. Pull requests should summarize purpose and scope, list executed commands with key output, link related issues, and include screenshots or trace exports for UI or agent behavior changes. Call out residual risks or follow-up work so reviewers can plan coverage.

## Security & Configuration Tips
Never commit secrets. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `TAVILY_API_KEY`. Use `ensure_model_environment` when adding providers so missing credentials fail fast. Clear sensitive environment variables before negative tests, and regenerate VCR fixtures if traces capture tokens or IDs.
