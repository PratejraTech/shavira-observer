"""Safe LangSmith tracing wrappers that degrade gracefully when unavailable."""

from __future__ import annotations

import logging
import os
from contextlib import AbstractAsyncContextManager
from typing import Any, Callable, Dict, TypeVar

LOGGER = logging.getLogger("react_agent.tracing")

try:  # LangSmith is optional; disable tracing if it's not installed.
    from langsmith import trace as _langsmith_trace
    from langsmith import traceable as _langsmith_traceable
except ImportError:  # pragma: no cover - optional dependency
    _langsmith_trace = None  # type: ignore[assignment]
    _langsmith_traceable = None  # type: ignore[assignment]

_TRACE_ENABLED: bool | None = None

_TRUTHY = {"1", "true", "yes", "on"}
_FALSY = {"0", "false", "no", "off"}

RunCallable = Callable[..., Any]


class _NoopRun:
    """Minimal run object mirroring LangSmith's interface."""

    __slots__ = ("metadata",)

    def __init__(self) -> None:
        self.metadata: dict[str, Any] = {}

    def end(self, **_: Any) -> None:
        """No-op end call for compatibility."""
        return None


class _NoopTraceContext(AbstractAsyncContextManager[_NoopRun]):
    """Context manager that yields a no-op run."""

    def __enter__(self) -> _NoopRun:
        return _NoopRun()

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False

    async def __aenter__(self) -> _NoopRun:
        return self.__enter__()

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return self.__exit__(exc_type, exc, tb)


