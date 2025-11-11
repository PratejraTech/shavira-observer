# LangSmith Error Fixes

## Issues Resolved

### 1. Schema Validation Error
**Error**: `schema validation failed: run_type: run_type must be one of the following: "tool", "chain", "llm", "retriever", "embedding", "prompt", "parser"`

**Root Cause**: The supervisor evaluation trace was using `run_type="evaluation"`, which is not a valid LangSmith run_type.

**Fix**: Changed `run_type="evaluation"` to `run_type="chain"` in the supervisor evaluation trace.

**File**: `src/react_agent/graph.py`
```python
# Before
async with trace(
    name="Supervisor_Evaluation",
    run_type="evaluation",  # ❌ Invalid run_type
    ...
)

# After  
async with trace(
    name="Supervisor_Evaluation",
    run_type="chain",  # ✅ Valid run_type
    ...
)
```

### 2. Multiple Metadata Values Error
**Error**: `react_agent.tracing.trace() got multiple values for keyword argument 'metadata'`

**Root Cause**: The tracing functions were passing `metadata` both as a keyword argument and within the `**kwargs`, causing duplication.

**Fix**: Remove `metadata` from `**kwargs` before passing to the trace function to avoid duplication.

**Files**: `src/react_agent/tracing.py`
```python
# Before
with trace(name, metadata=metadata, **kwargs) as run:  # ❌ Duplicate metadata

# After
trace_kwargs = {k: v for k, v in kwargs.items() if k != "metadata"}
with trace(name, metadata=metadata, **trace_kwargs) as run:  # ✅ No duplication
```

## Valid LangSmith Run Types

The following run_types are valid in LangSmith:
- `"tool"` - For tool executions
- `"chain"` - For chain executions (used for subgraphs and supervisor)
- `"llm"` - For LLM calls
- `"retriever"` - For retrieval operations
- `"embedding"` - For embedding operations
- `"prompt"` - For prompt operations
- `"parser"` - For parsing operations

## Testing

After applying the fixes, the system now runs without LangSmith errors:

```bash
✅ PILAR test completed successfully
📊 Results: 7 insights
```

The demo also runs cleanly without any LangSmith errors, confirming that the integration is working properly.

## Files Modified

1. **`src/react_agent/graph.py`**
   - Fixed supervisor evaluation trace run_type

2. **`src/react_agent/tracing.py`**
   - Fixed metadata duplication in trace_subgraph function
   - Fixed metadata duplication in trace_supervisor_synthesis function
   - Fixed metadata duplication in trace_with_metrics function

## Status

✅ **All LangSmith errors have been resolved**
✅ **Tracing is working correctly**
✅ **System is fully functional with LangSmith integration**
