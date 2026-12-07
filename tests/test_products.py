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


def test_product_str(product: Product) -> None:
    assert str(product) == "Phone, 1000.0 руб. Остаток: 5 шт."


def test_product_add(product: Product) -> None:
    other = Product("TV", "Screen", 200.0, 2)
    assert product + other == 5400.0


def test_category_str(product: Product) -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Electronics", "Devices", [product])
    assert str(category) == "Electronics, количество продуктов: 5 шт."


def test_smartphone_inheritance() -> None:
    from src.products import Smartphone

    phone = Smartphone("Phone", "Smartphone", 1000, 2, 95.0, "X", 128, "Black")
    assert isinstance(phone, Product)
    assert phone.model == "X"
    assert phone.memory == 128


def test_lawn_grass_inheritance() -> None:
    from src.products import LawnGrass

    grass = LawnGrass("Grass", "Lawn", 500, 10, "Россия", "10 дней", "Зеленый")
    assert isinstance(grass, Product)
    assert grass.country == "Россия"


def test_different_product_types_cannot_be_added() -> None:
    from src.products import LawnGrass

    phone = Product("Phone", "Smartphone", 1000, 2)
    grass = LawnGrass("Grass", "Lawn", 500, 10, "Россия", "10 дней", "Зеленый")
    with pytest.raises(TypeError):
        phone + grass


def test_category_rejects_non_product() -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Electronics", "Devices", [])
    with pytest.raises(TypeError):
        category.add_product("not a product")


def test_abstract_base_product() -> None:
    from src.products import BaseProduct

    with pytest.raises(TypeError):
        BaseProduct("Name", "Description", 1, 1)


def test_logging_mixin_prints_creation(capsys) -> None:
    Product("Test", "Description", 10, 2)
    assert "Product('Test', 'Description', 10, 2)" in capsys.readouterr().out


def test_product_repr(product: Product) -> None:
    assert repr(product) == "Product('Phone', 1000.0)"


def test_zero_quantity_raises() -> None:
    with pytest.raises(ValueError, match="нулевым количеством"):
        Product("Empty", "No stock", 10, 0)


def test_average_price_empty_category() -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Empty", "", [])
    assert category.average_price == 0.0


def test_average_price(product: Product) -> None:
    Category.category_count = 0
    Category.product_count = 0
    category = Category("Devices", "", [product, Product("TV", "", 500, 1)])
    assert category.average_price == 750.0
