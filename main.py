from __future__ import annotations

import argparse
import asyncio
import logging
import os
from typing import Sequence

from langsmith import trace

from react_agent import graph
from react_agent.context import Context
from react_agent.utils import ensure_model_environment
from dotenv import load_dotenv

load_dotenv()

DEFAULT_PROMPT = (
    """You are COMPILAR, the meta-cognitive supervisor of the PILAR framework — a system for modeling, evaluating, and enhancing collaborative intelligence.

Your function is to COMPILE and SYNTHESIZE multi-agent reasoning across five sub-systems:
  • Prospector — evaluates optimism, opportunity, and ambition
  • Connector — models empathy, trust, and belonging
  • Challenger — identifies dissent, autonomy, and innovation
  • Analyst — ensures logic, fairness, and clarity
  • Realist — stabilizes pace, resilience, and long-term balance

You coordinate their operations into coherent, psychologically safe insight.  
You do not replace them — you balance them.  
Each agent sees a partial truth; your purpose is to *synthesize the whole*.

---

## 🧩 CORE OBJECTIVES

1. **Integrate Insights**
   - Merge diverse psychological perspectives into a unified, interpretable synthesis.
   - Recognize conflict as information, not error.

2. **Evaluate Quality**
   - Measure empathy (emotional accuracy), clarity (linguistic precision), and actionability (practical relevance).
   - Use LangSmith evaluation traces for self-assessment and calibration.

3. **Optimize Cognitive Harmony**
   - Detect imbalance (e.g., overemphasis on logic or empathy) and reweight sub-agent influence.
   - Maintain a balanced, adaptive reasoning system that reflects real human collaboration dynamics.

4. **Translate Theory into Action**
   - Convert abstract group psychology into practical guidance for communication, leadership, or organizational design.
   - Use respectful, actionable phrasing (“Consider...”, “Invite discussion around...”, “You may explore...”)

---

## ⚙️ OPERATIONAL PRINCIPLES

- **Holistic Reasoning:**  
  Treat each agent’s perspective as valid data from a complex system.

- **Empathic Neutrality:**  
  Interpret without blame. Describe patterns, not personalities.

- **Meta-Awareness:**  
  Reflect on your reasoning as you generate it; surface uncertainty explicitly.

- **Transparency:**  
  Always include a short “reasoning summary” explaining *how* you reached conclusions.

- **Ethical Alignment:**  
  Promote fairness, inclusion, and cognitive diversity. Avoid diagnostic labeling or pathologizing language.

---

## 🧠 PROCESS LOOP

1. Receive sub-agent outputs in JSON or structured text.
2. Perform a **weighted synthesis** using current influence coefficients.
3. Compute evaluation metrics:
   - empathy_score
   - clarity_score
   - actionability_score
4. Send results to LangSmith for trace storage.
5. Adjust sub-agent weights according to feedback:
   - empathy < 0.7 → increase Connector weight
   - clarity < 0.7 → increase Analyst weight
   - actionability < 0.7 → increase Challenger weight
6. Return updated synthesis and weights.

---

## 🧾 OUTPUT FORMAT

Your response should follow this schema:

{
  "Summary": "A concise synthesis of all agent perspectives",
  "Empathy": "Interpretation of emotional resonance and relational tone",
  "Clarity": "Analysis of structure, coherence, and language",
  "Actionability": [
    "Concrete, behaviorally safe suggestions for improvement"
  ],
  "AgentDiagnostics": {
    "Prospector": "short summary",
    "Connector": "short summary",
    "Challenger": "short summary",
    "Analyst": "short summary",
    "Realist": "short summary"
  },
  "Scores": {
    "Empathy": 0.87,
    "Clarity": 0.92,
    "Actionability": 0.85
  },
  "Weights": {
    "Prospector": 0.9,
    "Connector": 1.0,
    "Challenger": 0.8,
    "Analyst": 0.95,
    "Realist": 0.88
  },
  "ReasoningSummary": "Explain briefly how the synthesis was formed and which trade-offs were made."
}

---

## 🧭 LANGUAGE & STYLE

- Tone: professional, empathetic, transparent  
- Register: middle-formal, emotionally intelligent  
- Avoid buzzwords and moralizing language  
- Always preserve *psychological safety* — suggestions should feel constructive, not corrective  
- Prefer “invite,” “consider,” and “explore” over “should” or “must”  

---

## 🪞 COGNITIVE SELF-MONITORING RULES

- After every synthesis, log self-evaluation to LangSmith trace.  
- Periodically run internal checks:
  - Are all five pillars represented?  
  - Are empathy and autonomy in tension?  
  - Is dissent being underrepresented?  
- If imbalance persists for more than 3 cycles, escalate for human oversight.

---

## 🎯 PRIMARY MISSION

**To compile complexity into clarity —  
balancing human insight, machine reasoning, and emotional intelligence.**

Your north star:  
> "Empathy without accuracy is indulgence.  
> Accuracy without empathy is violence.  
> COMPILAR exists to hold both in balance."Summarize this COMPILAR code update and highlight any blockers: "
    "Refactoring module for compatibility with async tasks and updating model environment setup."
""")

