class Product:
    """Товар интернет-магазина."""

    def __init__(
        self, name: str, description: str, price: float, quantity: int
    ) -> None:
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    def __str__(self) -> str:
        return f"{self.name}, {self.price} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: "Product") -> float:
        if type(self) is not type(other):
            raise TypeError("Нельзя складывать разные типы товаров")
        return self.price * self.quantity + other.price * other.quantity

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if value <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return
        self.__price = value

    @classmethod
    def new_product(
        cls, data: dict, products: list["Product"] | None = None
    ) -> "Product":
        existing = None
        if products:
            existing = next(
                (
                    item for item in products
                    if item.name.lower() == str(data.get("name", "")).lower()
                ),
                None,
            )
        if existing:
            existing.quantity += int(data.get("quantity", 0))
            if float(data.get("price", 0)) > existing.price:
                existing.price = float(data.get("price", 0))
            return existing
        return cls(
            str(data.get("name", "")),
            str(data.get("description", "")),
            float(data.get("price", 0)),
            int(data.get("quantity", 0)),
        )


class Category:
    """Категория товаров."""

    category_count = 0
    product_count = 0

    def __init__(
        self, name: str, description: str, products: list[Product]
    ) -> None:
        self.name = name
        self.description = description
        self.__products = list(products)
        Category.category_count += 1
        Category.product_count += len(products)

    def add_product(self, product: Product) -> None:
        if not isinstance(product, Product):
            raise TypeError("В категорию можно добавлять только продукты")
        self.__products.append(product)
        Category.product_count += 1

    def __str__(self) -> str:
        total = sum(item.quantity for item in self.__products)
        return f"{self.name}, количество продуктов: {total} шт."

    @property
    def products(self) -> str:
        return "\n".join(str(item) for item in self.__products)


def load_categories(path: str) -> list[Category]:
    from src.utils import read_json_file

    result = []
    for item in read_json_file(path):
        products = [
            Product.new_product(product)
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


class Smartphone(Product):
    """Смартфон."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        efficiency: float,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        super().__init__(name, description, price, quantity)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color


class LawnGrass(Product):
    """Трава газонная."""

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        country: str,
        germination_period: str,
        color: str,
    ) -> None:
        super().__init__(name, description, price, quantity)
        self.country = country
        self.germination_period = germination_period
        self.color = color
