# PILAR Memory System with LangMem Integration

## Overview

The COMPILAR application uses an enhanced memory system powered by **LangMem** to provide sophisticated, learning-based advice using the PILAR Framework. The system becomes more intelligent over time through pattern recognition and memory-based refinement.

## Architecture

### Components

1. **LangMem Client**: Semantic memory storage with OpenAI embeddings
2. **Session Management**: Thread-based organization for conversation continuity
3. **Learning Metrics**: Track system improvement over time
4. **Pattern Recognition**: Identify recurring themes across analyses

### Memory Types

#### Short-Term Memory (Session-Based)
- Tracks conversation context within a single session
- Maintains thread continuity for follow-up questions
- Stores recent analysis results for quick reference

#### Long-Term Memory (Cross-Session)
- Semantic search across all historical analyses
- Pattern recognition across different scenarios
- Learning metrics showing system improvement

## Key Features

### 1. Semantic Search
Uses OpenAI embeddings to find similar scenarios based on meaning, not just keywords:

```python
similar_scenarios = enhanced_memory.search_similar_scenarios(
    query="team communication problems",
    session_id="current_session",
    limit=5
)
```

### 2. Learning Over Time
Tracks multiple metrics to demonstrate sophistication improvement:

- **Confidence Trends**: How analysis confidence evolves
- **Pattern Evolution**: Recognition of recurring PILAR patterns
- **Complexity Handling**: Ability to handle more complex scenarios
- **Recommendation Refinement**: Quality of action items over time

### 3. PILAR Pattern Recognition
Identifies high-confidence patterns for each PILAR pillar:

```python
patterns = enhanced_memory.get_pilar_patterns(
    pillar="Respect",
    min_confidence=0.7
)
```

### 4. Context-Aware Analysis
Automatically enriches new analyses with relevant historical context:

- Searches for similar past scenarios
- Builds on previous conversations in the same session
- Provides memory-enhanced recommendations

## Usage

### Initialization

```python
from src.react_agent.enhanced_memory import EnhancedPILARMemory

# Initialize with LangMem (requires OPENAI_API_KEY)
memory = EnhancedPILARMemory()

# Check if LangMem is active
print(f"LangMem enabled: {memory.use_langmem}")
```

### Storing Analysis

```python
memory_entry = memory.store_analysis(
    session_id="session_123",
    input_text="Our team is struggling with...",
    analysis_result=result,
    user_context={"team_size": 10, "industry": "tech"}
)
```

### Searching Similar Scenarios

```python
similar = memory.search_similar_scenarios(
    query="team collaboration issues",
    session_id="current_session",  # Exclude current session
    limit=3
)
```

### Getting Learning Progression

```python
summary = memory.get_memory_summary()
progression = summary["learning_progression"]

print(f"Confidence trend: {progression['confidence_trend']}")
print(f"Improvement: {progression['confidence_improvement']}")
```

## API Endpoints

### Analysis with Memory
```bash
POST /api/analyze
{
  "scenario": "Team dynamics scenario...",
  "session_id": "session_123",
  "use_memory": true
}
```

### Memory Summary
```bash
GET /api/memory/summary
```

Returns:
- Total sessions and memories
- Average PILAR scores
- Learning progression metrics
- Pattern evolution data

### Learning Progression
```bash
GET /api/memory/learning-progression
```

Returns:
- Confidence improvement over time
- Pattern evolution for each pillar
- Complexity handling improvements
- Total analyses performed

### Search Memories
```bash
POST /api/memory/search
{
  "query": "communication problems",
  "session_id": "session_123",
  "limit": 5
}
```

### PILAR Patterns
```bash
GET /api/memory/patterns/Respect?min_confidence=0.7
```

## Learning Metrics

### Confidence Trends
Tracks how the system's confidence in its analyses evolves:

```python
{
  "confidence_trend": "improving",
  "confidence_improvement": 0.085,
  "recent_avg_confidence": 0.782,
  "early_avg_confidence": 0.697
}
```

### Pattern Evolution
Shows how often each PILAR pillar appears and with what confidence:

```python
{
  "Respect": {
    "occurrences": 15,
    "avg_confidence": 0.756
  },
  "Agency": {
    "occurrences": 12,
    "avg_confidence": 0.689
  }
}
```

### Complexity Handling
Demonstrates ability to handle increasingly complex scenarios:

```python
{
  "complexity_handling_improvement": 0.142,
  "total_analyses": 25
}
```

## Configuration

### Environment Variables

```bash
# Required for LangMem semantic search
OPENAI_API_KEY=sk-...

# Optional: Model selection
OPENAI_MODEL=gpt-4o-mini
```

### Fallback Mode

If `OPENAI_API_KEY` is not set, the system automatically falls back to keyword-based search:

- Uses Jaccard similarity for matching
- Stores memories in-memory only
- No semantic understanding
- Still tracks learning metrics

## Benefits

### 1. Improved Recommendations
- Learns from past successful analyses
- Avoids repeating ineffective advice
- Builds on proven patterns

### 2. Context Continuity
- Remembers previous conversations
- Maintains session context
- Provides coherent follow-up responses

### 3. Pattern Recognition
- Identifies recurring team dynamics issues
- Recognizes successful intervention patterns
- Adapts recommendations based on history

### 4. Measurable Improvement
- Tracks confidence trends over time
- Demonstrates learning progression
- Provides transparency in system evolution

## Testing

Run the comprehensive test suite:

```bash
python test_enhanced_memory.py
```

This tests:
- LangMem initialization
- Memory storage and retrieval
- Semantic search functionality
- Learning metrics calculation
- Pattern recognition
- Session management

## Best Practices

### 1. Session Management
- Use consistent session IDs for related conversations
- Create new sessions for unrelated topics
- Clear old sessions periodically

### 2. Memory Search
- Use descriptive queries for better semantic matching
- Adjust similarity thresholds based on use case
- Review similar scenarios before analysis

### 3. Learning Metrics
- Monitor confidence trends regularly
- Review pattern evolution for insights
- Use learning progression to validate improvements

### 4. API Integration
- Enable memory in production for best results
- Provide session IDs for conversation continuity
- Use memory search to enrich context

## Troubleshooting

### LangMem Not Initializing
- Check `OPENAI_API_KEY` is set correctly
- Verify OpenAI API access
- System will fall back to keyword search

### Low Similarity Scores
- Queries may be too specific
- Try broader search terms
- Lower similarity threshold

### Memory Not Persisting
- Current implementation uses in-memory storage
- Memories clear on application restart
- LangMem backend persists data

## Future Enhancements

Potential improvements:
- Persistent local storage (SQLite)
- Custom embedding models
- Advanced pattern recognition
- Recommendation A/B testing
- Multi-user memory isolation
- Memory pruning strategies

## Conclusion

The LangMem-powered memory system transforms COMPILAR from a stateless advisor into a learning system that becomes more sophisticated over time. By tracking patterns, learning from history, and providing context-aware recommendations, it delivers increasingly valuable insights to teams seeking to improve their dynamics.
