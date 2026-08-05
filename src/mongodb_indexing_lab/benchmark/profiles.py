from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar


READ_SCENARIO_NAMES = (
    "q1_narrow",
    "q1_broad",
    "q2_common",
    "q2_rare",
    "q3_common",
    "q3_rare",
    "q4_product_lookup",
)
INDEX_SET_NAMES = ("B", "L", "W1", "W2")
SCENARIO_STRATEGY_MATRIX = {
    scenario: list(INDEX_SET_NAMES) for scenario in READ_SCENARIO_NAMES
}

T = TypeVar("T")


def deterministic_rotation(values: tuple[T, ...], block: int) -> tuple[T, ...]:
    if not values:
        return ()
    offset = block % len(values)
    return values[offset:] + values[:offset]


@dataclass(frozen=True, slots=True)
class RunProfile:
    name: str
    scales: dict[str, int]
    warmups: int
    repetitions: int
    write_repetitions: int
    write_batch_size: int
    reset_database: bool
    generate_charts: bool
    include_raw_explain: bool
    clear_plan_cache_between_strategies: bool = False
    collect_collection_stats: bool = False


def _build_registry() -> dict[str, RunProfile]:
    return {
        "smoke": RunProfile(
            name="smoke",
            scales={"tiny": 1_000},
            warmups=0,
            repetitions=1,
            write_repetitions=1,
            write_batch_size=10,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
        ),
        "dev": RunProfile(
            name="dev",
            scales={"small": 10_000},
            warmups=1,
            repetitions=3,
            write_repetitions=3,
            write_batch_size=100,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
        ),
        "seminar": RunProfile(
            name="seminar",
            scales={"tiny": 1_000, "small": 10_000, "medium": 100_000},
            warmups=3,
            repetitions=10,
            write_repetitions=5,
            write_batch_size=100,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
            clear_plan_cache_between_strategies=True,
            collect_collection_stats=True,
        ),
        "full": RunProfile(
            name="full",
            scales={"tiny": 1_000, "small": 10_000, "medium": 100_000},
            warmups=3,
            repetitions=30,
            write_repetitions=10,
            write_batch_size=100,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
            clear_plan_cache_between_strategies=True,
            collect_collection_stats=True,
        ),
        "ci": RunProfile(
            name="ci",
            scales={"tiny": 500},
            warmups=0,
            repetitions=1,
            write_repetitions=1,
            write_batch_size=5,
            reset_database=True,
            generate_charts=False,
            include_raw_explain=True,
        ),
    }


REGISTRY = _build_registry()


def get_profile(name: str) -> RunProfile:
    try:
        return REGISTRY[name]
    except KeyError as exc:
        supported = ", ".join(sorted(REGISTRY))
        raise ValueError(f"Unknown profile '{name}'. Supported profiles: {supported}") from exc