class _SafeTraceContext(AbstractAsyncContextManager[Any]):
    """Wrapper that falls back to a no-op context when tracing fails."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self._args = args
        self._kwargs = kwargs
        self._delegate: Any = None

    def __enter__(self) -> Any:
        delegate = None
        if _is_tracing_active() and _langsmith_trace is not None:
            delegate = _langsmith_trace(*self._args, **self._kwargs)
        if delegate is None:
            self._delegate = None
            return _NoopTraceContext().__enter__()
        self._delegate = delegate
        try:
            return delegate.__enter__()  # type: ignore[return-value]
        except Exception as exc:  # pragma: no cover - network or auth issues
            _disable_tracing(f"LangSmith tracing disabled after error: {exc}")
            self._delegate = None
            return _NoopTraceContext().__enter__()

    def __exit__(self, exc_type, exc, tb) -> bool:
        if self._delegate is None:
            return False
        return bool(self._delegate.__exit__(exc_type, exc, tb))  # type: ignore[attr-defined]

    async def __aenter__(self) -> Any:
        delegate = None
        if _is_tracing_active() and _langsmith_trace is not None:
            delegate = _langsmith_trace(*self._args, **self._kwargs)
        if delegate is None:
            self._delegate = None
            return await _NoopTraceContext().__aenter__()
        self._delegate = delegate
        try:
            return await delegate.__aenter__()  # type: ignore[return-value]
        except Exception as exc:  # pragma: no cover - network or auth issues
            _disable_tracing(f"LangSmith tracing disabled after error: {exc}")
            self._delegate = None
            return await _NoopTraceContext().__aenter__()

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        if self._delegate is None:
            return False
        return bool(await self._delegate.__aexit__(exc_type, exc, tb))  # type: ignore[attr-defined]


def _parse_bool(value: str | None) -> bool | None:
    if value is None:
        return None
    lowered = value.strip().lower()
    if not lowered:
        return None
    if lowered in _TRUTHY:
        return True
    if lowered in _FALSY:
        return False
    return None


def _suppress_global_tracing() -> None:
    for key in ("LANGCHAIN_TRACING_V2", "LANGSMITH_TRACING_V2"):
        os.environ[key] = "false"


def _is_tracing_active() -> bool:
    global _TRACE_ENABLED
    if _TRACE_ENABLED is not None:
        return _TRACE_ENABLED

    requested = _parse_bool(os.getenv("LANGSMITH_TRACING"))
    if not requested:
        _TRACE_ENABLED = False
        _suppress_global_tracing()
        if requested is None:
            LOGGER.debug(
                "LangSmith tracing disabled by default. Set LANGSMITH_TRACING=true to enable."
            )
        return _TRACE_ENABLED

    if _langsmith_trace is None:
        LOGGER.warning(
            "LANGSMITH_TRACING=true but the 'langsmith' package is not installed. Tracing disabled."
        )
        _TRACE_ENABLED = False
        return _TRACE_ENABLED

    if not os.getenv("LANGSMITH_API_KEY"):
        LOGGER.warning(
            "LANGSMITH_TRACING=true but LANGSMITH_API_KEY is missing. Tracing disabled."
        )
        _TRACE_ENABLED = False
        return _TRACE_ENABLED

    _TRACE_ENABLED = True
    return _TRACE_ENABLED


def _disable_tracing(reason: str) -> None:
    global _TRACE_ENABLED
    if _TRACE_ENABLED is False:
        return
    _TRACE_ENABLED = False
    _suppress_global_tracing()
    LOGGER.warning("%s", reason)


def trace(*args: Any, **kwargs: Any) -> AbstractAsyncContextManager[Any]:
    """Return a tracing context manager, falling back to a no-op run if needed."""
    if not _is_tracing_active():
        return _NoopTraceContext()
    return _SafeTraceContext(*args, **kwargs)


FuncType = TypeVar("FuncType", bound=RunCallable)


def traceable(*args: Any, **kwargs: Any) -> Callable[[FuncType], FuncType] | FuncType:
    """Decorate a callable for tracing, becoming a no-op if tracing is disabled."""
    if _langsmith_traceable is None or not _is_tracing_active():
        if args and callable(args[0]) and not kwargs:
            return args[0]

        def decorator(func: FuncType) -> FuncType:
            return func

        return decorator

    return _langsmith_traceable(*args, **kwargs)


def trace_with_metrics(
    name: str,
    inputs: Dict[str, Any],
    outputs: Dict[str, Any],
    metrics: Dict[str, float],
    **kwargs: Any
) -> None:
    """Trace with additional PILAR-specific metrics."""
    if not _is_tracing_active():
        return
    
    try:
        # Add PILAR metrics to the trace metadata
        metadata = kwargs.get("metadata", {})
        metadata.update({
            "pilar_metrics": metrics,
            "trace_type": "pilar_analysis",
            "system": "pilar_supervisor"
        })
        
        # Remove metadata from kwargs to avoid duplication
        trace_kwargs = {k: v for k, v in kwargs.items() if k != "metadata"}
        
        with trace(name, metadata=metadata, **trace_kwargs) as run:
            run.metadata.update({
                "inputs": inputs,
                "outputs": outputs,
                "metrics": metrics
            })
            
    except Exception as exc:
        LOGGER.warning(f"Failed to trace with metrics: {exc}")


def trace_subgraph(
    subgraph_name: str,
    inputs: Dict[str, Any],
    outputs: Dict[str, Any],
    confidence: float,
    pillar: str,
    **kwargs: Any
) -> None:
    """Trace subgraph execution with PILAR-specific context."""
    if not _is_tracing_active():
        return
    
    try:
        metadata = kwargs.get("metadata", {})
        metadata.update({
            "subgraph_name": subgraph_name,
            "pillar": pillar,
            "confidence": confidence,
            "trace_type": "subgraph_execution"
        })
        
        # Remove metadata from kwargs to avoid duplication
        trace_kwargs = {k: v for k, v in kwargs.items() if k != "metadata"}
        
        with trace(f"pilar_subgraph_{subgraph_name}", metadata=metadata, run_type="chain", **trace_kwargs) as run:
            run.metadata.update({
                "inputs": inputs,
                "outputs": outputs,
                "pillar": pillar,
                "confidence": confidence
            })
            
    except Exception as exc:
        LOGGER.warning(f"Failed to trace subgraph {subgraph_name}: {exc}")


def trace_supervisor_synthesis(
    subgraph_results: list[Dict[str, Any]],
    weights: Dict[str, float],
    synthesis: str,
    metrics: Dict[str, float],
    **kwargs: Any
) -> None:
    """Trace supervisor synthesis with comprehensive metrics."""
    if not _is_tracing_active():
        return
    
    try:
        metadata = kwargs.get("metadata", {})
        metadata.update({
            "num_subgraphs": len(subgraph_results),
            "weights": weights,
            "metrics": metrics,
            "trace_type": "supervisor_synthesis"
        })
        
        # Remove metadata from kwargs to avoid duplication
        trace_kwargs = {k: v for k, v in kwargs.items() if k != "metadata"}
        
        with trace("pilar_supervisor_synthesis", metadata=metadata, run_type="chain", **trace_kwargs) as run:
            run.metadata.update({
                "subgraph_results": subgraph_results,
                "weights": weights,
                "synthesis": synthesis,
                "metrics": metrics
            })
            
    except Exception as exc:
        LOGGER.warning(f"Failed to trace supervisor synthesis: {exc}")
