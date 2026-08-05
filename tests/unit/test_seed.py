from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.data.seed import seed_collection


class CollectionStub:
    def __init__(self) -> None:
        self.documents: list[dict[str, object]] = []

    def insert_many(self, documents, ordered):
        assert ordered is False
        self.documents.extend(documents)


def test_seed_result_resolves_one_active_product_for_scenario_reuse() -> None:
    collection = CollectionStub()

    result = seed_collection(
        collection,
        Settings(insert_batch_size=50),
        scale_name="test",
        document_count=1_000,
    )

    assert result.selected_active_product_id
    selected = next(
        document
        for document in collection.documents
        if document["productId"] == result.selected_active_product_id
    )
    assert selected["isActive"] is True
    assert result.tag_counts["outdoor"] >= 2 * result.tag_counts["limited"]
    assert result.brand_counts["Northstar"] >= 3 * result.brand_counts["Summit"]
    assert len(result.write_product_ids) == 100
