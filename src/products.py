class Product:
    """Товар интернет-магазина."""

    def __init__(
        self, name: str, description: str, price: float, quantity: int
    ) -> None:
        self.name = name
        self.description = description
        self.price = price
        self.quantity = quantity


class Category:
    """Категория товаров."""

    category_count = 0
    product_count = 0

    def __init__(
        self, name: str, description: str, products: list[Product]
    ) -> None:
        self.name = name
        self.description = description
        self.products = products
        Category.category_count += 1
        Category.product_count += len(products)


def load_categories(path: str) -> list[Category]:
    """Загружает категории и товары из JSON-файла."""
    from src.utils import read_json_file

    result = []
    for item in read_json_file(path):
        products = [
            Product(
                product.get("name", ""),
                product.get("description", ""),
                float(product.get("price", 0)),
                int(product.get("quantity", 0)),
            )
            for product in item.get("products", [])
        ]
        result.append(
            Category(
                item.get("name", ""),
                item.get("description", ""),
                products,
            )
        )
    return result
