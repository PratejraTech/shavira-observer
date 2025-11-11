# LLM Router - Intelligent Query Routing

## Overview

The LLM Router is an intelligent routing system that analyzes incoming queries and decides whether to use a simple LLM call or the full PILAR agent network. This optimization provides:

- **Fast responses** for simple questions (simple LLM)
- **Comprehensive analysis** for complex team dynamics scenarios (agent network)
- **Cost efficiency** by avoiding unnecessary agent network invocations
- **Better user experience** with appropriate response times

## How It Works

### Routing Decision Process

```
Query Input
    ↓
Analyze Query
    ↓
Calculate Complexity Score (0.0 - 1.0)
    ↓
Compare to Threshold (default: 0.4)
    ↓
    ├─→ Score < 0.4: Simple LLM (fast, direct response)
    └─→ Score ≥ 0.4: Agent Network (comprehensive PILAR analysis)
```

### Complexity Analysis Factors

The router analyzes multiple dimensions to calculate a complexity score:

#### 1. **Pattern Matching (50%)**

**Simple Patterns** (indicate simple LLM):
- Greetings: "hi", "hello", "hey"
- Definitions: "what is PILAR", "define PILAR"
- General questions: "what is...", "how do..."
- Status checks: "what can you do", "help"

**Complex Patterns** (indicate agent network):
- Team dynamics: "our team is struggling", "team collaboration"
- Conflicts: "conflict", "disagreement", "tension"
- Organizational issues: "company culture", "workplace environment"
- Multiple stakeholders: "manager and team", "cross-functional"
- Process problems: "workflow broken", "process failing"
- Emotional indicators: "frustrated", "stressed", "overwhelmed"
- PILAR-specific: mentions of "prospects", "agency", "respect", etc.

#### 2. **Query Length (20%)**
- **Short** (< 50 words): Likely simple → Low complexity
- **Medium** (50-150 words): Moderate → Medium complexity
- **Long** (> 150 words): Detailed scenario → High complexity

#### 3. **Sentence Structure (15%)**
- **Few sentences** (1-2): Simple question → Low complexity
- **Multiple sentences** (2-5): Moderate detail → Medium complexity
- **Many sentences** (5+): Complex scenario → High complexity

#### 4. **Contextual Indicators (20%)**
- **Multiple stakeholders**: 3+ mentions of team/manager/person
- **Temporal indicators**: "for months", "ongoing", "persistent"
- **Multiple issues**: 2+ problem keywords mentioned

#### 5. **Inverse Simple Score (10%)**
- Reduces complexity if strong simple patterns detected

### Complexity Score Calculation

```python
complexity_score = (
    complex_patterns * 0.35 +      # 35%
    length_complexity * 0.20 +     # 20%
    sentence_complexity * 0.15 +   # 15%
    contextual_indicators * 0.20 + # 20%
    (1.0 - simple_patterns) * 0.10 # 10%
)
```

## Usage

### In Code

```python
from react_agent.llm_router import route_query

# Analyze a query
query = "Our team is struggling with communication and collaboration"
should_use_network, analysis = route_query(query, complexity_threshold=0.4)

if should_use_network:
    # Use full PILAR agent network
    result = await graph.ainvoke(graph_input, context=context)
else:
    # Use simple LLM call
    result = await llm.ainvoke([HumanMessage(content=prompt)])
```

### Via API

#### 1. Automatic Routing (POST /api/run)

The `/api/run` endpoint automatically uses the router:

```bash
curl -X POST http://localhost:8000/api/run \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the PILAR framework?",
    "model": "openai/gpt-4o-mini",
    "complexity_threshold": 0.4
  }'
```

**Response includes routing information:**
```json
{
  "result": {
    "supervisor_synthesis": "...",
    "routing_decision": "simple_llm",
    "routing_analysis": {
      "complexity_score": 0.25,
      "confidence": 0.75,
      "reasoning": [
        "Simple query patterns detected: definition",
        "Short query (8 words) suggests simple question",
        "→ Routing to simple LLM for quick response"
      ],
      "indicators": {
        "word_count": 8,
        "sentence_count": 1,
        "simple_patterns": ["definition"]
      }
    }
  }
}
```

#### 2. Analyze Routing Only (POST /api/routing/analyze)

Preview routing decision without executing:

```bash
curl -X POST http://localhost:8000/api/routing/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Our team has been struggling with communication for months",
    "complexity_threshold": 0.4
  }'
```

**Response:**
```json
{
  "status": "success",
  "query": "Our team has been struggling with communication for months",
  "decision": "agent_network",
  "will_use_agent_network": true,
  "complexity_score": 0.68,
  "confidence": 0.68,
  "reasoning": [
    "Complex scenario patterns detected: team_dynamics, emotional_indicators",
    "Medium-length query (9 words) suggests moderate complexity",
    "Temporal indicators suggest ongoing/systemic issues",
    "Complexity score (0.68) exceeds threshold (0.4)",
    "→ Routing to full PILAR agent network for comprehensive analysis"
  ],
  "indicators": {
    "word_count": 9,
    "sentence_count": 1,
    "complex_patterns": ["team_dynamics", "emotional_indicators"],
    "temporal_indicators": true,
    "complexity_score": 0.68
  },
  "threshold": 0.4
}
```

## Configuration

### Complexity Threshold

The threshold determines when to use the agent network:

- **Lower threshold (0.2-0.3)**: More queries → agent network (comprehensive but slower)
- **Default threshold (0.4)**: Balanced approach
- **Higher threshold (0.5-0.6)**: Fewer queries → agent network (faster but less comprehensive)

