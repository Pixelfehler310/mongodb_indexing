from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from mongodb_indexing_lab.scenarios.queries import (
    PreparedQuery,
    ScenarioContext,
    q1_price_range,
    q2_tag,
    q3_brand,
    q4_product_lookup,
)


ScenarioBuilder = Callable[[ScenarioContext], PreparedQuery]


@dataclass(frozen=True, slots=True)
class QueryScenario:
    name: str
    description: str
    builder: ScenarioBuilder

    def build(self, context: ScenarioContext | None = None) -> PreparedQuery:
        return self.builder(context or ScenarioContext())


def _static(builder: Callable[[], PreparedQuery]) -> ScenarioBuilder:
    def wrapper(_: ScenarioContext) -> PreparedQuery:
        return builder()

    return wrapper


def _build_registry() -> dict[str, QueryScenario]:
    definitions: tuple[tuple[str, str, ScenarioBuilder], ...] = (
        (
            "q1_narrow",
            "Active electronics from 100 to 150 EUR, ordered by ascending price.",
            _static(lambda: q1_price_range(100, 150)),
        ),
        (
            "q1_broad",
            "Active electronics from 100 to 900 EUR, ordered by ascending price.",
            _static(lambda: q1_price_range(100, 900)),
        ),
        (
            "q2_common",
            "Active products with the common outdoor tag.",
            _static(lambda: q2_tag("outdoor")),
        ),
        (
            "q2_rare",
            "Active products with the rare limited tag.",
            _static(lambda: q2_tag("limited")),
        ),
        (
            "q3_common",
            "Active Northstar electronics ordered by ascending price.",
            _static(lambda: q3_brand("Northstar")),
        ),
        (
            "q3_rare",
            "Active Summit electronics ordered by ascending price.",
            _static(lambda: q3_brand("Summit")),
        ),
        (
            "q4_product_lookup",
            "Exact lookup of an existing productId.",
            q4_product_lookup,
        ),
    )
    return {
        name: QueryScenario(name=name, description=description, builder=builder)
        for name, description, builder in definitions
    }


REGISTRY = _build_registry()


def list_scenarios() -> list[QueryScenario]:
    return [REGISTRY[name] for name in sorted(REGISTRY)]


def get_scenario(name: str) -> QueryScenario:
    try:
        return REGISTRY[name]
    except KeyError as exc:
        supported = ", ".join(sorted(REGISTRY))
        raise ValueError(f"Unknown scenario '{name}'. Supported scenarios: {supported}") from exc