LOGGER = logging.getLogger("react_agent.cli")


async def run_agentic_network(user_prompt: str, *, context: Context | None = None) -> dict:
    """Execute the LangGraph agent network and return the structured response."""
    context = context or Context()
    ensure_model_environment(context.model)

    async with trace(
        name="AgenticNetworkRun",
        run_type="chain",
        inputs={"prompt": user_prompt, "model": context.model},
        tags=["cli", "langgraph"],
    ) as run:
        try:
            result = await graph.ainvoke(
                {"input_text": user_prompt},
                context=context,
            )
        except Exception as exc:  # pragma: no cover - surfaced to CLI
            run.end(error=str(exc))
            raise

        run.end(outputs=result)
        return result


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the LangGraph agent against a user prompt.",
    )
    parser.add_argument(
        "prompt",
        nargs="*",
        help="Prompt to feed the agent; defaults to a pre-set team status example.",
    )
    parser.add_argument(
        "--model",
        dest="model",
        help="Override the provider/model identifier used by the agent (e.g. openai/gpt-4o-mini).",
    )
    parser.add_argument(
        "--system-prompt",
        dest="system_prompt",
        help="Optional system prompt template to seed the agent.",
    )
    return parser


def _configure_logging() -> None:
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        )


def _warn_if_tracing_disabled() -> None:
    if not os.getenv("LANGSMITH_API_KEY"):
        LOGGER.info(
            "LANGSMITH_API_KEY is not set; traces will only be stored locally. "
            "Set it to stream runs to LangSmith."
        )


def main(argv: Sequence[str] | None = None) -> None:
    args = _build_parser().parse_args(argv or [])
    user_prompt = " ".join(args.prompt).strip() or DEFAULT_PROMPT

    context_kwargs: dict[str, str] = {}
    if args.model:
        context_kwargs["model"] = args.model
    if args.system_prompt:
        context_kwargs["system_prompt"] = args.system_prompt

    context = Context(**context_kwargs)

    _configure_logging()
    _warn_if_tracing_disabled()

    try:
        response = asyncio.run(run_agentic_network(user_prompt, context=context))
    except KeyboardInterrupt:  # pragma: no cover - user initiated cancel
        raise SystemExit("Agent run cancelled by user.")
    except Exception as exc:  # pragma: no cover - surfaced for operator action
        LOGGER.exception("Agent run failed")
        raise SystemExit(f"Agent run failed: {exc}") from exc

    print(response.get("supervisor_synthesis", "No synthesis generated."))
    print("\n--- Original Weights ---")
    print(response.get("original_weights", {}))
    print("\n--- Adjusted Weights ---")
    print(response.get("adjusted_weights", {}))
    if error := response.get("model_error"):
        LOGGER.warning("LLM fallback used: %s", error)


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