**Recommended thresholds by use case:**

| Use Case | Threshold | Reasoning |
|----------|-----------|-----------|
| Customer support | 0.3 | Prefer comprehensive analysis |
| Internal tool | 0.4 | Balanced performance |
| High-volume API | 0.5 | Optimize for speed |
| Demo/testing | 0.2 | Show full capabilities |

### Customization

```python
from react_agent.llm_router import LLMRouter

# Create custom router
router = LLMRouter(complexity_threshold=0.5)

# Analyze query
analysis = router.analyze_query("Your query here")
```

## Examples

### Example 1: Simple Query → Simple LLM

**Query:** "What is the PILAR framework?"

**Analysis:**
- Complexity Score: 0.25
- Decision: Simple LLM
- Reasoning: Definition pattern, short query, single sentence
- Response Time: ~1-2 seconds

### Example 2: Complex Scenario → Agent Network

**Query:** "Our development team has been experiencing communication breakdowns for the past 3 months. The senior developers feel their expertise isn't valued, junior developers are hesitant to speak up in meetings, and our sprint retrospectives have become tense. How can we improve this situation?"

**Analysis:**
- Complexity Score: 0.82
- Decision: Agent Network
- Reasoning: 
  - Multiple complex patterns (team_dynamics, emotional_indicators, organizational_issue)
  - Long query (47 words)
  - Multiple sentences (4)
  - Multiple stakeholders (senior, junior developers)
  - Temporal indicators ("3 months", "have been")
  - Multiple issues (communication, respect, psychological safety)
- Response Time: ~10-15 seconds (comprehensive PILAR analysis)

### Example 3: Moderate Query → Depends on Threshold

**Query:** "How can we improve team collaboration?"

**Analysis:**
- Complexity Score: 0.38
- Decision: 
  - Threshold 0.4: Simple LLM (quick tips)
  - Threshold 0.3: Agent Network (detailed analysis)
- Reasoning: Team dynamics pattern, but short and general

## Benefits

### 1. **Performance Optimization**
- Simple queries get instant responses
- Complex scenarios get thorough analysis
- Reduced unnecessary processing

### 2. **Cost Efficiency**
- Fewer agent network invocations
- Lower token usage for simple queries
- Optimized API costs

### 3. **Better User Experience**
- Appropriate response times
- Right level of detail for each query
- Transparent routing decisions

### 4. **Scalability**
- Handle high query volumes efficiently
- Automatic load balancing
- Resource optimization

## Monitoring

### Routing Metrics

Track these metrics to optimize your threshold:

```python
# Example metrics to monitor
{
  "total_queries": 1000,
  "simple_llm_count": 650,
  "agent_network_count": 350,
  "simple_llm_percentage": 65.0,
  "avg_complexity_score": 0.35,
  "avg_response_time_simple": 1.2,
  "avg_response_time_network": 12.5
}
```

### Logging

The router logs all decisions:

```
INFO - Routing decision: simple_llm (complexity: 0.25, confidence: 0.75)
INFO - Using simple LLM call for quick response

INFO - Routing decision: agent_network (complexity: 0.68, confidence: 0.68)
INFO - Using full PILAR agent network for comprehensive analysis
```

## Fallback Behavior

If the simple LLM call fails, the system automatically falls back to the agent network:

```python
try:
    # Try simple LLM
    response = await llm.ainvoke([HumanMessage(content=prompt)])
except Exception as llm_error:
    # Fallback to agent network
    LOGGER.info("Falling back to agent network due to LLM error")
    result = await graph.ainvoke(graph_input, context=context)
    result["routing_decision"] = "agent_network_fallback"
```

## Best Practices

### 1. **Threshold Tuning**
- Start with default (0.4)
- Monitor routing decisions
- Adjust based on your use case
- A/B test different thresholds

### 2. **Pattern Customization**
- Add domain-specific patterns
- Adjust pattern weights
- Update based on user feedback

### 3. **Monitoring**
- Track routing decisions
- Monitor response times
- Analyze user satisfaction
- Adjust threshold accordingly

### 4. **Testing**
- Test edge cases
- Verify routing decisions
- Validate response quality
- Check fallback behavior

## API Reference

### POST /api/run
Execute query with automatic routing.

**Request:**
```json
{
  "prompt": "string",
  "model": "string (optional)",
  "system_prompt": "string (optional)",
  "complexity_threshold": "number (optional, default: 0.4)"
}
```

**Response:**
```json
{
  "result": {
    "supervisor_synthesis": "string",
    "routing_decision": "simple_llm | agent_network | agent_network_fallback",
    "routing_analysis": {
      "complexity_score": "number",
      "confidence": "number",
      "reasoning": ["string"],
      "indicators": {}
    },
    ...
  }
}
```

### POST /api/routing/analyze
Analyze routing decision without executing.

**Request:**
```json
{
  "query": "string",
  "complexity_threshold": "number (optional, default: 0.4)"
}
```

**Response:**
```json
{
  "status": "success",
  "query": "string",
  "decision": "simple_llm | agent_network",
  "will_use_agent_network": "boolean",
  "complexity_score": "number",
  "confidence": "number",
  "reasoning": ["string"],
  "indicators": {},
  "threshold": "number"
}
```

## Conclusion

The LLM Router provides intelligent, automatic optimization of query processing, ensuring that:
- Simple questions get fast, direct answers
- Complex scenarios receive comprehensive PILAR analysis
- Resources are used efficiently
- User experience is optimized for each query type

This results in a system that is both performant and thorough, adapting automatically to the complexity of each query.
