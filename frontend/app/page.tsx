"use client";

import { useMemo, useRef, useState } from "react";

import { submitPrompt } from "../lib/api";
import type { AgentRunResult } from "../lib/types";

const DEFAULT_PROMPT =
  "Summarize this COMPILAR update and call out blockers: Refactoring module for async compatibility and updating model environment setup.";

// Example complex scenarios for quick start
const EXAMPLE_SCENARIOS = [
  {
    title: "High Turnover & Burnout",
    prompt: "Our engineering team is experiencing high turnover, communication breakdowns, and missed deadlines. Leadership is frustrated, junior developers feel unsupported, and senior developers are burned out. We need a comprehensive approach to fix our team dynamics."
  },
  {
    title: "Distributed Team Challenges",
    prompt: "We're a distributed team across 5 time zones with cultural differences. Some team members dominate meetings while others never speak up. Decision-making is slow and inconsistent. How can we create a more inclusive and effective collaboration model?"
  },
  {
    title: "Conflicting Priorities",
    prompt: "Our product team is struggling with conflicting priorities, unclear ownership, and lack of alignment with company goals. Some team members are disengaged while others are overworked. We need a systematic approach to rebuild our team culture and processes."
  },
  {
    title: "Scaling Challenges",
    prompt: "We're a startup that's grown from 5 to 25 people in 6 months. Our original team culture is breaking down, new hires feel disconnected, and we're losing the collaborative spirit that made us successful. How can we scale our team dynamics effectively?"
  }
];

