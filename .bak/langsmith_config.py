"""LangSmith configuration and setup for PILAR system.

This module provides configuration and utilities for LangSmith integration,
including tracing setup, evaluation metrics, and project management.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()


class LangSmithConfig:
    """Configuration class for LangSmith integration."""
    
    def __init__(self):
        self.api_key = os.getenv("LANGSMITH_API_KEY")
        self.project = os.getenv("LANGSMITH_PROJECT", "pilar-supervisor-system")
        self.endpoint = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
        self.tracing_enabled = self._parse_bool(os.getenv("LANGSMITH_TRACING", "false"))
        
    def _parse_bool(self, value: str) -> bool:
        """Parse boolean value from environment variable."""
        return value.lower() in ("true", "1", "yes", "on")
    
    def is_configured(self) -> bool:
        """Check if LangSmith is properly configured."""
        return bool(self.api_key and self.tracing_enabled)
    
    def setup_environment(self) -> None:
        """Setup environment variables for LangSmith."""
        if self.is_configured():
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = self.api_key
            os.environ["LANGCHAIN_PROJECT"] = self.project
            os.environ["LANGSMITH_TRACING"] = "true"
        else:
            os.environ["LANGCHAIN_TRACING_V2"] = "false"
            os.environ["LANGSMITH_TRACING"] = "false"


def get_langsmith_config() -> LangSmithConfig:
    """Get LangSmith configuration instance."""
    return LangSmithConfig()


def setup_langsmith() -> bool:
    """Setup LangSmith tracing and return whether it's enabled."""
    config = get_langsmith_config()
    config.setup_environment()
    return config.is_configured()


# PILAR-specific evaluation metrics
PILAR_METRICS = {
    "empathy_score": {
        "description": "Measures team psychological safety and relational health",
        "range": (0.0, 1.0),
        "target": 0.8
    },
    "clarity_score": {
        "description": "Measures communication effectiveness and process transparency", 
        "range": (0.0, 1.0),
        "target": 0.8
    },
    "actionability_score": {
        "description": "Measures utility and specificity of recommendations",
        "range": (0.0, 1.0),
        "target": 0.8
    },
    "prospects_score": {
        "description": "Measures team vision, goals, and motivation",
        "range": (0.0, 1.0),
        "target": 0.75
    },
    "involvement_score": {
        "description": "Measures empathy, inclusion, and sense of belonging",
        "range": (0.0, 1.0),
        "target": 0.75
    },
    "agency_score": {
        "description": "Measures autonomy, dissent, creativity, and initiative",
        "range": (0.0, 1.0),
        "target": 0.75
    },
    "respect_score": {
        "description": "Measures fairness, logic, skill distribution, and competence",
        "range": (0.0, 1.0),
        "target": 0.75
    },
    "stability_score": {
        "description": "Measures resilience to stress, process wear, and reliability",
        "range": (0.0, 1.0),
        "target": 0.75
    }
}


def create_evaluation_metrics(
    empathy: float,
    clarity: float,
    actionability: float,
    pillar_scores: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """Create evaluation metrics for LangSmith."""
    metrics = {
        "empathy_score": empathy,
        "clarity_score": clarity,
        "actionability_score": actionability,
        "overall_score": (empathy + clarity + actionability) / 3.0
    }
    
    if pillar_scores:
        for pillar, score in pillar_scores.items():
            if pillar.lower() in ["prospects", "involved/liked", "agency", "respect", "stability"]:
                metrics[f"{pillar.lower().replace('/', '_')}_score"] = score
    
    return metrics


def get_metric_targets() -> Dict[str, float]:
    """Get target values for PILAR metrics."""
    return {name: config["target"] for name, config in PILAR_METRICS.items()}


def evaluate_against_targets(metrics: Dict[str, float]) -> Dict[str, bool]:
    """Evaluate metrics against target values."""
    targets = get_metric_targets()
    return {
        name: value >= targets.get(name, 0.5)
        for name, value in metrics.items()
        if name in targets
    }
