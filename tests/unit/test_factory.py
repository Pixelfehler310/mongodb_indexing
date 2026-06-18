from mongodb_indexing_lab.data.factory import ProductFactory


def test_product_factory_creates_required_fields() -> None:
    factory = ProductFactory(seed=42)

    product = factory.build_product(0)

    assert set(product) == {
        "productId",
        "title",
        "category",
        "price",
        "tags",
        "isActive",
        "specifications",
        "createdAt",
    }
    assert 5.0 <= product["price"] <= 999.0
    assert 1 <= len(product["tags"]) <= 5
    assert isinstance(product["specifications"]["weight"], float)


def test_product_factory_is_deterministic_for_seed() -> None:
    first = ProductFactory(seed=42).build_product(10)
    second = ProductFactory(seed=42).build_product(10)

    assert first == second


def test_product_factory_active_ratio_is_reasonable() -> None:
    products = list(ProductFactory(seed=42).iter_products(1000))

    active_count = sum(1 for product in products if product["isActive"])
    assert 700 <= active_count <= 900