export default function HomePage(): JSX.Element {
  const [prompt, setPrompt] = useState<string>("");
  const [showExamples, setShowExamples] = useState<boolean>(true);
=======
  const [model, setModel] = useState<string>("");
  const [systemPrompt, setSystemPrompt] = useState<string>("");
  const [result, setResult] = useState<AgentRunResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  const abortControllerRef = useRef<AbortController | null>(null);

  const metrics = useMemo(() => {
    if (!result?.langsmith_metrics) {
      return null;
    }
    const entries = Object.entries(result.langsmith_metrics)
      .filter((entry): entry is [string, number] => typeof entry[1] === "number")
      .map(([key, value]) => ({
        key,
        label: formatMetricLabel(key),
        value,
      }));
    return entries.length ? entries : null;
  }, [result]);

  const weightRows = useMemo(() => {
    if (!result?.original_weights || !result?.adjusted_weights) {
      return null;
    }

    const pillars = Object.keys(result.original_weights);
    return pillars.map((pillar) => ({
      pillar,
      original: result.original_weights?.[pillar],
      adjusted: result.adjusted_weights?.[pillar],
    }));
  }, [result]);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const input = prompt.trim();
    if (!input) {
      setError("Enter a prompt before submitting.");
      return;
    }

    setIsLoading(true);
    setError(null);

    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const response = await submitPrompt(
        {
          prompt: input,
          model: model.trim() || undefined,
          systemPrompt: systemPrompt.trim() || undefined,
        },
        controller.signal,
      );
      setResult(response);
    } catch (err) {
      if ((err as Error).name === "AbortError") {
        return;
      }
      setResult(null);
      setError((err as Error).message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="page">
      <section className="hero">
        <h1>COMPILAR Agent Console</h1>
        <p>
          Submit prompts to the PILAR supervisor, monitor synthesis output, and
          inspect weight adjustments without leaving the browser.
        </p>
      </section>

      <section className="workspace">
        <form className="panel" onSubmit={handleSubmit}>
          <header>
            <h2>Prompt</h2>
            <p>
              Configure the question, model override, and optional system
              prompt. Credentials must be available in your Python backend.
            </p>
          </header>

          <label className="field">
            <span>Prompt</span>
            <textarea
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              rows={6}
              placeholder="Describe the update or scenario you want analyzed."
              required
            />
          </label>

          <label className="field">
            <span>Model Identifier</span>
            <input
              type="text"
              value={model}
              onChange={(event) => setModel(event.target.value)}
              placeholder="openai/gpt-4o-mini (optional)"
            />
          </label>

          <label className="field">
            <span>System Prompt Override</span>
            <textarea
              value={systemPrompt}
              onChange={(event) => setSystemPrompt(event.target.value)}
              rows={4}
              placeholder="Paste a custom COMPILAR supervisor prompt (optional)."
            />
          </label>

          <div className="actions">
            <button type="submit" disabled={isLoading}>
              {isLoading ? "Running..." : "Run Agent"}
            </button>
            <button
              type="button"
              className="secondary"
              onClick={() => {
                setPrompt(DEFAULT_PROMPT);
                setModel("");
                setSystemPrompt("");
                setResult(null);
                setError(null);
              }}
              disabled={isLoading}
            >
              Reset
            </button>
          </div>

          {error && <p className="error">⚠️ {error}</p>}
        </form>

        <section className="panel">
          <header>
            <h2>Agent Output</h2>
            <p>
              Results stream from the FastAPI backend at{" "}
              <code>/api/run</code>. Metrics and weight adjustments help track
              pillar balance across iterations.
            </p>
          </header>

          {!result && !isLoading && (
            <p className="placeholder">
              Submit a prompt to view the supervisor synthesis, telemetry, and
              raw payload.
            </p>
          )}

          {result?.model_error && (
            <p className="warning">
              Model fallback engaged: {result.model_error}
            </p>
          )}

          {result?.supervisor_synthesis && (
            <section className="block">
              <h3>Supervisor Synthesis</h3>
              <pre>{result.supervisor_synthesis}</pre>
            </section>
          )}

          {metrics && (
            <section className="block">
              <h3>LangSmith Metrics</h3>
              <div className="metrics">
                {metrics.map((metric) => (
                  <div key={metric.key}>
                    <span>{metric.label}</span>
                    <strong>{metric.value.toFixed(2)}</strong>
                  </div>
                ))}
              </div>
            </section>
          )}

          {weightRows && (
            <section className="block">
              <h3>Weight Adjustments</h3>
              <table>
                <thead>
                  <tr>
                    <th>Pillar</th>
                    <th>Original</th>
                    <th>Adjusted</th>
                  </tr>
                </thead>
                <tbody>
                  {weightRows.map((row) => (
                    <tr key={row.pillar}>
                      <td>{row.pillar}</td>
                      <td>{formatWeight(row.original)}</td>
                      <td>{formatWeight(row.adjusted)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          )}

          {result && (
            <section className="block">
              <h3>Raw Response</h3>
              <pre>{JSON.stringify(result, null, 2)}</pre>
            </section>
          )}
        </section>
      </section>

      <style jsx>{`
        .page {
          display: flex;
          flex-direction: column;
          gap: 2.5rem;
          padding: 2.5rem clamp(1.5rem, 4vw, 4rem) 4rem;
          min-height: 100vh;
        }

        .hero {
          max-width: 720px;
        }

        .hero h1 {
          font-size: clamp(2.5rem, 4vw, 3.5rem);
          margin: 0;
          color: #1e293b;
        }

        .hero p {
          margin-top: 0.75rem;
          line-height: 1.6;
          color: #475569;
        }

        .workspace {
          display: grid;
          gap: 2rem;
          grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
          align-items: start;
        }

        .panel {
          background: rgba(255, 255, 255, 0.85);
          border: 1px solid rgba(15, 23, 42, 0.08);
          border-radius: 20px;
          padding: clamp(1.5rem, 3vw, 2rem);
          box-shadow: 0 18px 48px -24px rgba(15, 23, 42, 0.2);
          display: flex;
          flex-direction: column;
          gap: 1.25rem;
        }

        .panel header h2 {
          margin: 0;
          font-size: 1.4rem;
          color: #1f2937;
        }

        .panel header p {
          margin: 0.4rem 0 0;
          color: #64748b;
          line-height: 1.5;
        }

        .field {
          display: flex;
          flex-direction: column;
          gap: 0.4rem;
        }

        .field span {
          font-weight: 600;
          color: #1f2937;
        }

        .field textarea,
        .field input {
          border-radius: 12px;
          border: 1px solid rgba(15, 23, 42, 0.12);
          padding: 0.75rem 1rem;
          font-size: 1rem;
          line-height: 1.5;
          resize: vertical;
          background-color: rgba(255, 255, 255, 0.95);
          transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }

        .field textarea:focus,
        .field input:focus {
          outline: none;
          border-color: #3b82f6;
          box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
        }

        .actions {
          display: flex;
          gap: 0.75rem;
          flex-wrap: wrap;
        }

        .actions button {
          border-radius: 999px;
          border: none;
          padding: 0.75rem 1.75rem;
          font-size: 1rem;
          font-weight: 600;
          cursor: pointer;
          transition: transform 0.15s ease, box-shadow 0.15s ease;
        }

        .actions button:disabled {
          cursor: not-allowed;
          opacity: 0.65;
          transform: none;
          box-shadow: none;
        }

        .actions button:not(.secondary) {
          background: linear-gradient(135deg, #2563eb, #1d4ed8);
          color: white;
          box-shadow: 0 14px 30px -12px rgba(29, 78, 216, 0.7);
        }

        .actions button:not(.secondary):hover:not(:disabled) {
          transform: translateY(-1px);
          box-shadow: 0 18px 36px -14px rgba(37, 99, 235, 0.75);
        }

        .actions .secondary {
          background: rgba(15, 23, 42, 0.08);
          color: #1e293b;
        }

        .actions .secondary:hover:not(:disabled) {
          transform: translateY(-1px);
          box-shadow: 0 12px 26px -16px rgba(15, 23, 42, 0.3);
        }

        .error {
          margin: 0;
          color: #b91c1c;
          font-weight: 600;
        }

        .warning {
          background: rgba(251, 191, 36, 0.12);
          border: 1px solid rgba(217, 119, 6, 0.4);
          color: #b45309;
          padding: 0.75rem 1rem;
          border-radius: 12px;
          margin: 0;
        }

        .placeholder {
          margin: 1rem 0 0;
          color: #94a3b8;
        }

        .block {
          display: flex;
          flex-direction: column;
          gap: 0.75rem;
        }

        .block h3 {
          margin: 0;
          color: #1f2937;
          font-size: 1.1rem;
        }

        pre {
          margin: 0;
          padding: 1rem;
          border-radius: 12px;
          background: rgba(15, 23, 42, 0.04);
          font-family: "JetBrains Mono", "SFMono-Regular", Menlo, Monaco, Consolas,
            "Liberation Mono", "Courier New", monospace;
          font-size: 0.95rem;
          white-space: pre-wrap;
        }

        .metrics {
          display: flex;
          gap: 1rem;
          flex-wrap: wrap;
        }

        .metrics div {
          background: rgba(59, 130, 246, 0.08);
          border-radius: 12px;
          padding: 0.75rem 1rem;
          min-width: 140px;
          display: flex;
          flex-direction: column;
          gap: 0.35rem;
        }

        .metrics span {
          color: #1e3a8a;
          font-size: 0.9rem;
        }

        .metrics strong {
          font-size: 1.25rem;
          color: #1d4ed8;
        }

        table {
          width: 100%;
          border-collapse: collapse;
          background: rgba(15, 23, 42, 0.02);
          border-radius: 12px;
          overflow: hidden;
          font-size: 0.95rem;
        }

        table thead {
          background: rgba(30, 64, 175, 0.1);
        }

        table th,
        table td {
          padding: 0.75rem 1rem;
          text-align: left;
        }

        table tbody tr:nth-child(even) {
          background: rgba(15, 23, 42, 0.02);
        }

        table tbody tr + tr td {
          border-top: 1px solid rgba(15, 23, 42, 0.08);
        }

        code {
          background: rgba(15, 23, 42, 0.08);
          border-radius: 6px;
          padding: 0.1rem 0.4rem;
          font-size: 0.95rem;
        }

        @media (max-width: 720px) {
          .page {
            padding: 2rem 1.25rem 3rem;
          }
        }
      `}</style>
    </main>
  );
}

function formatMetricLabel(metric: string): string {
  switch (metric) {
    case "empathy":
      return "Empathy";
    case "clarity":
      return "Clarity";
    case "actionability":
      return "Actionability";
    default:
      return metric.replace(/_/g, " ");
  }
}

function formatWeight(weight: number | undefined): string {
  if (typeof weight !== "number" || Number.isNaN(weight)) {
    return "—";
  }
  return weight.toFixed(2);
}
