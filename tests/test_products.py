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


def test_product_price_setter(product: Product) -> None:
    product.price = 1500.0
    assert product.price == 1500.0


def test_product_price_rejects_invalid_value(product: Product, capsys) -> None:
    product.price = 0
    assert product.price == 1000.0
    assert (
        "Цена не должна быть нулевая или отрицательная"
        in capsys.readouterr().out
    )


def test_category_initialization(product: Product) -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Electronics", "Devices", [product])
    assert category.name == "Electronics"
    assert category.description == "Devices"
    assert "Phone" in category.products


def test_category_add_product(product: Product) -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Electronics", "Devices", [])
    category.add_product(product)
    assert Category.product_count == 1
    assert "Phone" in category.products


def test_new_product_returns_product() -> None:
    product = Product.new_product(
        {"name": "TV", "description": "Screen", "price": 2000, "quantity": 2}
    )
    assert isinstance(product, Product)
    assert product.name == "TV"


def test_new_product_merges_existing(product: Product) -> None:
    result = Product.new_product(
        {"name": "phone", "description": "", "price": 1200, "quantity": 3},
        [product],
    )
    assert result is product
    assert product.quantity == 8
    assert product.price == 1200.0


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
    assert "Phone" in categories[0].products
