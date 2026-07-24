import pytest

from mongodb_indexing_lab.indexes.manager import apply_strategy_measured


class DatabaseStub:
    def command(self, command):
        assert command == {"collStats": "products"}
        return {"indexSizes": {"_id_": 4096, "idx_product_id_full": 8192}}


class CollectionStub:
    name = "products"

    def __init__(self) -> None:
        self.database = DatabaseStub()
        self.created: list[dict] = []

    def drop_indexes(self) -> None:
        self.created.clear()

    def create_index(self, keys, **kwargs):
        self.created.append({"key": dict(keys), **kwargs})
        return kwargs["name"]

    def list_indexes(self):
        return [
            {"name": "_id_", "key": {"_id": 1}},
            *[{"name": item["name"], "key": item["key"]} for item in self.created],
        ]


def test_measured_strategy_verifies_index_and_reports_size() -> None:
    application = apply_strategy_measured(CollectionStub(), "full_product_id")

    assert application.strategy.name == "full_product_id"
    assert len(application.indexes) == 1
    assert application.indexes[0].name == "idx_product_id_full"
    assert application.indexes[0].size_bytes == 8192
    assert application.indexes[0].build_time_ms >= 0


def test_measured_strategy_rejects_missing_index_size() -> None:
    collection = CollectionStub()
    collection.database.command = lambda command: {"indexSizes": {"_id_": 4096}}

    with pytest.raises(RuntimeError, match="did not report sizes"):
        apply_strategy_measured(collection, "full_product_id")
