import pytest

from mongodb_indexing_lab.indexes.manager import apply_strategy_measured


class DatabaseStub:
    def command(self, command):
        assert command == {"collStats": "products"}
        return {"indexSizes": {"_id_": 4096, "uq_product_id": 8192}}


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
            {"name": "_id_", "key": {"_id": 1}, "unique": True},
            *[
                {
                    "name": item["name"],
                    "key": item["key"],
                    **({"unique": True} if item.get("unique") else {}),
                    **(
                        {"partialFilterExpression": item["partialFilterExpression"]}
                        if item.get("partialFilterExpression")
                        else {}
                    ),
                }
                for item in self.created
            ],
        ]


def test_measured_baseline_verifies_unique_index_and_reports_full_set_size() -> None:
    application = apply_strategy_measured(CollectionStub(), "B")

    assert application.strategy.name == "B"
    assert application.indexes[0].name == "uq_product_id"
    assert application.indexes[0].unique is True
    assert application.total_size_bytes == 4096 + 8192


def test_measured_strategy_rejects_missing_index_size() -> None:
    collection = CollectionStub()
    collection.database.command = lambda command: {"indexSizes": {"_id_": 4096}}

    with pytest.raises(RuntimeError, match="did not report sizes"):
        apply_strategy_measured(collection, "B")


def test_strategy_verification_rejects_missing_unique_constraint() -> None:
    collection = CollectionStub()
    collection.list_indexes = lambda: [
        {"name": "_id_", "key": {"_id": 1}, "unique": True},
        {"name": "uq_product_id", "key": {"productId": 1}},
    ]

    with pytest.raises(RuntimeError, match="unique"):
        apply_strategy_measured(collection, "B")


def test_strategy_verification_requires_the_default_id_index() -> None:
    collection = CollectionStub()
    collection.list_indexes = lambda: [
        {"name": "uq_product_id", "key": {"productId": 1}, "unique": True},
    ]

    with pytest.raises(RuntimeError, match="_id_"):
        apply_strategy_measured(collection, "B")
