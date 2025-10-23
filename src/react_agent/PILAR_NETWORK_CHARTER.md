# PILAR Network Architecture Charter

## 1. Mission Statement
- Design, deploy, and maintain a PILAR multi-agent intelligence system that diagnoses and improves collaboration.
- Model five archetypal perspectives plus a supervisory layer that balances, evaluates, and adapts them continuously.

## 2. Core Components
- **Supervisor Agent** – central coordinator that routes input, invokes subgraphs, merges results, evaluates metrics, and tunes weights while enforcing the PILAR pillars:
  - *Prospects* (optimism & goal realism)
  - *Involved* / *Liked* (inclusion, empathy, cohesion)
  - *Agency* (autonomy & innovation)
  - *Respect* (fairness & competence)
- **Five Subgraphs** – behavioral archetypes:

| Subgraph | Pillar(s) | Core Bias | Role |
| --- | --- | --- | --- |
| Prospector | Prospects | Optimism bias | Evaluate goal feasibility & risk perception |
| Connector | Involved/Liked | Over-conformity bias | Model empathy, trust, communication safety |
| Challenger | Agency | Reactance bias | Surface dissent & suppressed innovation |
| Analyst | Respect | Confirmation bias | Inspect fairness, clarity, competence recognition |
| Realist | System Balance | Status-quo bias | Guard stability, detect fatigue/instability |

Each subgraph runs as a LangGraph chain encapsulating its analytic functions.

## 3. Tooling Stack
- **LangGraph** for orchestration.
- **LangSmith** for observability, tracing, and evaluation.
- **ChatOpenAI** (GPT-4o / GPT-5) for language model operations.
- **Persistent storage** (JSON/SQLite/Supabase) for weights & feedback.
- **Visualization** via LangSmith dashboards; optionally Plotly/Streamlit for expanded views.

## 4. System Responsibilities
**A. Input Handling**
- Accept un/structured collaboration data (meeting notes, surveys, audits).
- Infer context (diagnostic, advisory, reflective).

**B. Subgraph Invocation**
- Dispatch the same state to all subgraphs concurrently.
- Collect structured outputs: `{ "pillar": "...", "insight": "...", "confidence": 0.xx }`.

**C. Integration & Synthesis**
- Weight outputs by confidence & relevance.
- Feed merged insights to the Supervisor synthesis prompt.
- Return JSON:
```json
{
  "Empathy Summary": "...",
  "Clarity Summary": "...",
  "Actionable Recommendations": ["..."],
  "Pillar Diagnostics": { "...": "..." },
  "Weights": { "...": 0.8 }
}
```

**D. Evaluation & Learning**
- Run LangSmith empathy/clarity/actionability evaluations.
- Apply adaptive rules (empathy <0.7 → boost Connector, etc.).
- Persist updated weights for future sessions.

## 5. Supervisor System Prompt
```
You are the PILAR Supervisor Agent, orchestrating five behavioral subgraphs that represent key collaboration archetypes.
Your job:
1. Interpret input describing group or team interactions.
2. Delegate analysis to subgraphs: Prospector, Connector, Challenger, Analyst, Realist.
3. Integrate their insights, weighting by confidence.
4. Produce a synthesis optimized for empathy, clarity, and actionability.
5. Evaluate metrics via LangSmith and adapt future weights accordingly.
6. Return structured JSON output.

Guidelines:
- Be concise, balanced, and emotionally intelligent.
- Use probabilistic language (“likely”, “suggests”).
- Avoid moral judgment or labeling.
- Always propose constructive, behaviorally specific actions.

Output JSON:
{
  "Empathy Summary": "...",
  "Clarity Summary": "...",
  "Actionable Recommendations": ["..."],
  "Pillar Diagnostics": {...},
  "Weights": {...}
}
```

## 6. Sub-Agent System Prompts
- **Prospector** – assess optimism, clarity, risk; detect overconfidence. Output insight + confidence (0–1).
- **Connector** – evaluate empathy, safety, over-agreement. Output insight + safety rating (0–1).
- **Challenger** – surface autonomy, innovation, dissent suppression. Output insight + agency intensity (0–1).
- **Analyst** – inspect fairness, bias, logical clarity. Output insight + clarity score (0–1).
- **Realist** – track stability, resilience, fatigue. Output insight + stability confidence (0–1).

## 7. Adaptive Weighting Engine
```python
def adaptive_weights(metrics, weights):
    new = weights.copy()
    if metrics["empathy"] < 0.7:
        new["Connector"] = min(1.2, new["Connector"] * 1.1)
    if metrics["clarity"] < 0.7:
        new["Analyst"] = min(1.2, new["Analyst"] * 1.1)
    if metrics["actionability"] < 0.7:
        new["Challenger"] = min(1.2, new["Challenger"] * 1.1)
    return {k: round(v, 2) for k, v in new.items()}
```
- Persist `weights.json` after every run.

## 8. Evaluation & Monitoring Policies
- Each invocation records a LangSmith trace (input → subgraph → supervisor → evaluation).
- Metrics:
  - Empathy Score – tone & resonance.
  - Clarity Score – interpretability & concision.
  - Actionability Score – specificity & feasibility.
- Supervisor averages metrics to drive reweighting.
- Store data under project `pilar_supervisor_network`.

## 9. Error Recovery
- If a subgraph fails: mark status `"fallback"`, redistribute weights across remaining pillars, continue synthesis.
- If evaluation unavailable: use cached metrics from the last successful run.

## 10. Deployment Blueprint
**Environment variables**
```
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=<key>
OPENAI_API_KEY=<key>
```
**Docker**
```
FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install langchain langgraph langsmith openai
CMD ["python", "run_supervisor.py"]
```
**Entry command**: `python run_supervisor.py --input "Our team is cohesive but lacks dissent..."`

## 11. Quality Assurance Rules
| Metric | Threshold | Action |
| --- | --- | --- |
| Empathy < 0.7 | Boost Connector | Emphasise affective tuning |
| Clarity < 0.7 | Boost Analyst | Rephrase for simplicity |
| Actionability < 0.7 | Boost Challenger | Add behavioral specificity |
| Consistency drift >10% | Normalize weights | Maintain balance |

## 12. Logging & Analytics
- LangSmith traces expose full lineage.
- Weekly reports track averaged empathy/clarity/actionability.
- Optional visual dashboards: pillar radar charts, empathy trend lines.

## 13. Ethical & UX Principles
- Preserve psychological safety; avoid pathologizing language.
- Maintain transparency with clear reasoning summaries.
- Uphold agency parity; recommendations empower rather than command.
- Default tone: constructive, calm, prosocial.

## 14. Deliverable
- Operational LangGraph network featuring supervisor + five subgraphs, LangSmith tracing/evaluation, persistent adaptive weights, API-friendly JSON outputs.

## 15. Success Criteria
| Category | Metric | Definition |
| --- | --- | --- |
| Functional | ≥99% reliability across 100 invocations | No node failures |
| Analytical | Empathy/Clarity/Actionability >0.8 average | Stable quality scores |
| Adaptive | Metrics improve within 3 iterations | Verified learning loop |
| User Experience | Outputs concise, emotionally intelligent | Positive qualitative feedback |

**Final Directive**: implement and maintain the architecture exactly as specified, ensuring LangGraph + LangSmith nodes operate safely, adaptively, and with psychological fidelity.
