from mongodb_indexing_lab.benchmark.measurement import (
    measure_query_latency,
    measure_write_operation,
)
from mongodb_indexing_lab.scenarios.queries import PreparedQuery


class CursorStub:
    def __init__(self, documents):
        self.documents = list(documents)

    def sort(self, fields):
        self.documents.sort(key=lambda item: item[fields[0][0]])
        return self

    def limit(self, count):
        self.documents = self.documents[:count]
        return self

    def __iter__(self):
        return iter(self.documents)


class ResultStub:
    def __init__(self, count):
        self.inserted_ids = list(range(count))
        self.modified_count = count


class CollectionStub:
    def __init__(self):
        self.documents = [{"_id": 1, "score": 2}, {"_id": 2, "score": 1}]
        self.calls = []

    def find(self, query_filter, projection):
        self.calls.append(("find", query_filter, projection))
        return CursorStub(self.documents)

    def insert_many(self, documents, ordered):
        self.calls.append(("insert", documents, ordered))
        return ResultStub(len(documents))

    def delete_many(self, query_filter):
        self.calls.append(("delete", query_filter))

    def update_many(self, query_filter, update):
        self.calls.append(("update", query_filter, update))
        return ResultStub(len(query_filter["productId"]["$in"]))


def test_query_latency_executes_a_normal_find_and_consumes_the_cursor() -> None:
    collection = CollectionStub()
    query = PreparedQuery(filter={}, sort=[("score", 1)], limit=1)

    observation = measure_query_latency(collection, query)

    assert observation.result_count == 1
    assert observation.elapsed_ms >= 0
    assert collection.calls == [("find", {}, None)]


def test_insert_measurement_restores_the_original_state_after_timing() -> None:
    collection = CollectionStub()
    documents = [{"productId": "new-1"}, {"productId": "new-2"}]

    observation = measure_write_operation(
        collection, "w1_insert", documents=documents
    )

    assert observation.affected_count == 2
    assert collection.calls == [
        ("insert", documents, False),
        ("delete", {"productId": {"$in": ["new-1", "new-2"]}}),
    ]


def test_update_measurements_restore_stock_and_price_fields() -> None:
    for operation, field in (("w2a_stock_update", "stock"), ("w2b_price_update", "price")):
        collection = CollectionStub()
        observation = measure_write_operation(
            collection, operation, product_ids=("p1", "p2")
        )

        assert observation.affected_count == 2
        assert collection.calls[-2:] == [
            ("update", {"productId": {"$in": ["p1", "p2"]}}, {"$inc": {field: 1}}),
            ("update", {"productId": {"$in": ["p1", "p2"]}}, {"$inc": {field: -1}}),
        ]
