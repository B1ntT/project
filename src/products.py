from abc import ABC, abstractmethod


class LoggingMixin:
    """Печатает информацию о создании объекта."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        print(f"{self.__class__.__name__}{args}")
        super().__init__(*args, **kwargs)

    def __repr__(self) -> str:
        name = getattr(self, "name", "")
        price = getattr(self, "price", 0)
        return f"{self.__class__.__name__}({name!r}, {price!r})"


class BaseProduct(ABC):
    """Базовый абстрактный класс продукта."""

    def __init__(
        self, name: str, description: str, price: float, quantity: int
    ) -> None:
        if quantity <= 0:
            raise ValueError(
                "Товар с нулевым количеством не может быть добавлен"
            )
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if value <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return
        self.__price = value

    @abstractmethod
    def __str__(self) -> str:
        raise NotImplementedError


class Product(LoggingMixin, BaseProduct):
    """Товар интернет-магазина."""

    def __str__(self) -> str:
        return f"{self.name}, {self.price} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: "Product") -> float:
        if type(self) is not type(other):
            raise TypeError("Нельзя складывать разные типы товаров")
        return self.price * self.quantity + other.price * other.quantity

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
    def average_price(self) -> float:
        try:
            return sum(item.price for item in self.__products) / len(
                self.__products
            )
        except ZeroDivisionError:
            return 0.0

    @property
    def products(self) -> str:
        return "\n".join(str(item) for item in self.__products)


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
