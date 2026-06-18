from __future__ import annotations

from typing import Any

__all__ = ["run_benchmark", "run_single_explain"]


def __getattr__(name: str) -> Any:
	if name in {"run_benchmark", "run_single_explain"}:
		from mongodb_indexing_lab.benchmark.runner import run_benchmark, run_single_explain

		exports = {
			"run_benchmark": run_benchmark,
			"run_single_explain": run_single_explain,
		}
		return exports[name]
	raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
