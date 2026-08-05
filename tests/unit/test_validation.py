from mongodb_indexing_lab.benchmark.validation import calculate_result_set_signature
from mongodb_indexing_lab.scenarios.queries import PreparedQuery


class CursorStub:
    def __init__(self, documents):
        self.documents = list(documents)

    def sort(self, fields):
        for name, direction in reversed(fields):
            self.documents.sort(
                key=lambda document: document[name],
                reverse=direction < 0,
            )
        return self

    def limit(self, count):
        self.documents = self.documents[:count]
        return self

    def __iter__(self):
        return iter(self.documents)


class CollectionStub:
    def __init__(self, documents):
        self.documents = documents

    def find(self, query_filter, projection):
        assert projection == {"_id": 0, "productId": 1}
        return CursorStub(
            document
            for document in self.documents
            if all(document.get(key) == value for key, value in query_filter.items())
        )


def test_result_set_signature_is_order_independent() -> None:
    query = PreparedQuery(filter={"active": True})
    first = calculate_result_set_signature(
        CollectionStub([{"productId": "2", "active": True}, {"productId": "1", "active": True}]),
        query,
    )
    second = calculate_result_set_signature(
        CollectionStub([{"productId": "1", "active": True}, {"productId": "2", "active": True}]),
        query,
    )

    assert first == second
    assert first.count == 2


def test_result_set_signature_respects_limit() -> None:
    query = PreparedQuery(
        filter={"active": True},
        sort=[("score", -1)],
        limit=1,
    )

    signature = calculate_result_set_signature(
        CollectionStub(
            [
                {"productId": "1", "active": True, "score": 5},
                {"productId": "2", "active": True, "score": 9},
            ]
        ),
        query,
    )

    assert signature.count == 1
