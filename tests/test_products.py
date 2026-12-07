import json

import pytest

from src.products import Category, Product, load_categories


@pytest.fixture
def product() -> Product:
    return Product("Phone", "Smartphone", 1000.0, 5)


def test_product_initialization(product: Product) -> None:
    assert product.name == "Phone"
    assert product.description == "Smartphone"
    assert product.price == 1000.0
    assert product.quantity == 5


def test_category_initialization(product: Product) -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Electronics", "Devices", [product])
    assert category.name == "Electronics"
    assert category.description == "Devices"
    assert category.products == [product]


def test_category_counts(product: Product) -> None:
    Category.category_count = 0
    Category.product_count = 0
    Category("One", "", [product])
    Category("Two", "", [product, product])
    assert Category.category_count == 2
    assert Category.product_count == 3


def test_load_categories(tmp_path) -> None:
    Category.category_count = 0
    Category.product_count = 0
    path = tmp_path / "products.json"
    path.write_text(
        json.dumps(
            [
                {
                    "name": "Electronics",
                    "description": "Devices",
                    "products": [
                        {
                            "name": "Phone",
                            "description": "Smartphone",
                            "price": 1000,
                            "quantity": 2,
                        }
                    ],
                }
            ]
        ),
        encoding="utf-8",
    )
    categories = load_categories(str(path))
    assert len(categories) == 1
    assert categories[0].products[0].name == "Phone"
