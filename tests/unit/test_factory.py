from mongodb_indexing_lab.data.factory import ProductFactory


def test_product_factory_creates_required_fields() -> None:
    factory = ProductFactory(seed=42)

    product = factory.build_product(0)

    assert set(product) == {
        "productId",
        "title",
        "brand",
        "category",
        "price",
        "stock",
        "tags",
        "isActive",
        "specifications",
        "createdAt",
    }
    assert 5.0 <= product["price"] <= 999.0
    assert 1 <= len(product["tags"]) <= 5
    assert isinstance(product["specifications"]["weight"], float)
    assert 0 <= product["stock"] <= 500


def test_product_factory_is_deterministic_for_seed() -> None:
    first = ProductFactory(seed=42).build_product(10)
    second = ProductFactory(seed=42).build_product(10)

    assert first == second


def test_product_factory_active_ratio_is_reasonable() -> None:
    products = list(ProductFactory(seed=42).iter_products(1000))

    active_count = sum(1 for product in products if product["isActive"])
    assert 700 <= active_count <= 900


def test_product_factory_creates_distinct_common_and_rare_brands() -> None:
    products = list(ProductFactory(seed=42).iter_products(10_000))
    northstar = sum(1 for product in products if product["brand"] == "Northstar")
    summit = sum(1 for product in products if product["brand"] == "Summit")

    assert northstar >= 3 * summit
    assert summit > 0
