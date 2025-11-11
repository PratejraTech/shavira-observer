# LangSmith Integration for PILAR System

This document describes the comprehensive LangSmith integration for the PILAR supervisor system, including tracing, metrics, and evaluation capabilities.

## Overview

The PILAR system now includes full LangSmith integration for:
- **Tracing**: Complete visibility into subgraph execution and supervisor synthesis
- **Metrics**: PILAR-specific evaluation metrics for empathy, clarity, and actionability
- **Evaluation**: Performance monitoring and adaptive weight adjustment
- **Debugging**: Detailed trace information for troubleshooting and optimization

## Configuration

### Environment Variables

Set the following environment variables in your `.env` file:

```bash
# LangSmith Configuration
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=pilar-supervisor-system
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com

# LangSmith Tracing Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=pilar-supervisor-system
```

### Dependencies

LangSmith is included in the project dependencies:

```toml
dependencies = [
    "langsmith>=0.1.0",
    # ... other dependencies
]
```

## Features

### 1. Enhanced Tracing

The system includes comprehensive tracing for:

- **Subgraph Execution**: Each PILAR subgraph (Prospector, Connector, Challenger, Analyst, Realist, Retrieval) is traced with confidence scores and pillar-specific metadata
- **Supervisor Synthesis**: The supervisor node traces include weights, metrics, and synthesis results
- **RAG Operations**: Retrieval subgraph operations are traced with context and relevance scores

### 2. PILAR-Specific Metrics

The system tracks the following metrics:

#### Core Metrics
- **Empathy Score**: Team psychological safety and relational health (target: 0.8)
- **Clarity Score**: Communication effectiveness and process transparency (target: 0.8)
- **Actionability Score**: Utility and specificity of recommendations (target: 0.8)

#### Pillar Metrics
- **Prospects Score**: Team vision, goals, and motivation (target: 0.75)
- **Involvement Score**: Empathy, inclusion, and sense of belonging (target: 0.75)
- **Agency Score**: Autonomy, dissent, creativity, and initiative (target: 0.75)
- **Respect Score**: Fairness, logic, skill distribution, and competence (target: 0.75)
- **Stability Score**: Resilience to stress, process wear, and reliability (target: 0.75)

### 3. Adaptive Weight Adjustment

The system automatically adjusts subgraph weights based on metric performance:
- If empathy < 0.7, increase Connector weight by 10%
- If clarity < 0.7, increase Analyst weight by 10%
- If actionability < 0.7, increase Challenger weight by 10%

## Usage

### Basic Usage

The LangSmith integration is automatically enabled when the environment variables are set. No additional configuration is required for basic tracing.

### Advanced Configuration

For advanced configuration, use the `LangSmithConfig` class:

```python
from langsmith_config import get_langsmith_config, setup_langsmith

# Setup LangSmith
is_configured = setup_langsmith()

# Get configuration
config = get_langsmith_config()
if config.is_configured():
    print("LangSmith is ready!")
```

### Custom Metrics

Create custom evaluation metrics:

```python
from langsmith_config import create_evaluation_metrics

metrics = create_evaluation_metrics(
    empathy=0.8,
    clarity=0.7,
    actionability=0.9,
    pillar_scores={
        "Prospects": 0.75,
        "Involved/Liked": 0.8,
        "Agency": 0.7,
        "Respect": 0.85,
        "Stability": 0.8
    }
)
```

## Trace Structure

### Subgraph Traces

Each subgraph execution creates a trace with:
- **Name**: `pilar_subgraph_{subgraph_name}`
- **Type**: `chain`
- **Metadata**: 
  - `subgraph_name`: Name of the subgraph
  - `pillar`: PILAR pillar being analyzed
  - `confidence`: Confidence score
  - `trace_type`: "subgraph_execution"

### Supervisor Traces

Supervisor synthesis creates traces with:
- **Name**: `pilar_supervisor_synthesis`
- **Type**: `chain`
- **Metadata**:
  - `num_subgraphs`: Number of subgraphs executed
  - `weights`: Adjusted weights for each pillar
  - `metrics`: PILAR evaluation metrics
  - `trace_type`: "supervisor_synthesis"

### Retrieval Traces

RAG operations create traces with:
- **Name**: `WeaviateRetrievalTool` or `WeaviateHybridSearchTool`
- **Type**: `tool`
- **Metadata**:
  - `query`: Search query
  - `num_results`: Number of results returned
  - `success`: Whether the operation succeeded

## Monitoring and Debugging

### LangSmith Dashboard

Access your LangSmith dashboard to:
- View all traces and their execution details
- Monitor metric trends over time
- Set up alerts for metric thresholds
- Debug failed operations

### Key Metrics to Monitor

1. **Overall Score**: Should be > 0.75 for healthy teams
2. **Empathy Score**: Critical for team psychological safety
3. **Clarity Score**: Important for process effectiveness
4. **Actionability Score**: Measures recommendation quality

### Troubleshooting

Common issues and solutions:

1. **Tracing Not Working**:
   - Check `LANGSMITH_API_KEY` is set
   - Verify `LANGSMITH_TRACING=true`
   - Ensure LangSmith package is installed

2. **Schema Validation Errors**:
   - Check that run_type is one of: "tool", "chain", "llm", "retriever", "embedding", "prompt", "parser"
   - Ensure metadata doesn't contain invalid types

3. **Missing Traces**:
   - Check network connectivity to LangSmith
   - Verify API key permissions
   - Check for rate limiting

## Best Practices

### 1. Environment Setup
- Always set environment variables in `.env` file
- Use different projects for development and production
- Keep API keys secure and never commit them to version control

### 2. Monitoring
- Set up alerts for critical metric thresholds
- Monitor trace execution times for performance issues
- Regularly review failed traces for system improvements

### 3. Evaluation
- Use LangSmith evaluations to measure system performance
- Set up automated evaluations for continuous monitoring
- Track metric trends over time for team health insights

## Files Modified

The following files were created or modified for LangSmith integration:

### New Files
- `langsmith_config.py`: Configuration and metrics management
- `LANGSMITH_INTEGRATION.md`: This documentation

### Modified Files
- `pyproject.toml`: Added LangSmith dependency
- `src/react_agent/tracing.py`: Enhanced tracing with PILAR-specific functions
- `src/react_agent/graph.py`: Added enhanced tracing to supervisor node

## Testing

To test the LangSmith integration:

1. Set up environment variables
2. Run the PILAR system with any input
3. Check your LangSmith dashboard for traces
4. Verify metrics are being recorded correctly

The system will gracefully degrade if LangSmith is not available, ensuring the PILAR system continues to function even without tracing.
